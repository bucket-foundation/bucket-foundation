#!/usr/bin/env python3
from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import sqlite3
import sys

from fill_ipa import IPA_COL, MANIFEST, SHIPPED, SOURCE_COL, coverage, dump, load
from fill_thin_langs import coverage as thin_coverage

PACKS = os.path.expanduser(os.environ.get("POLINGUAL_PACKS", "~/agfarms/.polingual-packs-kaikki"))
EDGE = re.compile(r"^[\s.,;:!?¡¿\"'«»()…]+|[\s.,;:!?¡¿\"'«»()…]+$")


def variants(surface: str) -> list[str]:
    s = EDGE.sub("", surface)
    out = [surface, s, s.lower(), s[:1].upper() + s[1:]]
    return list(dict.fromkeys(v for v in out if v))


def pack_lookup(lang: str):
    path = os.path.join(PACKS, f"{lang}.sqlite")
    if not os.path.exists(path):
        return None
    db = sqlite3.connect(f"file:{path}?mode=ro", uri=True)

    def find(surface: str) -> str | None:
        for v in variants(surface):
            row = db.execute("select ipa from words where surface = ? and ipa != '' order by id limit 1", (v,)).fetchone()
            if row:
                return row[0]
        return None

    return find


def tsv_lookup(path: str):
    table: dict[str, str] = {}
    with open(path, encoding="utf-8") as f:
        for line in f:
            word, _, ipa = line.rstrip("\n").partition("\t")
            if ipa:
                table.setdefault(word, ipa)

    def find(surface: str) -> str | None:
        return next((table[v] for v in variants(surface) if v in table), None)

    return find


def first_ipa(ipa: str) -> str:
    return re.split(r",\s*(?=[/\[])", ipa.strip())[0]


def replace_llm(rows: list, lookups: dict) -> dict[str, dict[str, int]]:
    stats: dict[str, dict[str, int]] = {}
    for r in rows:
        if r[SOURCE_COL] != "llm":
            continue
        lang = r[1]
        s = stats.setdefault(lang, {"wiktionary": 0, "dropped": 0})
        find = lookups.get(lang)
        ipa = find(r[2]) if find else None
        if ipa:
            r[IPA_COL], r[SOURCE_COL] = first_ipa(ipa), "wiktionary"
            s["wiktionary"] += 1
        else:
            r[IPA_COL], r[SOURCE_COL] = None, None
            s["dropped"] += 1
    return stats


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--shipped", default=SHIPPED)
    ap.add_argument("--manifest", default=MANIFEST)
    ap.add_argument("--en-tsv", required=True)
    args = ap.parse_args()

    rows = load(args.shipped)
    langs = sorted({r[1] for r in rows if r[SOURCE_COL] == "llm"})
    lookups = {l: pack_lookup(l) for l in langs if l != "en"}
    lookups["en"] = tsv_lookup(args.en_tsv)
    stats = replace_llm(rows, lookups)

    manifest = json.load(open(args.manifest))
    manifest.pop("llm_validation", None)
    manifest["sources"].pop("llm", None)
    manifest["llm_replaced"] = stats
    manifest["after"] = coverage(rows)
    if "thin_langs" in manifest:
        manifest["thin_langs"]["after"] = thin_coverage(rows)
    blob = dump(rows)
    with open(args.shipped, "wb") as f:
        f.write(blob)
    manifest["shipped_sha256"] = hashlib.sha256(blob).hexdigest()
    with open(args.manifest, "w") as f:
        json.dump(manifest, f, ensure_ascii=False, indent=2, sort_keys=True)
        f.write("\n")
    print(json.dumps(stats, indent=1))
    return 0


if __name__ == "__main__":
    sys.exit(main())
