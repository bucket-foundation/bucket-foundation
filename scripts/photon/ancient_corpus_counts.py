#!/usr/bin/env python3
from __future__ import annotations

import argparse
import html
import json
import os
import re
import subprocess
import sys
import unicodedata
from collections import Counter
from typing import Iterable, Iterator

HERE = os.path.dirname(os.path.abspath(__file__))
REPO_ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
SRC_DIR = os.path.join(REPO_ROOT, "_intake", "polingual-frequency", "corpora-src")
OUT_DIR = os.path.join(REPO_ROOT, "_intake", "polingual-frequency", "corpora")

TEXT_BODY = re.compile(r"<text\b.*?</text>", re.S)
NOTES = re.compile(r"<(note|bibl|head|del|sic|orig|label|ref|figDesc)\b[^>]*>.*?</\1>", re.S)
TAGS = re.compile(r"<[^>]+>")
ENTITY = re.compile(r"&[a-zA-Z#0-9]+;")
WORD = re.compile(r"[^\W\d_]+(?:['’][^\W\d_]+)*")

CORPORA = {
    "la": {
        "name": "Perseus Digital Library canonical-latinLit",
        "url": "https://github.com/PerseusDL/canonical-latinLit",
        "licence": "CC-BY-SA 4.0",
        "repo": "PerseusDL-canonical-latinLit",
        "suffix": "-lat",
    },
    "grc": {
        "name": "Perseus Digital Library canonical-greekLit",
        "url": "https://github.com/PerseusDL/canonical-greekLit",
        "licence": "CC-BY-SA 4.0",
        "repo": "PerseusDL-canonical-greekLit",
        "suffix": "-grc",
    },
    "cop": {
        "name": "Coptic SCRIPTORIUM corpora",
        "url": "https://github.com/CopticScriptorium/corpora",
        "licence": "CC-BY 3.0, CC-BY 4.0, CC-BY-SA 3.0 or 4.0, or public domain text, by document; NC and academic-use documents left out",
        "repo": "CopticScriptorium-corpora",
        "conllu": True,
    },
}

UNCOVERED = {
    "sa": "Digital Corpus of Sanskrit counts (CC-BY 4.0) are romanized lemmas; the pack holds Devanagari surfaces and no IAST mapping ships in this repo",
    "got": "the open Gothic Bible editions with token data (PROIEL) carry CC-BY-NC-SA, which the CC-BY-SA packs cannot take",
    "ang": "the York-Toronto-Helsinki Old English corpus and the Dictionary of Old English corpus are licence-restricted",
    "non": "Menota and the Icelandic saga corpora with normalized Old Norse forms are licence-restricted or carry NC terms",
    "akk": "ORACC (CC-BY-SA 3.0) lemmatizes in Latin transliteration; Kaikki Akkadian headwords mix cuneiform and transliteration conventions, so counts would not join without a mapping",
    "sux": "ORACC ePSD2 (CC-BY-SA 3.0) uses citation forms that Kaikki Sumerian headwords do not share without a mapping",
    "egy": "the Thesaurus Linguae Aegyptiae (CC-BY-SA 4.0) uses Leiden Unified Transliteration while Kaikki Egyptian headwords use another scheme",
}


def norm(word: str, lang: str) -> str:
    w = unicodedata.normalize("NFD", word)
    if lang == "grc":
        w = w.replace("̀", "́")
    if lang == "la":
        w = w.replace("̄", "").replace("̆", "")
    return unicodedata.normalize("NFC", w).casefold()


def tei_tokens(text: str) -> Iterator[str]:
    for body in TEXT_BODY.findall(text) or [text]:
        body = ENTITY.sub(" ", TAGS.sub(" ", NOTES.sub(" ", body)))
        yield from WORD.findall(body)


def tei_files(root: str, suffix: str) -> Iterator[str]:
    for d, _, files in os.walk(os.path.join(root, "data")):
        for f in sorted(files):
            if f.endswith(".xml") and suffix in f and "__cts__" not in f:
                yield os.path.join(d, f)


