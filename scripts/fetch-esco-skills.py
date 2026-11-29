#!/usr/bin/env python3
import csv
import json
import time
import urllib.parse
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
RAW = ROOT / "data" / "certgraph-raw"
OUT = RAW / "esco-occupations.jsonl"
API = "https://ec.europa.eu/esco/api/resource/occupation?language=en&selectedVersion=v1.1.0&uri="


def uris():
    rows = list(csv.reader(open(RAW / "esco-onet.csv", encoding="utf-8-sig")))
    head = next(i for i, r in enumerate(rows) if r and r[0] == "O*NET Id")
    return sorted({r[3] for r in rows[head + 1 :] if "/esco/occupation/" in r[3]})


def fetch(uri):
    for attempt in range(4):
        try:
            with urllib.request.urlopen(API + urllib.parse.quote(uri, safe=""), timeout=30) as r:
                d = json.load(r)
            links = d.get("_links", {})
            return {
                "uri": uri,
                "title": d.get("title"),
                "isco": [b.get("uri") for b in links.get("broaderIscoGroup", [])],
                "essential": [[s["uri"], s["title"]] for s in links.get("hasEssentialSkill", [])],
                "optional": [[s["uri"], s["title"]] for s in links.get("hasOptionalSkill", [])],
                "regulated": bool(links.get("regulatedProfessionNote")),
            }
        except Exception as e:
            if attempt == 3:
                print("skip", uri, e)
                return None
            time.sleep(2 * (attempt + 1))


def main():
    done = set()
    if OUT.exists():
        done = {json.loads(l)["uri"] for l in OUT.open()}
    todo = [u for u in uris() if u not in done]
    with OUT.open("a") as out, ThreadPoolExecutor(max_workers=6) as pool:
        for rec in pool.map(fetch, todo):
            if rec:
                out.write(json.dumps(rec, ensure_ascii=False) + "\n")
                out.flush()


if __name__ == "__main__":
    main()
