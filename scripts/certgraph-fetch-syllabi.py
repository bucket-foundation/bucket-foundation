#!/usr/bin/env python3
import datetime
import hashlib
import html
import json
import re
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from certgraph_links import tokens

ROOT = Path(__file__).resolve().parent.parent
SYLLABI = ROOT / "data" / "certgraph" / "syllabi.json"
RAW = ROOT / "data" / "certgraph-raw" / "syllabi"
VERIFY = 0.6


def fetch(cid, url):
    out = RAW / f"{cid}.html"
    code = subprocess.run(["curl", "-sL", "--max-time", "25", "-A", "Mozilla/5.0 (X11; Linux x86_64)", "-o", str(out), "-w", "%{http_code}", url], capture_output=True, text=True).stdout
    if code != "200" or not out.exists():
        return code, ""
    t = re.sub(r"(?s)<(script|style).*?</\1>", " ", out.read_text(errors="ignore"))
    t = re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", t)))
    (RAW / f"{cid}.txt").write_text(t)
    return code, t


def main():
    RAW.mkdir(parents=True, exist_ok=True)
    doc = json.loads(SYLLABI.read_text())
    today = datetime.date.today().isoformat()
    for cid, s in doc["syllabi"].items():
        code, text = fetch(cid, s["url"])
        vocab = set(tokens(text))
        verified = [t for t in s["topics"] if text and sum(w in vocab for w in tokens(t)) >= VERIFY * max(len(tokens(t)), 1)]
        s["fetch"] = {"date": today, "status": int(code or 0), "sha256": hashlib.sha256(text.encode()).hexdigest() if text else None, "topicsFoundOnPage": len(verified)}
        s["verifiedTopics"] = verified
    SYLLABI.write_text(json.dumps(doc, ensure_ascii=False, indent=1))
    ok = [k for k, s in doc["syllabi"].items() if s["fetch"]["status"] == 200]
    print(json.dumps({"fetched": len(ok), "of": len(doc["syllabi"]), "topicsFoundOnPage": sum(s["fetch"]["topicsFoundOnPage"] for s in doc["syllabi"].values()), "topics": sum(len(s["topics"]) for s in doc["syllabi"].values())}))


if __name__ == "__main__":
    main()