def conllu_tokens(text: str) -> Iterator[str]:
    for line in text.splitlines():
        if not line or line.startswith("#"):
            continue
        cols = line.split("\t")
        if len(cols) > 2 and cols[0].isdigit():
            yield cols[2] if cols[2] not in ("", "_") else cols[1]


LICENCE_ATTR = re.compile(r'license="([^"]*)"')
OPEN_LICENCE = re.compile(r"creativecommons\.org/licenses/by(?:-sa)?/[34]\.0|\bCC[- ]BY(?:-SA)? [34]\.0|public domain", re.I)
CLOSED_LICENCE = re.compile(r"-nc|\bNC\b|academic use|non-?commercial", re.I)


def document_licence(conllu_path: str) -> str | None:
    d, f = os.path.split(conllu_path)
    tt = os.path.join(d[: -len("_CONLLU")] + "_TT", f[: -len(".conllu")] + ".tt") if d.endswith("_CONLLU") else None
    if not tt or not os.path.isfile(tt):
        return None
    with open(tt, encoding="utf-8", errors="replace") as fh:
        m = LICENCE_ATTR.search(fh.read(20000))
    return html.unescape(m.group(1)) if m else None


def open_licence(text: str | None) -> bool:
    return bool(text and OPEN_LICENCE.search(text) and not CLOSED_LICENCE.search(text))


def conllu_files(root: str, skipped: Counter | None = None) -> Iterator[str]:
    for d, _, files in os.walk(root):
        for f in sorted(files):
            if not f.endswith(".conllu"):
                continue
            p = os.path.join(d, f)
            lic = document_licence(p)
            if open_licence(lic):
                yield p
            elif skipped is not None:
                skipped[(lic or "no licence found")[:80]] += 1


def count(lang: str, tokens: Iterable[str]) -> Counter:
    c: Counter = Counter()
    for t in tokens:
        k = norm(t, lang)
        if k:
            c[k] += 1
    return c


def head_commit(path: str) -> str | None:
    try:
        return subprocess.run(["git", "-C", path, "rev-parse", "HEAD"], check=True, capture_output=True, text=True).stdout.strip()
    except (OSError, subprocess.CalledProcessError):
        return None


def build(lang: str, src_dir: str, out_dir: str) -> dict:
    spec = CORPORA[lang]
    root = os.path.join(src_dir, spec["repo"])
    skipped: Counter = Counter()
    if spec.get("conllu"):
        files = list(conllu_files(root, skipped))
        reader = conllu_tokens
    else:
        files = list(tei_files(root, spec["suffix"]))
        reader = tei_tokens

    def tokens() -> Iterator[str]:
        for p in files:
            with open(p, encoding="utf-8", errors="replace") as fh:
                yield from reader(fh.read())

    c = count(lang, tokens())
    os.makedirs(out_dir, exist_ok=True)
    with open(os.path.join(out_dir, f"{lang}.tsv"), "w", encoding="utf-8") as fh:
        for w, n in sorted(c.items(), key=lambda kv: (-kv[1], kv[0])):
            fh.write(f"{w}\t{n}\n")
    meta = {k: spec[k] for k in ("name", "url", "licence")}
    meta.update({"commit": head_commit(root), "files": len(files), "tokens": sum(c.values()), "types": len(c),
                 "skipped_files": sum(skipped.values()), "skipped_by_licence": dict(skipped)})
    with open(os.path.join(out_dir, f"{lang}.json"), "w", encoding="utf-8") as fh:
        json.dump(meta, fh, ensure_ascii=False, indent=2, sort_keys=True)
        fh.write("\n")
    return meta


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--src", default=SRC_DIR)
    ap.add_argument("--out", default=OUT_DIR)
    ap.add_argument("--langs", default=",".join(CORPORA))
    args = ap.parse_args()
    for lang in args.langs.split(","):
        if lang in CORPORA:
            print(lang, json.dumps(build(lang, args.src, args.out)), file=sys.stderr)
        else:
            print(lang, "uncovered:", UNCOVERED.get(lang, "no corpus configured"), file=sys.stderr)
    return 0


if __name__ == "__main__":
    sys.exit(main())
