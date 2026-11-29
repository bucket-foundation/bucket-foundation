#!/usr/bin/env python3
import datetime
import gzip
import json
import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import teach_common as tc

INDEX = tc.ROOT / "data" / "opensources" / "index" / "libretexts.jsonl.gz"
LICENCE_URL = "https://creativecommons.org/licenses/{}/{}/"


def main():
    rows = [json.loads(l) for l in gzip.open(INDEX, "rt")]
    changed = Counter()
    checked = 0
    today = datetime.date.today().isoformat()
    for r in rows:
        p = tc.raw_path(r.get("url") or "")
        if not r.get("url") or not p.exists():
            continue
        line, _ = tc.credit_line(p)
        code, ver = tc.licence_code(line) if line else (None, None)
        if not code:
            continue
        checked += 1
        r["licenceCheckedOnPage"] = today
        r["usable"] = code in tc.USABLE
        if code != r.get("licence"):
            changed[f"{r.get('licence')} -> {code}"] += 1
            r["licenceFromIndex"] = r.get("licence")
            r["licence"] = code
            r["licenceUrl"] = LICENCE_URL.format(code[3:].lower(), ver) if code.startswith("CC-") and ver else r.get("licenceUrl")
            r["usable"] = code in tc.USABLE
    with gzip.open(INDEX, "wt") as h:
        for r in rows:
            h.write(json.dumps(r, ensure_ascii=False) + "\n")
    json.dump({"rows": len(rows), "checkedOnPage": checked, "changed": sum(changed.values()), "byChange": dict(changed)}, sys.stdout, indent=1)


if __name__ == "__main__":
    main()
