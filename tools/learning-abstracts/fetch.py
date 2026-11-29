#!/usr/bin/env python3
from __future__ import annotations

import argparse
import hashlib
import html
import json
import os
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from difflib import SequenceMatcher
from pathlib import Path

WORKS_PATHS = (
    "learning/corpus/works.jsonl",
    "learning/research/language/sla/works.jsonl",
    "learning/research/language/multilingual/works.jsonl",
    "learning/research/polymath/works.jsonl",
)
CACHE_REL = "_intake/learning-abstracts"
OPENALEX_SELECT = "id,doi,title,publication_year,abstract_inverted_index,primary_location,best_oa_location,locations"
UNCONFIRMED = "unconfirmed"
COVERED_VERSIONS = frozenset({"vor", "unspecified"})
OPEN_LICENCES = frozenset({"cc-by", "cc-by-sa", "cc0", "public-domain"})
MIN_INTERVAL_S = 1.0
TITLE_MATCH = 0.9
MAILTO = os.environ.get("BUCKET_POLITE_MAILTO", "").strip()
USER_AGENT = "BucketLearningAbstracts/0.1" + (f" (mailto:{MAILTO})" if MAILTO else "")

_last_request = [0.0]
_exhausted: set[str] = set()
LONG_RETRY_S = 120


class RateLimited(Exception):
    pass


def _throttle() -> None:
    wait = MIN_INTERVAL_S - (time.monotonic() - _last_request[0])
    if wait > 0:
        time.sleep(wait)
    _last_request[0] = time.monotonic()


def _get_json(url: str, params: dict[str, str]) -> dict | None:
    host = urllib.parse.urlparse(url).netloc
    if host in _exhausted:
        raise RateLimited(host)
    if MAILTO:
        params = {**params, "mailto": MAILTO}
    full = f"{url}?{urllib.parse.urlencode(params)}" if params else url
    for attempt in range(4):
        _throttle()
        req = urllib.request.Request(full, headers={"User-Agent": USER_AGENT, "Accept": "application/json"})
        try:
            with urllib.request.urlopen(req, timeout=30) as resp:
                return json.loads(resp.read().decode("utf-8"))
        except urllib.error.HTTPError as exc:
            if exc.code == 404:
                return None
            if exc.code in (429, 500, 502, 503, 504):
                retry = float(exc.headers.get("Retry-After") or 2 ** (attempt + 1))
                if retry > LONG_RETRY_S:
                    _exhausted.add(host)
                    print(json.dumps({"rate_limited": host, "retry_after_s": retry}), file=sys.stderr, flush=True)
                    raise RateLimited(host)
                time.sleep(retry)
                continue
            return None
        except (urllib.error.URLError, TimeoutError, json.JSONDecodeError):
            time.sleep(2 ** (attempt + 1))
    raise RateLimited(host)


def _cached(cache: Path, kind: str, key: str, fetch) -> dict | None:
    path = cache / kind / f"{hashlib.sha256(key.encode()).hexdigest()[:32]}.json"
    if path.is_file():
        return json.loads(path.read_text(encoding="utf-8")).get("data")
    try:
        data = fetch()
    except RateLimited:
        return None
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps({"key": key, "data": data}, ensure_ascii=False), encoding="utf-8")
    return data


def rebuild_inverted(index: dict[str, list[int]] | None) -> str | None:
    if not index:
        return None
    slots: dict[int, str] = {}
    for word, positions in index.items():
        for p in positions:
            slots[p] = word
    text = " ".join(slots[i] for i in sorted(slots))
    return text.strip() or None


def strip_jats(raw: str | None) -> str | None:
    if not raw:
        return None
    text = re.sub(r"<jats:title>.*?</jats:title>", " ", raw, flags=re.S | re.I)
    text = html.unescape(re.sub(r"<[^>]+>", " ", text))
    text = re.sub(r"\s+", " ", text).strip()
    text = re.sub(r"^(abstract|summary)[:.\s]+", "", text, flags=re.I)
    return text or None


