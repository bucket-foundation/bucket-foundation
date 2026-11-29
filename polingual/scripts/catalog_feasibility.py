#!/usr/bin/env python3
import argparse
import gzip
import hashlib
import json
import math
import os
import sys
import unicodedata
from collections import Counter, defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import open_catalog as oc

SIZES = (100, 300, 500, 1000, 2000, 4000)
MIN_TOKENS, MAX_TOKENS, RAW_FLOOR = 40, 120, 0.90
BAND, MAX_NEW, NEW_SHARE, UNKNOWN_BELOW = (0.95, 0.98), 3, 0.05, 0.5
MIN_GLOSS, GLOSS_SHARE = 2.0, 0.05
POINTS = (0, 10, 25, 50, 75, 90, 100)
MANIFEST = oc.HERE.parent / "data/frequency-manifest.json"
RANKS = Path(os.environ.get("POLINGUAL_RANKS_DIR", oc.ib.ROOT / "_intake/polingual-frequency"))


def fold(word):
    return unicodedata.normalize("NFC", word.strip()).casefold()


def parse_ranks(text):
    ranks, heads = {}, {}
    for line in text.splitlines()[1:]:
        folded, surface, lemma, lemma_rank, derived = line.split("\t")
        rank = int(lemma_rank or surface or 0)
        if not rank or derived == "1" or not any(c.isalpha() for c in folded):
            continue
        ranks[folded] = min(rank, ranks.get(folded, rank))
        if lemma_rank and fold(lemma) == folded:
            heads[folded] = min(int(lemma_rank), heads.get(folded, rank))
    return ranks, sorted(heads, key=lambda w: (heads[w], w))


def load_ranks(lang, manifest, folder=RANKS):
    row = manifest["languages"][lang]
    raw = gzip.decompress((folder / f"{lang}.tsv.gz").read_bytes())
    if hashlib.sha256(raw).hexdigest() != row["table_sha256"]:
        sys.exit(f"catalog_feasibility: {lang} rank table differs from the tracked manifest")
    return parse_ranks(raw.decode("utf-8"))


def keys(page):
    return [("unmapped" if t.get("unmapped") else "word", fold(t["lemma"])) for t in page["tokens"]]


def raw_coverage(tokens, p):
    return sum(p(t) for t in tokens) / len(tokens) if tokens else 0.0


def selector_allows(tokens, p, rank, targets=()):
    n, distinct = len(tokens), sorted(set(tokens), key=lambda t: (t[1], t[0]))
    unknown = [t for t in distinct if p(t) < UNKNOWN_BELOW]
    room = min(MAX_NEW, math.floor(NEW_SHARE * n))
    pool = set(targets or distinct)
    new = sorted((t for t in unknown if t in pool), key=lambda t: (rank(t), t[1], t[0]))[:max(0, room)]
    glossed = set(unknown) - set(new)
    coverage = sum(1.0 if t in glossed else p(t) for t in tokens) / n if n else 0.0
    return (n >= MIN_TOKENS and BAND[0] <= coverage <= BAND[1] and 1 <= len(new) <= MAX_NEW
            and len(new) <= NEW_SHARE * n and len(glossed) <= max(MIN_GLOSS, GLOSS_SHARE * n))


def first_unit(pages, start, p, rank):
    tokens = []
    for end in range(start, len(pages)):
        tokens = tokens + pages[end]
        if len(tokens) > MAX_TOKENS:
            return None
        if len(tokens) >= MIN_TOKENS and raw_coverage(tokens, p) >= RAW_FLOOR and selector_allows(tokens, p, rank):
            return start, end
    return None


def percentile(values, point):
    values = sorted(values)
    return values[max(0, math.ceil(point / 100 * len(values)) - 1)]


def runs(pages):
    out = []
    for start in range(len(pages)):
        tokens = []
        for page in pages[start:]:
            tokens = tokens + page
            if len(tokens) > MAX_TOKENS:
                break
            if len(tokens) >= MIN_TOKENS:
                out.append(tokens)
    return out


def simulate(stories, ranks, heads, size):
    known = set(heads[:size])
    p = lambda t: 1.0 if t[0] == "word" and t[1] in known else 0.0
    rank = lambda t: ranks.get(t[1], math.inf) if t[0] == "word" else math.inf
    item_raw = [raw_coverage([t for page in s for t in page], p) for s in stories]
    run_raw = [raw_coverage(t, p) for s in stories for t in runs(s)]
    starts = [[first_unit(s, n, p, rank) for n in range(len(s))] for s in stories]
    return {"known": len(known), "items": len(stories), "itemsMatched": sum(r >= RAW_FLOOR for r in item_raw),
            "itemsWithUnit": sum(any(u) for u in starts), "itemsWithUnitAtPage1": sum(u[0] is not None for u in starts),
            "startPages": sum(len(u) for u in starts), "units": sum(x is not None for u in starts for x in u),
            "runs": len(run_raw), "runsAtRawFloor": sum(r >= RAW_FLOOR for r in run_raw),
            "itemRaw": [percentile(item_raw, q) for q in POINTS],
            "runRaw": [percentile(run_raw, q) for q in POINTS] if run_raw else []}


