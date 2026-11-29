#!/usr/bin/env python3
import gzip
import json
import re
import sys
import unicodedata
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
QUEUE = ROOT / "data" / "teach" / "review-queue.json"
INDEX = ROOT / "data" / "opensources" / "index"
SOURCES = ROOT / "data" / "opensources" / "sources.json"
OUT = ROOT / "data" / "teach" / "es-map.json"
SAFETY_FAMILIES = {"faa"}
ES_WORKS = {
    "university-physics-volume-1": "Física universitaria volumen 1",
    "university-physics-volume-2": "Física universitaria volumen 2",
    "university-physics-volume-3": "Física universitaria volumen 3",
    "chemistry-2e": "Química 2ed",
    "chemistry-atoms-first-2e": "Química: Comenzando con los átomos 2ed",
    "introductory-statistics": "Introducción a la estadística",
    "introductory-business-statistics": "Introducción a la estadística empresarial",
    "precalculus-2e": "Precálculo 2ed",
    "calculus-volume-1": "Cálculo volumen 1",
    "calculus-volume-2": "Cálculo volumen 2",
    "calculus-volume-3": "Cálculo volumen 3",
}
WORK_TO_BOOK = [
    (re.compile(r"university physics.*\bI\b(?!I)|university physics volume 1", re.I), "university-physics-volume-1"),
    (re.compile(r"university physics.*\bII\b(?!I)|university physics volume 2", re.I), "university-physics-volume-2"),
    (re.compile(r"university physics.*\bIII\b|university physics volume 3", re.I), "university-physics-volume-3"),
    (re.compile(r"chemistry 2e", re.I), "chemistry-2e"),
    (re.compile(r"atoms first", re.I), "chemistry-atoms-first-2e"),
    (re.compile(r"introductory statistics", re.I), "introductory-statistics"),
    (re.compile(r"calculus volume 1", re.I), "calculus-volume-1"),
    (re.compile(r"calculus volume 2", re.I), "calculus-volume-2"),
    (re.compile(r"calculus volume 3", re.I), "calculus-volume-3"),
    (re.compile(r"precalculus 2e", re.I), "precalculus-2e"),
]
NUMBER = re.compile(r"^\s*(\d+\.\d+)[:\s]")
OTHER_ES = {"wikibooks", "otl", "osha", "libretexts"}


def fold(s):
    return "".join(c for c in unicodedata.normalize("NFD", s.lower()) if unicodedata.category(c) != "Mn")


def stems(s):
    return {w[:5] for w in re.findall(r"[a-z]{4,}", fold(s))}


def load_es():
    by_book = defaultdict(dict)
    work_ids = {}
    other = Counter()
    for f in sorted(INDEX.glob("*.jsonl.gz")):
        for line in gzip.open(f, "rt"):
            r = json.loads(line)
            if r.get("language") != "es":
                continue
            head = r["sourceId"].split(":")[0]
            if head == "openstax":
                work_ids[r["work"]] = r["sourceId"].split(":", 1)[1]
                m = NUMBER.match(r["sectionTitle"])
                if m:
                    by_book[r["sourceId"].split(":", 1)[1]][m.group(1)] = r
            elif head in OTHER_ES:
                other[head] += 1
    missing = sorted(w for w in ES_WORKS.values() if w not in work_ids)
    if missing:
        raise SystemExit(f"teach-es-map: Spanish works missing from the index: {missing}")
    es_books = {en: work_ids[w] for en, w in ES_WORKS.items()}
    return by_book, other, es_books


def english_book(item, works):
    sid = item["section"]["sourceId"]
    if sid.startswith("openstax:"):
        return sid.split(":", 1)[1], "OpenStax book id"
    work = works.get(sid, "")
    for rx, book in WORK_TO_BOOK:
        if rx.search(work) and re.search(r"openstax", work + " " + str(item["tasl"].get("author")), re.I):
            return book, f"LibreTexts remix of OpenStax: {work}"
    return None, None


def match(item, by_book, works, es_books):
    book, how = english_book(item, works)
    if not book:
        return None, "no Spanish edition indexed for this source"
    es = es_books.get(book)
    if not es:
        return None, f"no Spanish OpenStax edition of {book}"
    m = NUMBER.match(item["section"]["title"] or "")
    if not m:
        return None, "section title carries no section number"
    row = by_book.get(es, {}).get(m.group(1))
    if not row:
        return None, f"{es} has no section {m.group(1)} in the index"
    en = stems(NUMBER.sub("", item["section"]["title"]))
    shared = en & stems(row["sectionTitle"])
    if len(shared) < 2:
        return None, f"section {m.group(1)} titles share no cognate: {row['sectionTitle']}"
    return {"sourceId": row["sourceId"], "title": row["sectionTitle"], "url": row["url"], "licence": row["licence"], "usable": row["usable"]}, f"{how}; section {m.group(1)}; cognates {sorted(shared)}"


def main():
    q = json.loads(QUEUE.read_text())
    works = {s["sourceId"]: s.get("work", "") for s in json.loads(SOURCES.read_text())}
    by_book, other, es_books = load_es()
    out = []
    totals = defaultdict(Counter)
    for item in q["items"]:
        fam = item.get("family", "other")
        safety = fam in SAFETY_FAMILIES
        es, evidence = match(item, by_book, works, es_books)
        if es and not es["usable"]:
            evidence = f"Spanish counterpart {es['sourceId']} is not licence-usable"
            es = None
        status = "human" if es else ("safety-scope" if safety else "machine-needed")
        out.append({"id": item["id"], "family": fam, "kind": item["kind"], "section": item["section"]["title"], "es": es, "evidence": evidence, "status": status})
        totals[fam][status] += 1
    doc = {
        "method": "OpenStax Spanish editions matched by book and section number with a cognate check on titles; LibreTexts remixes of an OpenStax book use that book. Wikibooks es, OTL es, OSHA es and LibreTexts es rows were in the index but carry no link to an English work, so no title pairing is claimed for them. Safety-scope items get no machine translation.",
        "spanishRowsWithoutEnglishLink": dict(other),
        "esBooks": es_books,
        "totals": {f: dict(c) for f, c in sorted(totals.items())},
        "items": out,
    }
    OUT.write_text(json.dumps(doc, ensure_ascii=False, indent=1))
    json.dump(doc["totals"], sys.stdout)


if __name__ == "__main__":
    main()
