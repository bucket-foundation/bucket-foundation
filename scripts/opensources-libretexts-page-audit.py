#!/usr/bin/env python3
import argparse
import datetime
import gzip
import json
import re
import subprocess
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
INDEX = ROOT / "data" / "opensources" / "index" / "libretexts.jsonl.gz"
COVERAGE = ROOT / "data" / "certgraph" / "coverage.json"
STATE = ROOT / "data" / "opensources-raw" / "libretexts-page-audit" / "state.jsonl"
UA = "Mozilla/5.0 (X11; Linux x86_64) bucket-opensources-index/0.1"
CODES = {
    "ccby": "CC-BY",
    "ccbysa": "CC-BY-SA",
    "ccbync": "CC-BY-NC",
    "ccbyncsa": "CC-BY-NC-SA",
    "ccbynd": "CC-BY-ND",
    "ccbyncnd": "CC-BY-NC-ND",
    "cc0": "CC0",
    "publicdomain": "PD",
    "gnu": "GPL",
    "gnugpl": "GPL",
    "gnufdl": "GFDL",
    "arr": "ARR",
    "ck12": "CK12",
}
USABLE = {"CC-BY", "CC-BY-SA", "CC0", "PD", "PD-USGov"}


def parse_page_licence(html):
    m = re.search(r"license:([a-z0-9]+)&quot;", html) or re.search(r"[\"']license:([a-z0-9]+)[\"']", html)
    if not m:
        return None, None
    v = re.search(r"licenseversion:(\d)(\d)", html)
    return CODES.get(m.group(1), "unclear"), (f"{v.group(1)}.{v.group(2)}" if v else None)


def licence_url(code, version):
    if code.startswith("CC-") and version:
        return f"https://creativecommons.org/licenses/{code[3:].lower()}/{version}/"
    if code == "CC0":
        return "https://creativecommons.org/publicdomain/zero/1.0/"
    if code == "PD":
        return "https://creativecommons.org/publicdomain/mark/1.0/"
    if code == "GFDL":
        return "https://www.gnu.org/licenses/fdl-1.3.html"
    if code == "GPL":
        return "https://www.gnu.org/licenses/gpl-3.0.html"
    return ""


def apply_page_licence(row, code, version, date):
    row["licenceCheckedOnPage"] = date
    row["licencePage"] = code
    if version:
        row["licencePageVersion"] = version
    if code != row.get("licence"):
        row.setdefault("licenceFromIndex", row.get("licence"))
        row["licence"] = code
        row["licenceUrl"] = licence_url(code, version) or row.get("licenceUrl", "")
    row["usable"] = code in USABLE
    return row


def load_state():
    out = {}
    if STATE.exists():
        for line in STATE.open():
            s = json.loads(line)
            out[s["url"]] = s
    return out


def priority_urls():
    cov = json.loads(COVERAGE.read_text())
    urls = []
    for c in cov.get("certs", {}).values():
        for t in c.get("topicList", []):
            for m in t.get("matches", []):
                if m.get("kind") == "open-section" and str(m.get("id", "")).startswith("libretexts:") and m.get("url"):
                    urls.append(m["url"])
    return list(dict.fromkeys(urls))


def fetch(url, last):
    for attempt in range(3):
        wait = last[0] + 1.0 - time.time()
        if wait > 0:
            time.sleep(wait)
        last[0] = time.time()
        try:
            req = urllib.request.Request(url, headers={"User-Agent": UA})
            with urllib.request.urlopen(req, timeout=20) as r:
                return r.read().decode("utf-8", "replace"), None
        except urllib.error.HTTPError as e:
            if e.code in (429, 500, 502, 503, 504) and attempt < 2:
                time.sleep(10 * (attempt + 1))
                continue
            return None, f"http {e.code}"
        except Exception as e:
            if attempt < 2:
                time.sleep(5)
                continue
            return None, type(e).__name__
    return None, "retries"


def write_index(rows, state):
    for r in rows:
        s = state.get(r.get("url"))
        if s and s.get("licence"):
            apply_page_licence(r, s["licence"], s.get("version"), s["date"])
    exclude_unverified(rows)
    tmp = INDEX.with_suffix(".tmp")
    with open(tmp, "wb") as f:
        with gzip.GzipFile(fileobj=f, mode="wb", mtime=0, filename="") as g:
            g.write("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in rows).encode())
    tmp.replace(INDEX)


def exclude_unverified(rows):
    for row in rows:
        if not row.get("licenceCheckedOnPage"):
            row["usable"] = False
    return rows


def summary(rows):
    checked = [r for r in rows if r.get("licenceCheckedOnPage")]
    return {
        "rows": len(rows),
        "checked": len(checked),
        "changed": sum(1 for r in checked if r.get("licenceFromIndex") and r["licenceFromIndex"] != r["licence"]),
        "nc": sum(1 for r in checked if "-NC" in r["licence"]),
        "ncChangedFromUsable": sum(1 for r in checked if "-NC" in r["licence"] and r.get("licenceFromIndex") and "-NC" not in r["licenceFromIndex"]),
    }


def commit(stats, bead):
    subprocess.run(["git", "add", str(INDEX)], cwd=ROOT, check=True)
    msg = f"data(opensources): LibreTexts page licence audit, {stats['checked']} rows checked\n\n{stats['changed']} changed, {stats['nc']} NC. {bead}\nCo-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>"
    subprocess.run(["git", "commit", "-q", "-m", msg], cwd=ROOT)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--hours", type=float, default=4)
    ap.add_argument("--commit-every", type=int, default=5000)
    ap.add_argument("--bead", default="bkt-4mi2j")
    ap.add_argument("--no-commit", action="store_true")
    a = ap.parse_args()
    deadline = time.time() + a.hours * 3600
    rows = [json.loads(l) for l in gzip.open(INDEX, "rt")]
    state = load_state()
    done_on_page = {r["url"] for r in rows if r.get("licenceCheckedOnPage") and not r.get("licencePage")}
    all_urls = list(dict.fromkeys(r["url"] for r in rows if r.get("url")))
    known = set(all_urls)
    order = [u for u in priority_urls() if u in known] + all_urls
    todo = [u for u in dict.fromkeys(order) if u not in state and u not in done_on_page]
    print(f"{len(todo)} urls to check, {len(state)} in state", flush=True)
    STATE.parent.mkdir(parents=True, exist_ok=True)
    last = [0.0]
    since = 0
    date = datetime.date.today().isoformat()
    with STATE.open("a") as out:
        for i, url in enumerate(todo):
            if time.time() > deadline:
                print("deadline reached", flush=True)
                break
            html, err = fetch(url, last)
            code, version = parse_page_licence(html) if html else (None, None)
            s = {"url": url, "date": date, "licence": code, "version": version}
            if err or not code:
                s["error"] = err or "no licence tag"
            state[url] = s
            out.write(json.dumps(s) + "\n")
            out.flush()
            since += 1
            if (i + 1) % 50 == 0:
                print(f"  {i + 1}/{len(todo)}", flush=True)
            if since >= a.commit_every:
                write_index(rows, state)
                if not a.no_commit:
                    commit(summary(rows), a.bead)
                since = 0
    write_index(rows, state)
    stats = summary(rows)
    if not a.no_commit:
        commit(stats, a.bead)
    print(json.dumps(stats), flush=True)


if __name__ == "__main__":
    main()