def collect(out):
    found = oc.verify(out)
    if found:
        sys.exit(f"catalog_feasibility: catalog fails verify: {found[:3]}")
    manifest, catalog = oc.read_json(MANIFEST), oc.read_json(out / "catalog.json")
    by = defaultdict(list)
    for entry in catalog["items"]:
        by[entry["lang"]].append([keys(p) for p in oc.read_json(out / entry["file"])["pages"]])
    results = {}
    for lang, stories in sorted(by.items()):
        pack = "zh" if lang == "zh-Hans" else lang
        ranks, heads = load_ranks(pack, manifest)
        tokens = Counter(kind for s in stories for page in s for kind, _ in page)
        row = manifest["languages"][pack]
        results[lang] = {"source": row["source"], "licence": row["licence"], "tableSha256": row["table_sha256"],
                         "tokens": sum(tokens.values()), "unmapped": tokens["unmapped"],
                         "sizes": {n: simulate(stories, ranks, heads, n) for n in SIZES}}
    return results, oc.sha256((out / "catalog.json").read_bytes())


def percents(values):
    return " / ".join(f"{100 * v:.1f}" for v in values) or "none"


def report(results, digest):
    langs, none = sorted(results), [x for x in oc.LANGS if x not in results]
    total = lambda n, k: sum(results[x]["sizes"][n][k] for x in langs)
    lines = ["# Read Feasibility Gate", "",
             "Simulation only. It proves no learning benefit. The N most frequent words have p = 1 and every other word has "
             "p = 0. Unmapped tokens have p = 0 and stay in every count.", "",
             f"Catalog: {total(SIZES[0], 'items')} items in {len(langs)} languages, sha256 `{digest}`. "
             "Script: `polingual/scripts/catalog_feasibility.py`. Thresholds come from the Round 2 Contract and "
             "`InputSelector.swift`: 40 to 120 tokens, raw of at least 0.90, a selector band of 0.95 to 0.98, 1 to 3 new "
             "words and at most max(2, 5%) glossed words. None was changed.", "",
             f"No Read item, so nothing was simulated: {', '.join(none)}.", "", "## Totals",
             "A unit is counted once per saved page that has an eligible run. A matched item has whole-story raw of at least 0.90.", "",
             "| Words | Matched items | Items with a unit | Items with a unit at page 1 | Start pages with a unit | Runs of 40 to 120 tokens | Runs with raw of 0.90 or more | Languages with no eligible unit |",
             "|---:|---:|---:|---:|---:|---:|---:|---|"]
    for n in SIZES:
        empty = [x for x in langs if not results[x]["sizes"][n]["units"]]
        lines.append(f"| {n} | {total(n, 'itemsMatched')} of {total(n, 'items')} | {total(n, 'itemsWithUnit')} | "
                     f"{total(n, 'itemsWithUnitAtPage1')} | {total(n, 'units')} of {total(n, 'startPages')} | {total(n, 'runs')} | "
                     f"{total(n, 'runsAtRawFloor')} | {len(empty)}: {', '.join(empty) or 'none'} |")
    lines += ["", "## Results by Language",
              f"Percentiles are {', '.join(f'p{q}' for q in POINTS)} by nearest rank, in percent. Runs overlap.", "",
              "| Language | Words | Matched items | Items with a unit | At page 1 | Units / start pages | Item raw | Run raw |",
              "|---|---:|---:|---:|---:|---:|---|---|"]
    for lang in langs:
        for n, r in results[lang]["sizes"].items():
            lines.append(f"| {lang} | {r['known']} | {r['itemsMatched']}/{r['items']} | {r['itemsWithUnit']} | "
                         f"{r['itemsWithUnitAtPage1']} | {r['units']}/{r['startPages']} | {percents(r['itemRaw'])} | {percents(r['runRaw'])} |")
    lines += ["", "## Unmapped Share and Frequency Source",
              "| Language | Tokens | Unmapped | Source | Licence | Table sha256 |", "|---|---:|---:|---|---|---|"]
    for lang in langs:
        r = results[lang]
        lines.append(f"| {lang} | {r['tokens']} | {r['unmapped']} ({100 * r['unmapped'] / r['tokens']:.1f}%) | {r['source']} | "
                     f"{r['licence']} | `{r['tableSha256']}` |")
    lines += ["", "## Method and Limits",
              "- Rank tables are in the repository's `_intake/polingual-frequency` folder, which git ignores. Each uncompressed "
              "table matches its sha256 in the tracked `polingual/data/frequency-manifest.json`.",
              "- The word list was fixed before the first run: case-folded headwords ordered by lemma rank, then spelling. "
              "Ranks marked as derived and entries with no letter are left out. Spellings that share a rank, such as Korean "
              "Hanja, each take a place in N and make the result lower.",
              "- The simulation reads tokens from the item files. The entry's page stats give the same raw coverage. They "
              "do not name unmapped words, so they cannot count distinct glossed words or repeat this selector check. The "
              "contract needs a rule for this before R code.",
              "- The current selector can pick an unmapped token as a new word. The port keeps that behavior.",
              "- At most 3 words can be new. With p of 0 or 1, the 0.95 to 0.98 band needs new-word tokens to be 2% to 5% of "
              "the run. A run where every word is known also fails. Gradual p values can give other results.",
              "- Due words and score order do not change whether one run is eligible, so they are not simulated. "
              "Word lemmas, some from software, have not been reviewed."]
    return "\n".join(lines) + "\n"


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--catalog", type=Path, default=oc.OUT)
    ap.add_argument("--report", type=Path, required=True)
    a = ap.parse_args(argv)
    a.report.write_text(report(*collect(a.catalog)), encoding="utf-8")


if __name__ == "__main__":
    main()
