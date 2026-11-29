#!/usr/bin/env python3
import datetime
import gzip
import hashlib
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import teach_common as tc

ROOT = Path(__file__).resolve().parent.parent
SLICE = ROOT / "data" / "teach" / "first-slice.json"
OUT = ROOT / "data" / "teach" / "review-queue.json"
INDEX = ROOT / "data" / "opensources" / "index" / "federal.jsonl.gz"
ACS_FOR_CERT = {
    "faa-private-pilot": "Private Pilot for Airplane Category",
    "faa-commercial-pilot": "Commercial Pilot for Airplane Category",
    "faa-instrument-rating": "Instrument Rating – Airplane",
    "faa-atp": "Airline Transport Pilot and Type Rating for Airplane",
    "faa-cfi": "Flight Instructor for Airplane Category",
    "faa-part-107": "Remote Pilot - Small Unmanned Aircraft Systems",
    "faa-amt": "Aviation Mechanic General, Airframe, and Powerplant",
}


def item_id(kind, url, extra=""):
    return kind + ":" + hashlib.sha1((url + "|" + extra).encode()).hexdigest()[:16]


def tasl(work, title, ex, url):
    changes = ["excerpted"] + (["figure omitted, not openly licensed"] if ex["figureExclusions"] else [])
    return {"title": f"{work}: {title}" if work else title, "author": ex["credit"], "authorField": ex["creditField"], "source": url, "licence": ex["licence"]["name"], "licenceVersion": ex["licence"]["version"], "licenceUrl": ex["licence"]["url"], "retrieved": ex["retrieved"], "contentHash": ex["textSha256"], "changes": changes}


def lesson_items(sl):
    out = []
    for s in sl["sections"]:
        ex = s["excerpt"]
        top = max(s["topics"], key=lambda t: (t["weight"], t["topic"]))
        out.append({
            "id": item_id("lesson", s["url"]),
            "kind": "lesson",
            "family": s["family"],
            "topic": top,
            "topics": s["topics"],
            "certs": s["certs"],
            "section": {"url": s["url"], "sourceId": s["sourceId"], "title": s["title"], "heading": (s["headings"] or [None])[0]},
            "excerpt": {k: ex[k] for k in ("format", "textSha256", "range", "excerptSha256", "chars")},
            "figureExclusions": ex["figureExclusions"],
            "tasl": tasl(ex["work"], s["title"], ex, s["url"]),
            "bySa": s["bySa"],
            "status": "pending",
            "reviewedBy": None,
            "reviewedAt": None,
            "reviewedHash": None,
        })
    return out


def practice_items(fetcher, srcs):
    rows = [json.loads(l) for l in gzip.open(INDEX, "rt")]
    out = []
    missing = []
    for cert, prefix in ACS_FOR_CERT.items():
        row = next((r for r in rows if r["work"] == "Airman Certification Standards" and r["sectionTitle"].startswith(prefix) and r["url"].lower().endswith(".pdf")), None)
        if not row:
            missing.append({"cert": cert, "reason": "no ACS PDF in the open sources index"})
            continue
        sec = {"family": "faa", "url": row["url"], "sourceId": row["sourceId"], "title": row["sectionTitle"], "headings": [], "licence": row["licence"], "certs": [cert]}
        ex, why = tc.check_section(sec, fetcher, srcs)
        if ex is None:
            missing.append({"cert": cert, "reason": "; ".join(why)})
            continue
        out.append({
            "id": item_id("practice", row["url"], cert),
            "kind": "practice",
            "practiceSource": "FAA Airman Certification Standards",
            "answers": "none printed; learner attempts the task element, then checks the cited handbook section",
            "family": "faa",
            "certs": [cert],
            "section": {"url": row["url"], "sourceId": row["sourceId"], "title": row["sectionTitle"], "heading": None},
            "excerpt": {k: ex[k] for k in ("format", "textSha256", "range", "excerptSha256", "chars")},
            "figureExclusions": ex["figureExclusions"],
            "tasl": tasl(ex["work"], row["sectionTitle"], ex, row["url"]),
            "bySa": False,
            "status": "pending",
            "reviewedBy": None,
            "reviewedAt": None,
            "reviewedHash": None,
        })
    return out, missing


def main():
    sl = json.loads(SLICE.read_text())
    fetcher = tc.Fetcher()
    srcs = tc.sources()
    lessons = lesson_items(sl)
    practice, missing = practice_items(fetcher, srcs)
    notbuilt = missing + [
        {"source": "FAA sample knowledge test questions", "reason": "not in the open sources index; add the published sample question PDFs first"},
        {"source": "OpenStax student-edition answer keys", "reason": "answer key pages are not in the open sources index; add them before building answer items"},
    ]
    items = lessons + practice
    out = {
        "built": datetime.date.today().isoformat(),
        "gate": "an item ships only with status approved, reviewedBy, reviewedAt and reviewedHash equal to excerpt.excerptSha256 (scripts/teach-gate.mjs)",
        "counts": {"lesson": len(lessons), "practice": len(practice), "pending": sum(1 for i in items if i["status"] == "pending")},
        "notBuilt": notbuilt,
        "items": items,
    }
    OUT.write_text(json.dumps(out, ensure_ascii=False, indent=1))
    json.dump(out["counts"] | {"notBuilt": len(notbuilt)}, sys.stdout)


if __name__ == "__main__":
    main()
