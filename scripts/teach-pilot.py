#!/usr/bin/env python3
import datetime
import hashlib
import html
import json
import re
import subprocess
import sys
import time
from pathlib import Path
from urllib.parse import urlparse

ROOT = Path(__file__).resolve().parent.parent
SLICE = ROOT / "data" / "teach" / "first-slice.json"
SOURCES = ROOT / "data" / "opensources" / "sources.json"
RAW = ROOT / "data" / "opensources-raw" / "sections"
OUT = ROOT / "data" / "teach" / "pilot-20.json"
JUDGED = ROOT / "data" / "teach" / "pilot-20-judgements.json"
PICK = {"ap": 8, "faa": 8, "isaca": 4}
EXCERPT_MAX = 6000
TIMEOUT = 20
UA = "Mozilla/5.0 (X11; Linux x86_64) bucket-foundation-teach"
LICENCE_URLS = {"CC-BY": ("CC BY 4.0", "https://creativecommons.org/licenses/by/4.0/"), "CC-BY-SA": ("CC BY-SA 4.0", "https://creativecommons.org/licenses/by-sa/4.0/"), "PD-USGov": ("Public domain, U.S. government work", "https://www.copyright.gov/title17/92chap1.html#105")}
FIGURE = re.compile(r"(Figure\s+\d+[-.\d]*[^.\n]{0,160}\.?)|(\(credit[^)]{0,200}\))|(Credit:[^\n]{0,200})|(Table\s+\d+[-.\d]*[^.\n]{0,120})", re.I)
HEADING_LINE = re.compile(r"^[A-Z][A-Za-z0-9 ,/&()'\-]{3,70}$")


def raw_path(url):
    return RAW / hashlib.sha1(url.encode()).hexdigest()


def fetch(url, last):
    p = raw_path(url)
    if p.exists():
        return p, "cache"
    host = urlparse(url).netloc
    gap = 1.0 - (time.monotonic() - last.get(host, 0))
    if gap > 0:
        time.sleep(gap)
    last[host] = time.monotonic()
    tmp = p.with_suffix(".part")
    code = subprocess.run(["curl", "-sL", "--max-time", str(TIMEOUT), "-A", UA, "-o", str(tmp), "-w", "%{http_code}", url], capture_output=True, text=True).stdout
    if code != "200":
        tmp.unlink(missing_ok=True)
        return None, f"http {code}"
    tmp.rename(p)
    return p, "fetched"


def plain(p, url):
    data = p.read_bytes()
    if data[:4] == b"%PDF":
        return subprocess.run(["pdftotext", "-q", str(p), "-"], capture_output=True, text=True, timeout=120).stdout, "pdf"
    t = data.decode("utf-8", errors="ignore")
    m = re.search(r'(?is)<(?:div|section)[^>]*class="[^"]*mt-content-container[^"]*"[^>]*>(.*)', t) or re.search(r"(?is)<main[^>]*>(.*)</main>", t)
    t = m.group(1) if m else t
    t = re.sub(r"(?is)<(script|style|nav|header|footer|aside)[^>]*>.*?</\1>", " ", t)
    t = re.sub(r"(?i)<(h[1-6]|p|li|br|div|tr)[^>]*>", "\n", t)
    t = html.unescape(re.sub(r"<[^>]+>", " ", t))
    t = "\n".join(re.sub(r"[ \t]+", " ", line).strip() for line in t.splitlines())
    return re.sub(r"\n{2,}", "\n", t).strip(), "html"


def page_meta(p):
    t = p.read_bytes()[:400000].decode("utf-8", errors="ignore")
    authors = sorted(set(re.findall(r'"authorname:([^"]+)"', t)))
    ver = re.search(r'"licenseversion:(\d)(\d)"', t)
    return {"authors": authors, "licenceVersion": f"{ver.group(1)}.{ver.group(2)}" if ver else None}


