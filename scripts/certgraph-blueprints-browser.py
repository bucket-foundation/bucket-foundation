#!/usr/bin/env python3
import datetime
import importlib.util
import json
import sys
from pathlib import Path

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parent.parent
spec = importlib.util.spec_from_file_location("blueprints", ROOT / "scripts" / "certgraph-blueprints.py")
bp = importlib.util.module_from_spec(spec)
spec.loader.exec_module(bp)

CHROME = "/usr/bin/chromium-browser"
PER_BROWSER = 50
TIMEOUT_MS = 30000


class Session:
    def __init__(self, pw):
        self.pw, self.browser, self.pages = pw, None, 0

    def render(self, url):
        if self.browser is None or self.pages >= PER_BROWSER:
            self.close()
            self.browser = self.pw.chromium.launch(executable_path=CHROME, args=["--disable-gpu", "--disable-dev-shm-usage"])
            self.pages = 0
        self.pages += 1
        bp.throttle(url)
        page = self.browser.new_page(user_agent=bp.UA)
        try:
            resp = page.goto(url, timeout=TIMEOUT_MS, wait_until="domcontentloaded")
            try:
                page.wait_for_load_state("networkidle", timeout=8000)
            except Exception:
                pass
            ctype = (resp.headers.get("content-type", "") if resp else "")
            return (resp.status if resp else 0), ctype, page.content().encode()
        except Exception:
            return 0, "", b""
        finally:
            page.close()

    def close(self):
        if self.browser is not None:
            self.browser.close()
            self.browser = None


def judge(c, url, fmt, doms, ctx, rec):
    doms = bp.prune(doms)
    if not bp.good(doms):
        return None, None
    ev = bp.evidence(doms, ctx.get("text", ""), ctx.get("links", []), ctx.get("ratio", 0.0))
    cand = dict(rec, sourceUrl=url, format=fmt, domains=doms, evidence=ev, method="browser")
    why = bp.validate(cand)
    return (None, dict(cand, provenance="fetched", reason=None)) if not why else (dict(rec, sourceUrl=url, format=fmt, provenance="unverified", reason=why, evidence=ev, domains=[], method="browser"), None)


def attempt(s, c, url, n):
    if url.lower().split("?")[0].endswith(".pdf"):
        code, fmt, doms, links, ctx = bp.try_url(c, url, 20 + n, None)
        return code, fmt, doms, [], ctx
    code, ctype, data = s.render(url)
    if code != 200 or not data:
        return code, None, [], [], {}
    dest = bp.RAW / f"{c['id']}-b{n}.html"
    dest.write_bytes(data)
    ctx = {}
    fmt, doms, links = bp.analyse(c["id"], url, data, 20 + n, c["name"], ctx)
    return code, fmt, doms, links, ctx


def run(c, s, old, today):
    home = old.get("sourceUrl") if old.get("provenance") == "unverified" else None
    start = [u for u in [(c.get("syllabus") or {}).get("url"), c["sources"][0], home] if u]
    rec = {k: old[k] for k in ("certId", "name", "body") if k in old}
    rec.update(fetchedAt=today, format=None, domains=[])
    failed, n, tried = None, 0, set()
    for url in dict.fromkeys(start):
        if url in tried:
            continue
        tried.add(url)
        code, fmt, doms, links, ctx = attempt(s, c, url, n)
        n += 1
        bad, good = judge(c, url, fmt, doms, ctx, rec)
        if good:
            return good
        failed = failed or bad
        for link in links[:4]:
            if link in tried:
                continue
            tried.add(link)
            lcode, lfmt, ldoms, _, lctx = attempt(s, c, link, n)
            n += 1
            bad, good = judge(c, link, lfmt, ldoms, lctx, rec)
            if good:
                return good
            failed = failed or bad
    return None if old.get("provenance") == "framework-mapped" else (failed or None)


def main():
    graph = {c["id"]: c for c in json.loads(bp.GRAPH.read_text())["certs"]}
    families = json.loads(bp.SOURCES.read_text()).get("families", [])
    owned = lambda c: any(c["body"].startswith(f["body"]) for f in families if f.get("body"))
    ids = sys.argv[1:]
    today = datetime.date.today().isoformat()
    done = 0
    with sync_playwright() as pw:
        s = Session(pw)
        try:
            for cid in ids:
                path = bp.OUT / f"{cid}.json"
                old = json.loads(path.read_text())
                if owned(graph[cid]):
                    continue
                new = run(graph[cid], s, old, today)
                if new is None:
                    old["browserTried"] = today
                    if old.get("provenance") == "blocked":
                        old["method"] = "browser"
                    new = old
                path.write_text(json.dumps(new, ensure_ascii=False, indent=1) + "\n")
                done += 1
                if done % 25 == 0:
                    print(done, "of", len(ids), cid, new["provenance"], flush=True)
        finally:
            s.close()
    bp.demote_duplicates(families)
    bp.index()


if __name__ == "__main__":
    main()