def norm_title(t: str | None) -> str:
    return re.sub(r"[^a-z0-9 ]", "", re.sub(r"\s+", " ", (t or "").lower())).strip()


def doi_of(work: dict) -> str | None:
    ref = (work.get("doi_or_url") or "").strip()
    if ref.lower().startswith("10."):
        return ref
    m = re.search(r"doi\.org/(10\.\S+)", ref, flags=re.I)
    return m.group(1) if m else None


def openalex_licence(rec: dict) -> tuple[str | None, str | None]:
    locs = [rec.get("best_oa_location"), rec.get("primary_location"), *(rec.get("locations") or [])]
    for loc in locs:
        if loc and loc.get("license"):
            return loc["license"], loc.get("landing_page_url")
    return None, None


def licence_started(lic: dict, today: str) -> bool:
    start = (lic.get("start") or {}).get("date-time") or ""
    return not start or start[:10] <= today


def crossref_licences(msg: dict, today: str | None = None, corroborated: str | None = None) -> list[str]:
    today = today or time.strftime("%Y-%m-%d", time.gmtime())
    found = []
    for lic in msg.get("license") or []:
        url = lic.get("URL") or ""
        if "creativecommons.org" not in url:
            continue
        version = lic.get("content-version") or "unspecified"
        if version not in COVERED_VERSIONS or not licence_started(lic, today):
            continue
        m = re.search(r"/(licenses|publicdomain)/([a-z0-9-]+)", url)
        label = ("public-domain" if m.group(1) == "publicdomain" else f"cc-{m.group(2)}") if m else "cc"
        if version == "unspecified" and label != corroborated:
            continue
        found.append(label)
    return found


def crossref_licence(msg: dict) -> str | None:
    found = crossref_licences(msg)
    return found[0] if found else None


def redistributable(licence: str | None, confirmed: bool = False) -> bool:
    return confirmed and licence in OPEN_LICENCES


def openalex_by_doi(cache: Path, doi: str) -> dict | None:
    return _cached(cache, "openalex", f"doi:{doi.lower()}", lambda: _get_json(
        f"https://api.openalex.org/works/doi:{urllib.parse.quote(doi, safe='/')}", {"select": OPENALEX_SELECT}))


def openalex_by_title(cache: Path, title: str, year: int | None) -> dict | None:
    data = _cached(cache, "openalex-search", f"title:{norm_title(title)}", lambda: _get_json(
        "https://api.openalex.org/works", {"search": title, "per-page": "5", "select": OPENALEX_SELECT}))
    want = norm_title(title)
    for rec in (data or {}).get("results") or []:
        if SequenceMatcher(None, want, norm_title(rec.get("title"))).ratio() < TITLE_MATCH:
            continue
        if year and rec.get("publication_year") and abs(rec["publication_year"] - year) > 1:
            continue
        return rec
    return None


def crossref_by_title(cache: Path, title: str, year: int | None) -> dict | None:
    data = _cached(cache, "crossref-search", f"title:{norm_title(title)}", lambda: _get_json(
        "https://api.crossref.org/works", {"query.bibliographic": title, "rows": "5", "select": "DOI,title,issued,abstract,license"}))
    want = norm_title(title)
    for item in ((data or {}).get("message") or {}).get("items") or []:
        if SequenceMatcher(None, want, norm_title((item.get("title") or [""])[0])).ratio() < TITLE_MATCH:
            continue
        got_year = ((item.get("issued") or {}).get("date-parts") or [[None]])[0][0]
        if year and got_year and abs(got_year - year) > 1:
            continue
        return item
    return None


def crossref_by_doi(cache: Path, doi: str) -> dict | None:
    data = _cached(cache, "crossref", f"doi:{doi.lower()}", lambda: _get_json(
        f"https://api.crossref.org/works/{urllib.parse.quote(doi, safe='/')}", {}))
    return (data or {}).get("message")


