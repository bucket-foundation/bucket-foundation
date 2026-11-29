#!/usr/bin/env python3
import json
import re
from pathlib import Path

import xlrd

RAW = Path(__file__).resolve().parent.parent / "data" / "certgraph-raw"
KELLY = RAW / "kelly"
LEVEL = re.compile(r"([ABC][12])")

SHEETS = {
    "en": ("en.xls", 0, 1, 3, 1),
    "it": ("it.xls", 0, 0, 2, 1),
    "ru": ("ru.xls", 0, 0, 1, 1),
    "ar": ("ar.xls", "Arabic", 4, 5, 1),
    "zh": ("zh.xls", 0, 0, 1, 1),
    "sv": ("sv.xls", "Swedish_M3_CEFR", 6, 3, 1),
}
ORDER = ["A1", "A2", "B1", "B2", "C1", "C2"]


def main():
    out = {}
    for lang, (f, sheet, wcol, lcol, start) in SHEETS.items():
        book = xlrd.open_workbook(KELLY / f)
        s = book.sheet_by_name(sheet) if isinstance(sheet, str) else book.sheet_by_index(sheet)
        words = {}
        for i in range(start, s.nrows):
            row = s.row_values(i)
            m = LEVEL.search(str(row[lcol]))
            if not m:
                continue
            for w in str(row[wcol]).split(","):
                w = w.strip()
                if not w:
                    continue
                prev = words.get(w)
                if prev is None or ORDER.index(m.group(1)) < ORDER.index(prev):
                    words[w] = m.group(1)
        out[lang] = words
    (RAW / "kelly.json").write_text(json.dumps(out, ensure_ascii=False))
    print({k: len(v) for k, v in out.items()})


if __name__ == "__main__":
    main()
