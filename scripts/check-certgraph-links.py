#!/usr/bin/env python3
import json
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path

GRAPH = Path(__file__).resolve().parent.parent / "src" / "lib" / "academy" / "certgraph" / "graph.json"


def status(url):
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    try:
        with urllib.request.urlopen(req, timeout=20) as r:
            return r.status
    except urllib.error.HTTPError as e:
        return e.code
    except Exception as e:
        return type(e).__name__


def main():
    urls = sorted({u for c in json.loads(GRAPH.read_text())["certs"] for u in c["sources"]})
    dead = []
    for u in urls:
        s = status(u)
        if s not in (200, 401, 403, 429):
            dead.append((s, u))
            print(s, u, flush=True)
        time.sleep(0.5)
    print(f"{len(urls)} urls, {len(dead)} not reachable")
    sys.exit(1 if dead else 0)


if __name__ == "__main__":
    main()