def resolve(cache: Path, work: dict) -> dict | None:
    doi = doi_of(work)
    rec = openalex_by_doi(cache, doi) if doi else None
    if rec is None and not doi and work.get("title") and len(norm_title(work["title"])) >= 20:
        rec = openalex_by_title(cache, work["title"], work.get("year"))
    licence, landing = openalex_licence(rec) if rec else (None, None)
    openalex_label = licence
    text = rebuild_inverted(rec.get("abstract_inverted_index")) if rec else None
    source = rec.get("id") if rec and text else None
    doi = doi or ((rec or {}).get("doi") or "").replace("https://doi.org/", "") or None
    if not doi and not text and work.get("title") and len(norm_title(work["title"])) >= 20:
        hit = crossref_by_title(cache, work["title"], work.get("year"))
        doi = (hit or {}).get("DOI")
    confirmed = False
    if doi:
        msg = crossref_by_doi(cache, doi)
        if msg:
            licence = licence or crossref_licence(msg)
            confirmed = licence in crossref_licences(msg, None, openalex_label)
            if not text:
                text = strip_jats(msg.get("abstract"))
                source = f"https://api.crossref.org/works/{doi}" if text else None
    if not text or len(text) < 80:
        return None
    return {"text": text, "source": source, "licence": licence, "landing": landing, "confirmed": confirmed}


def apply(work: dict, got: dict, cache: Path) -> dict:
    sha = hashlib.sha256(got["text"].encode("utf-8")).hexdigest()
    text_dir = cache / "text"
    text_dir.mkdir(parents=True, exist_ok=True)
    (text_dir / f"{sha}.txt").write_text(got["text"], encoding="utf-8")
    open_text = redistributable(got["licence"], got.get("confirmed", False))
    unconfirmed = got["licence"] in OPEN_LICENCES and not open_text
    fields = {
        "abstract": got["text"] if open_text else None,
        "abstract_sha256": sha,
        "abstract_source": got["source"],
        "abstract_licence": UNCONFIRMED if unconfirmed else got["licence"],
        "abstract_redistributable": open_text,
    }
    if unconfirmed:
        fields["abstract_licence_recorded"] = got["licence"]
    out: dict = {}
    for k, v in work.items():
        if k in fields:
            continue
        out[k] = v
        if k == "abstract" or (k == "contested" and "abstract" not in work):
            out.update(fields)
    if "abstract_sha256" not in out:
        out.update(fields)
    return out


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", default=".")
    ap.add_argument("--limit", type=int, default=0)
    ap.add_argument("--dry-run", action="store_true")
    args = ap.parse_args(argv)
    root = Path(args.root).resolve()
    cache = root / CACHE_REL
    stats = {"works": 0, "had_abstract": 0, "fetched": 0, "redistributable": 0, "hash_only": 0, "missing": 0}
    seen = 0
    for rel in WORKS_PATHS:
        path = root / rel
        rows = [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]
        out_rows = []
        for w in rows:
            stats["works"] += 1
            has = isinstance(w.get("abstract"), str) or bool(w.get("abstract_sha256"))
            if has or (args.limit and seen >= args.limit):
                stats["had_abstract"] += has
                out_rows.append(w)
                continue
            seen += 1
            got = resolve(cache, w)
            if not got:
                stats["missing"] += 1
                out_rows.append(w)
                continue
            new = apply(w, got, cache)
            stats["fetched"] += 1
            stats["redistributable" if new["abstract_redistributable"] else "hash_only"] += 1
            out_rows.append(new)
            if seen % 50 == 0:
                print(json.dumps({"progress": seen, **stats}), file=sys.stderr, flush=True)
        if not args.dry_run:
            path.write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in out_rows), encoding="utf-8")
    print(json.dumps(stats))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
