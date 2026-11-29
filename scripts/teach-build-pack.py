#!/usr/bin/env python3
import argparse
import hashlib
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import teach_common as tc


def shippable_meta(i):
    return (
        i.get("status") == "approved"
        and bool(i.get("reviewedBy"))
        and bool(re.match(r"^\d{4}-\d{2}-\d{2}", i.get("reviewedAt") or ""))
        and i.get("reviewedHash") == (i.get("excerpt") or {}).get("excerptSha256")
    )


def build(queue, raw_dir, fetch):
    tc.RAW = Path(raw_dir)
    fetcher = tc.Fetcher() if fetch else None
    items, skipped = [], []
    for i in queue.get("items", []):
        if not shippable_meta(i):
            continue
        url = i["section"]["url"]
        p = tc.raw_path(url)
        if not p.exists() and fetcher:
            p = fetcher.get(url)
        if not p or not p.exists():
            skipped.append({"id": i["id"], "reason": "source bytes unavailable"})
            continue
        text, _ = tc.plain(p)
        a, b = i["excerpt"]["range"]
        ex = text[a:b]
        if hashlib.sha256(ex.encode()).hexdigest() != i["reviewedHash"]:
            skipped.append({"id": i["id"], "reason": "source bytes no longer match the reviewed hash"})
            continue
        items.append({"id": i["id"], "kind": i["kind"], "topic": i.get("topic"), "certs": i["certs"], "section": i["section"], "text": ex, "figureExclusions": [[x - a, y - a] for x, y in i.get("figureExclusions", [])], "tasl": i["tasl"], "bySa": i["bySa"], "reviewedBy": i["reviewedBy"], "reviewedAt": i["reviewedAt"]})
    return {"items": items, "skipped": skipped}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--queue", default=str(tc.ROOT / "data" / "teach" / "review-queue.json"))
    ap.add_argument("--raw", default=str(tc.RAW))
    ap.add_argument("--out", required=True)
    ap.add_argument("--fetch", action="store_true")
    a = ap.parse_args()
    q = json.loads(Path(a.queue).read_text()) if Path(a.queue).exists() else {"items": []}
    pack = build(q, a.raw, a.fetch)
    Path(a.out).write_text(json.dumps(pack, ensure_ascii=False))
    json.dump({"shipped": len(pack["items"]), "skipped": len(pack["skipped"])}, sys.stdout)


if __name__ == "__main__":
    main()