def excerpt_range(text, kind, heading):
    if kind == "pdf" and heading:
        lines = text.splitlines(keepends=True)
        pos = 0
        start = None
        for line in lines:
            s = line.strip()
            if start is None and re.sub(r"\W+", " ", s).lower() == re.sub(r"\W+", " ", heading).lower().strip():
                start = pos
            elif start is not None and pos > start + 200 and HEADING_LINE.match(s) and len(s.split()) <= 8 and not s.endswith("."):
                return start, min(pos, start + EXCERPT_MAX)
            pos += len(line)
        if start is not None:
            return start, min(len(text), start + EXCERPT_MAX)
    nav = [m.end() for m in re.finditer(r"PageSubPageProperty>b__1\]\(\)\"\s*\}", text)]
    base = nav[-1] if nav else 0
    m = re.search(r"(?im)^(learning objectives|introduction)\b", text[base:])
    start = base + (m.start() if m else 0)
    stop = re.search(r"(?im)^(key terms|summary|exercises|review questions|homework|references)\s*$", text[start + 200:])
    end = start + 200 + stop.start() if stop else len(text)
    return start, min(end, start + EXCERPT_MAX)


REVIEW_MINUTES = 5.0
REVIEW_DAY_MINUTES = 7 * 60


def estimate(verdicts):
    if not verdicts:
        return None
    n = len(verdicts)
    ok = verdicts.count("approve") / n
    mech = verdicts.count("reject") / n
    reviewed = REVIEW_DAY_MINUTES / REVIEW_MINUTES
    ok_after_filters = ok / (1 - mech)
    return {
        "assumption": f"{REVIEW_MINUTES} minutes per item to read the excerpt against the source and check TASL, {REVIEW_DAY_MINUTES // 60} review hours a day; rejects that a script can catch (landing pages, stubs, summary and intro pages) are filtered before review",
        "rejectRate": round(1 - ok, 3),
        "itemsReviewedPerDay": round(reviewed),
        "approvedPerDayAsDrawn": round(reviewed * ok),
        "approvedPerDayAfterMechanicalFilters": round(reviewed * ok_after_filters),
        "reviewerDaysFor150AsDrawn": round(150 / (reviewed * ok), 1),
        "reviewerDaysFor150AfterFilters": round(150 / (reviewed * ok_after_filters), 1),
        "planAssumed": "60 items per reviewer-day, 4 reviewer-days",
    }


def build():
    t0 = time.monotonic()
    sl = json.loads(SLICE.read_text())
    sources = {s["sourceId"]: s for s in json.loads(SOURCES.read_text())}
    picks = []
    for fam, n in PICK.items():
        picks += [s for s in sl["sections"] if s["family"] == fam][:n]
    last = {}
    items = []
    for s in picks:
        i0 = time.monotonic()
        p, how = fetch(s["url"], last)
        topic = max(s["topics"], key=lambda t: (t["weight"], t["topic"]))
        src = sources.get(s["sourceId"], {})
        lic_name, lic_url = LICENCE_URLS.get(s["licence"], (s["licence"], src.get("licenceUrl")))
        item = {"section": {"url": s["url"], "sourceId": s["sourceId"], "title": s["title"], "heading": (s["headings"] or [None])[0], "family": s["family"]}, "topic": topic, "certs": s["certs"], "fetch": how}
        if p is None:
            item["excerpt"] = None
        else:
            text, kind = plain(p, s["url"])
            a, b = excerpt_range(text, kind, item["section"]["heading"] if s["family"] == "faa" else None)
            ex = text[a:b]
            figs = [[a + m.start(), a + m.end()] for m in FIGURE.finditer(ex)]
            item["excerpt"] = {"format": kind, "textSha256": hashlib.sha256(text.encode()).hexdigest(), "range": [a, b], "excerptSha256": hashlib.sha256(ex.encode()).hexdigest(), "chars": b - a, "figureExclusions": figs}
        meta = page_meta(p) if p else {"authors": [], "licenceVersion": None}
        item["tasl"] = {
            "title": f"{src.get('work') or s['title']}: {s['title']}",
            "author": meta["authors"] or src.get("authors") or src.get("publisher"),
            "authorField": "page authorname tags" if meta["authors"] else ("authors" if src.get("authors") else "publisher only"),
            "licenceVersionOnPage": meta["licenceVersion"],
            "source": s["url"],
            "licence": lic_name,
            "licenceUrl": lic_url,
            "retrieved": datetime.date.fromtimestamp(p.stat().st_mtime).isoformat() if p else None,
            "contentHash": item["excerpt"]["textSha256"] if item["excerpt"] else None,
            "changes": ["excerpted"] + (["figure omitted, not openly licensed"] if item["excerpt"] and item["excerpt"]["figureExclusions"] else []),
            "bySa": s["bySa"],
        }
        item["prepSeconds"] = round(time.monotonic() - i0, 2)
        items.append(item)
    judged = json.loads(JUDGED.read_text()) if JUDGED.exists() else {}
    for it in items:
        j = judged.get(it["section"]["url"])
        if j:
            it["judgement"] = j
    verdicts = [it["judgement"]["verdict"] for it in items if "judgement" in it]
    out = {
        "plan": "bkt-pj8is plan v2: review item = topic, section, excerpt range, TASL, figure exclusions",
        "judgementKind": "proxy: agent judgement standing in for a reviewer; the human pilot comes later",
        "built": datetime.date.today().isoformat(),
        "pick": "first N slice sections by weight per family: " + json.dumps(PICK),
        "prepSecondsTotal": round(time.monotonic() - t0, 1),
        "summary": {"items": len(items), "judged": len(verdicts), "approve": verdicts.count("approve"), "reject": verdicts.count("reject"), "wrongTopic": verdicts.count("wrong topic")},
        "estimate": estimate(verdicts),
        "items": items,
    }
    OUT.write_text(json.dumps(out, ensure_ascii=False, indent=1))
    json.dump(out["summary"] | {"prepSecondsTotal": out["prepSecondsTotal"]}, sys.stdout)


