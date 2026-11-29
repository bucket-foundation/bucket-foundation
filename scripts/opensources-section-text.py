#!/usr/bin/env python3
import gzip
import hashlib
import html
import importlib.util
import json
import re
import subprocess
import sys
import time
from collections import Counter
from pathlib import Path
from urllib.parse import urlparse

ROOT = Path(__file__).resolve().parent.parent
RAW = ROOT / "data" / "opensources-raw" / "sections"
TARGETS = RAW / "targets.json"
TERMS = ROOT / "data" / "opensources" / "section-terms.jsonl.gz"
FORBIDDEN_CONFIG = ROOT / ".nucleus" / "config.json"
FAMILY_ORDER = ["faa", "openstax", "libretexts", "wikibooks"]
FAMILY_SECONDS = 45 * 60
TIMEOUT = 20
PER_HOST_GAP = 1.0
CANDIDATES_PER_TOPIC = 8
TERMS_KEPT = 80
HEADS_KEPT = 40
UA = "Mozilla/5.0 (X11; Linux x86_64) bucket-foundation-coverage"

spec = importlib.util.spec_from_file_location("cov", ROOT / "scripts" / "certgraph-coverage.py")
cov = importlib.util.module_from_spec(spec)
spec.loader.exec_module(cov)


def family(source_id):
    head = source_id.split(":")[0]
    return {"faa": "faa", "openstax": "openstax", "libretexts": "libretexts", "wikibooks": "wikibooks"}.get(head)


def forbidden():
    try:
        pats = json.loads(FORBIDDEN_CONFIG.read_text()).get("forbidden_urls", [])
    except (OSError, ValueError):
        pats = []
    return [re.compile("^" + re.escape(p).replace(r"\*", ".*") + "$") for p in pats]


def targets():
    graph = json.loads(cov.GRAPH.read_text())
    certs = {c["id"]: c for c in graph["certs"]}
    sections = cov.SectionIndex()
    want = {}
    for p in sorted(cov.BLUEPRINTS.glob("*.json")):
        bp = json.loads(p.read_text())
        if bp.get("provenance") != "fetched" or bp["certId"] not in certs:
            continue
        doms = cov.cert_domains(certs[bp["certId"]], bp)
        for d in bp["domains"]:
            for t in d["topics"]:
                q = cov.content(t["name"])
                kept = 0
                for i, _ in sections.bm25(q):
                    r = sections.rows[i]
                    fam = family(r["id"])
                    if not fam or not r["url"] or not (r["domains"] & doms):
                        continue
                    want[r["url"]] = {"family": fam, "sourceId": r["id"], "title": r["title"], "url": r["url"]}
                    kept += 1
                    if kept >= CANDIDATES_PER_TOPIC:
                        break
    RAW.mkdir(parents=True, exist_ok=True)
    TARGETS.write_text(json.dumps(sorted(want.values(), key=lambda x: (FAMILY_ORDER.index(x["family"]), x["url"]))))
    print(json.dumps(Counter(v["family"] for v in want.values())))


def raw_path(url):
    return RAW / hashlib.sha1(url.encode()).hexdigest()


def fetch():
    items = json.loads(TARGETS.read_text())
    bad = forbidden()
    last = {}
    stats = Counter()
    for fam in FAMILY_ORDER:
        start = time.monotonic()
        for it in (x for x in items if x["family"] == fam):
            out = raw_path(it["url"])
            if out.exists() or out.with_suffix(".err").exists():
                stats[fam + ":cached"] += 1
                continue
            if time.monotonic() - start > FAMILY_SECONDS:
                stats[fam + ":capped"] += 1
                continue
            if any(b.match(it["url"]) for b in bad):
                stats[fam + ":forbidden"] += 1
                continue
            host = urlparse(it["url"]).netloc
            wait = PER_HOST_GAP - (time.monotonic() - last.get(host, 0))
            if wait > 0:
                time.sleep(wait)
            last[host] = time.monotonic()
            tmp = out.with_suffix(".part")
            code = subprocess.run(["curl", "-sL", "--max-time", str(TIMEOUT), "-A", UA, "-o", str(tmp), "-w", "%{http_code}", it["url"]], capture_output=True, text=True).stdout
            if code == "200" and tmp.exists():
                tmp.rename(out)
                stats[fam + ":ok"] += 1
            else:
                tmp.unlink(missing_ok=True)
                out.with_suffix(".err").write_text(code or "0")
                stats[fam + ":err"] += 1
        print(fam, dict((k, v) for k, v in stats.items() if k.startswith(fam)), flush=True)


HEADING_LINE = re.compile(r"^[A-Z][A-Za-z0-9 ,/&()'\-]{3,70}$")


def split_pdf(text):
    parts = []
    cur = {"head": None, "lines": []}
    for line in text.splitlines():
        s = line.strip()
        if HEADING_LINE.match(s) and len(s.split()) <= 8 and not s.endswith(".") and sum(w[:1].isupper() for w in s.split()) >= max(1, len(s.split()) - 2):
            if cur["lines"]:
                parts.append(cur)
            cur = {"head": s, "lines": []}
        elif s:
            cur["lines"].append(s)
    if cur["lines"]:
        parts.append(cur)
    return [p for p in parts if p["head"] and len(" ".join(p["lines"])) > 200]


def html_parts(raw):
    t = re.sub(r"(?is)<(script|style|nav|header|footer)[^>]*>.*?</\1>", " ", raw)
    heads = [re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", h))).strip() for h in re.findall(r"(?is)<h[2-4][^>]*>(.*?)</h[2-4]>", t)]
    body = re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", t)))
    return [h for h in heads if 2 < len(h) < 90], body


def key_terms(text):
    c = Counter(w for w in cov.tokens(text) if w not in cov.SECTION_NOISE and w not in cov.GENERIC_SECTION and not w.isdigit())
    return [w for w, n in c.most_common(TERMS_KEPT) if n >= 2]


def derive():
    items = json.loads(TARGETS.read_text())
    out = []
    for it in items:
        p = raw_path(it["url"])
        if not p.exists():
            continue
        if it["family"] == "faa":
            txt = subprocess.run(["pdftotext", "-q", str(p), "-"], capture_output=True, text=True, timeout=120).stdout
            for part in split_pdf(txt):
                out.append({"sourceId": it["sourceId"], "url": it["url"], "title": it["title"], "heading": part["head"], "heads": [part["head"]], "terms": key_terms(" ".join(part["lines"]))})
        else:
            heads, body = html_parts(p.read_text(errors="ignore"))
            out.append({"sourceId": it["sourceId"], "url": it["url"], "title": it["title"], "heading": None, "heads": heads[:HEADS_KEPT], "terms": key_terms(body)})
    with gzip.open(TERMS, "wt") as h:
        for r in out:
            h.write(json.dumps(r, ensure_ascii=False) + "\n")
    print(json.dumps({"entries": len(out), "sources": len({r["url"] for r in out}), "byFamily": Counter(family(r["sourceId"]) for r in out)}))


if __name__ == "__main__":
    {"targets": targets, "fetch": fetch, "derive": derive}[sys.argv[1]]()
