#!/usr/bin/env python3
import json
import sqlite3
import subprocess
import sys
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "data" / "certgraph" / "polingual-summary.json"
ROOTS_DB = Path.home() / "agfarms" / "bucket-foundation" / "_intake" / "photons" / "roots.sqlite"
PG = ["psql", "-h", "127.0.0.1", "-p", "5433", "-U", "bucket", "-d", "polingual", "-At", "-F", "\t", "-v", "ON_ERROR_STOP=1", "-c"]
MIN_PAIR = 50
TOP_FAMILIES = 40


def pg(sql):
    out = subprocess.run(PG + ["BEGIN READ ONLY; " + sql + "; COMMIT"], env={"PGPASSWORD": "bucket", "PATH": "/usr/bin:/bin"}, capture_output=True, text=True, check=True).stdout
    return [line.split("\t") for line in out.splitlines() if "\t" in line]


def main():
    photons = {lang: int(n) for lang, n in pg("SELECT lang, count(*) FROM photons_full GROUP BY lang") if lang}
    con = sqlite3.connect(f"file:{ROOTS_DB}?mode=ro", uri=True)
    words = {l: n for l, n in con.execute("SELECT lang, count(*) FROM word GROUP BY lang")}
    roots = {l: n for l, n in con.execute("SELECT lang, count(*) FROM root GROUP BY lang")}
    word_root = defaultdict(Counter)
    for lang, root_lang, n in con.execute("SELECT lang, root_lang, count(*) FROM word_root GROUP BY lang, root_lang"):
        word_root[root_lang][lang] = n
    etym = Counter()
    for lang, anc, rel, n in con.execute("SELECT lang, anc_lang, rel, count(*) FROM etym GROUP BY lang, anc_lang, rel"):
        if n >= MIN_PAIR and lang != anc:
            etym[(lang, anc, rel)] = n
    families = sorted(word_root.items(), key=lambda kv: -sum(kv[1].values()))[:TOP_FAMILIES]
    out = {
        "source": {
            "pgvector": "bucket-pgvector polingual.photons_full, counts per language",
            "roots": "Polingual roots.sqlite built by scripts/photon/roots_extract.py from Wiktionary via Kaikki",
            "license": "CC BY-SA 4.0 and GFDL, inherited from Wiktionary",
            "aggregation": f"counts only; etymology pairs with fewer than {MIN_PAIR} words dropped; top {TOP_FAMILIES} root families by linked words",
        },
        "languages": sorted(
            ({"lang": l, "photons": photons.get(l, 0), "words": words.get(l, 0), "roots": roots.get(l, 0)} for l in set(photons) | set(words)),
            key=lambda r: r["lang"],
        ),
        "rootFamilies": [{"rootLang": rl, "roots": roots.get(rl, 0), "words": sum(c.values()), "byLang": dict(c.most_common(25))} for rl, c in families],
        "etymology": [{"lang": l, "ancLang": a, "rel": r, "words": n} for (l, a, r), n in sorted(etym.items(), key=lambda kv: -kv[1])],
    }
    OUT.write_text(json.dumps(out, ensure_ascii=False, indent=1))
    json.dump({"languages": len(out["languages"]), "rootFamilies": len(out["rootFamilies"]), "etymologyPairs": len(out["etymology"])}, sys.stdout)


if __name__ == "__main__":
    main()