def show():
    out = json.loads(OUT.read_text())
    for it in out["items"]:
        e = it["excerpt"]
        print("=" * 80)
        print(it["section"]["family"], "|", it["topic"]["topic"], "|", it["section"]["title"], "|", it["section"]["heading"], "|", it["tasl"]["licence"], "| figs", len(e["figureExclusions"]) if e else None)
        if e:
            p = raw_path(it["section"]["url"])
            text, _ = plain(p, it["section"]["url"])
            print(text[e["range"][0]:e["range"][0] + 700].replace("\n", " "))


QUEUE = ROOT / "data" / "teach" / "review-queue.json"
OUT2 = ROOT / "data" / "teach" / "pilot-20-round2.json"
JUDGED2 = ROOT / "data" / "teach" / "pilot-20-round2-judgements.json"
ROUND2_SEED = 2028


def build2():
    import random
    q = json.loads(QUEUE.read_text())
    seen = {it["section"]["url"] for it in json.loads(OUT.read_text())["items"]}
    pool = [i for i in q["items"] if i["kind"] == "lesson" and i["section"]["url"] not in seen]
    random.seed(ROUND2_SEED)
    pick = random.sample(pool, 20)
    judged = json.loads(JUDGED2.read_text()) if JUDGED2.exists() else {}
    for it in pick:
        if it["id"] in judged:
            it["judgement"] = judged[it["id"]]
    verdicts = [it["judgement"]["verdict"] for it in pick if "judgement" in it]
    out = {
        "plan": "bkt-pj8is plan v2 after mechanical filters",
        "judgementKind": "proxy: agent judgement standing in for a reviewer; the human pilot comes later",
        "draw": f"random.seed({ROUND2_SEED}), 20 lesson items from review-queue.json not in pilot round 1",
        "summary": {"items": len(pick), "judged": len(verdicts), "approve": verdicts.count("approve"), "reject": verdicts.count("reject"), "wrongTopic": verdicts.count("wrong topic")},
        "estimate": estimate(verdicts),
        "items": pick,
    }
    OUT2.write_text(json.dumps(out, ensure_ascii=False, indent=1))
    json.dump(out["summary"], sys.stdout)


def show2():
    for it in json.loads(OUT2.read_text())["items"]:
        text, _ = plain(raw_path(it["section"]["url"]), it["section"]["url"])
        a = it["excerpt"]["range"][0]
        print("=" * 60)
        print(it["id"], "|", it["family"], "|", it["topic"]["cert"], "|", it["topic"]["topic"], "|", it["section"]["title"], "|", it["section"]["heading"], "|", it["tasl"]["licence"])
        print(text[a:a + 450].replace("\n", " "))


if __name__ == "__main__":
    {"build": build, "show": show, "build2": build2, "show2": show2}[sys.argv[1]]()
