#!/usr/bin/env python3
import argparse
import datetime
import hashlib
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import teach_common as tc


def recheck(item, fetcher):
    url = item["section"]["url"]
    p = tc.raw_path(url)
    if fetcher:
        if p.exists():
            p.rename(p.with_suffix(".prev"))
        got = fetcher.get(url)
        if got is None:
            prev = p.with_suffix(".prev")
            if prev.exists():
                prev.rename(p)
            return "source no longer reachable"
        p = got
    elif not p.exists():
        return "source bytes unavailable"
    text, _ = tc.plain(p)
    a, b = item["excerpt"]["range"]
    if hashlib.sha256(text[a:b].encode()).hexdigest() != item.get("reviewedHash"):
        return "source changed since review"
    line_licence, _ = tc.credit_line(p)
    if line_licence:
        code, _ = tc.licence_code(line_licence)
        if code and code not in tc.USABLE:
            return f"page licence now {code}"
    return None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--queue", default=str(tc.ROOT / "data" / "teach" / "review-queue.json"))
    ap.add_argument("--raw", default=str(tc.RAW))
    ap.add_argument("--fetch", action="store_true")
    a = ap.parse_args()
    tc.RAW = Path(a.raw)
    path = Path(a.queue)
    q = json.loads(path.read_text())
    fetcher = tc.Fetcher() if a.fetch else None
    today = datetime.date.today().isoformat()
    moved = []
    checked = 0
    for item in q["items"]:
        if item.get("status") != "approved":
            continue
        checked += 1
        why = recheck(item, fetcher)
        if why:
            item["status"] = "pending"
            item["takedown"] = {"date": today, "reason": why, "previousReviewedBy": item.get("reviewedBy"), "previousReviewedAt": item.get("reviewedAt")}
            item["reviewedBy"] = item["reviewedAt"] = item["reviewedHash"] = None
            moved.append({"id": item["id"], "reason": why})
    q.setdefault("takedownRuns", []).append({"date": today, "checked": checked, "moved": len(moved)})
    path.write_text(json.dumps(q, ensure_ascii=False, indent=1))
    json.dump({"checked": checked, "moved": moved}, sys.stdout)


if __name__ == "__main__":
    main()
