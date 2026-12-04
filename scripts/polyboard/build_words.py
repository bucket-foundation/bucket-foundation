import gzip
import json
import re
import sys
import unicodedata
import zlib
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
CORPUS = ROOT / "apple/Shared/Corpus"
OUT = ROOT / "src/lib/academy/polyboard-words"
WORD = re.compile(r"^[a-z]{2,15}$")
MIN_WORDS = 1000


def fold(raw):
    kept = "".join(c for c in unicodedata.normalize("NFD", raw) if not unicodedata.category(c).startswith("M"))
    return kept.lower()


def add(words, lang, raw):
    f = fold(raw)
    if WORD.match(f):
        words.setdefault(lang, set()).add(f)


def main():
    words = {}
    for path in sorted((CORPUS / "lexicon").glob("*.tsv.z")):
        lang = path.name.split(".")[0]
        text = zlib.decompress(path.read_bytes(), -15).decode("utf-8")
        for line in text.split("\n"):
            cols = line.split("\t")
            if len(cols) >= 2 and cols[0] and not cols[0].startswith("="):
                add(words, lang, cols[0])
    for atom in json.loads((CORPUS / "lang-core.json").read_text())["atoms"]:
        for lang, form in (atom.get("forms") or {}).items():
            if isinstance(form, dict) and form.get("word"):
                add(words, lang, form["word"])
    for lang, forms in json.loads((CORPUS / "lang-layers.json").read_text())["forms"].items():
        for form in forms.values():
            if isinstance(form, str):
                add(words, lang, form)
    OUT.mkdir(parents=True, exist_ok=True)
    for old in OUT.glob("*.txt.gz"):
        old.unlink()
    for lang, ws in sorted(words.items()):
        if len(ws) < MIN_WORDS:
            continue
        data = "\n".join(sorted(ws)).encode("utf-8")
        (OUT / f"{lang}.txt.gz").write_bytes(gzip.compress(data, 9, mtime=0))
        print(lang, len(ws), file=sys.stderr)


if __name__ == "__main__":
    main()
