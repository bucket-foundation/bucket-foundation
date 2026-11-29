#!/usr/bin/env python3
import argparse
import json
import os
import re
import subprocess
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import open_stories as st

SRC = Path(os.environ.get("POLINGUAL_CATALOG_SRC", Path.home() / ".cache/polingual-catalog-v1-src"))
UA = "open-content-audit/1"
DELAY = 1.1
TRIES = 3
STOP_AFTER = 5
REPOS = ("global-asp", "asp-source", "pb-source", "global-pb", "guidelines-process", "sbc-source")
ATTESTED_UNTIL = "2018-11-28"
SITES = {"sbc": "https://www.storybookscanada.ca", "sv": "https://berattelser.se"}
STATUS = re.compile(r"\A(?:200|404)\Z")


class Host:
    def __init__(self, delay=DELAY, opener=urllib.request.urlopen, sleep=time.sleep):
        self.delay, self.opener, self.sleep, self.last, self.failures = delay, opener, sleep, 0.0, 0

    def read(self, url):
        for attempt in range(TRIES):
            wait = self.last + self.delay - time.monotonic()
            if wait > 0:
                self.sleep(wait)
            self.last = time.monotonic()
            try:
                with self.opener(urllib.request.Request(url, headers={"User-Agent": UA}), timeout=60) as r:
                    return 200, r.read()
            except urllib.error.HTTPError as e:
                if e.code in (401, 403, 404, 410):
                    return e.code, b""
                if e.code == 429:
                    self.sleep(60)
            except (urllib.error.URLError, TimeoutError, ConnectionError):
                pass
            self.sleep(5 * (attempt + 1))
        return 0, b""

    def get(self, url, dest):
        if dest.exists():
            return dest
        if self.failures >= STOP_AFTER:
            return None
        code, body = self.read(url)
        if not STATUS.match(str(code)):
            self.failures += 1
            st.log("stopped at", url, code)
            return None
        self.failures = 0
        if code == 404:
            return None
        dest.parent.mkdir(parents=True, exist_ok=True)
        part = dest.with_suffix(dest.suffix + ".part")
        part.write_bytes(body)
        part.replace(dest)
        return dest


def git(repo, *args):
    return subprocess.run(["git", "-C", str(SRC / "git" / repo), "-c", "core.quotepath=off", *args],
                          capture_output=True, check=True).stdout


def clone(repo):
    d = SRC / "git" / repo
    if not d.exists():
        d.parent.mkdir(parents=True, exist_ok=True)
        subprocess.run(["git", "clone", "-q", f"https://github.com/global-asp/{repo}.git", str(d)], check=True, timeout=300)


def commit_at(repo, day):
    return git(repo, "rev-list", "-1", f"--before={day}T23:59:59Z", "HEAD").decode().strip()


def story_files(repo, commit):
    out = []
    for name in git(repo, "ls-tree", "-r", "--name-only", commit).decode().splitlines():
        m = re.fullmatch(r"([a-z]+)/(\d{4})_.*\.md", name)
        if m and m[1] in st.POLINGUAL_LANGS:
            out.append((m[1], m[2], name))
    return out


def site_path(site, lang, num):
    return SRC / "site" / site / lang / f"{num}.html"


def fetch_site(site, base, jobs):
    host = Host()
    for n, (lang, num) in enumerate(jobs):
        host.get(f"{base}/stories/{lang}/{num}/", site_path(site, lang, num))
        if n % 100 == 0:
            st.log(site, n, len(jobs))


def sw_key(lang, num):
    return SRC / "storyweaver" / f"{lang}-{num}"


def sw_match(data, title):
    return [b for b in data if b["title"].strip().casefold() == title.strip().casefold()]


def fetch_storyweaver():
    host = Host()
    names = {"en": "English", "hi": "Hindi", "ta": "Tamil", "pa": "Punjabi", "sa": "Sanskrit"}
    for lang, num, name in story_files("pb-source", "HEAD"):
        text = git("pb-source", "show", f"HEAD:{name}").decode()
        if re.search(r"^\* Translation: *\S", text, re.M):
            continue
        title = text.splitlines()[0].lstrip("# ")
        q = urllib.parse.urlencode({"query": title, "languages[]": names[lang], "per_page": 10})
        p = host.get(f"{st.SW}/api/v1/books-search?{q}", sw_key(lang, num) / "search.json")
        if p is None:
            continue
        hits = sw_match(json.loads(p.read_text()).get("data") or [], title)
        for hit in hits[:3]:
            host.get(f"{st.SW}/api/v1/stories/{urllib.parse.quote(hit['slug'])}", sw_key(lang, num) / f"story-{hit['id']}.json")
    st.log("storyweaver done")


def fetch_asb():
    st.CACHE = SRC / "open-stories"
    host = Host()
    host.get(st.ASB + "/", st.CACHE / "asb_home.html")
    host.get(st.ASB + "/booklistjs.php", st.CACHE / "booklist.js")
    books = [r for r in st.parse_asb_catalog() if r["language"] in st.ASB_LANGS and r["approved"] == "1"]
    for n, r in enumerate(books):
        host.get(f"{st.ASB}/newviewer/index.php?id={int(r['id'])}", st.CACHE / "asb" / f"{int(r['id'])}.html")
        if n % 100 == 0:
            st.log("asb", n, len(books))


def fetch_originals():
    host = Host()
    ids = set()
    for p in sorted((SRC / "site").glob("*/*/*.html")):
        ids.update(re.findall(r"africanstorybook\.org/reader\.php\?id=(\d+)", p.read_text(encoding="utf-8", errors="ignore")))
    for n in sorted(ids, key=int):
        host.get(f"{st.ASB}/newviewer/index.php?id={n}", SRC / "open-stories/asb" / f"{n}.html")
    st.log("originals", len(ids))


def fetch_evidence():
    raw, pages = Host(), Host()
    for repo in ("gsn-audio", "gsn-imagebank"):
        raw.get(f"https://raw.githubusercontent.com/global-asp/{repo}/master/README.md", SRC / "evidence" / f"{repo}.md")
    for page in ("faq", "source"):
        pages.get(f"{SITES['sbc']}/about/{page}/", SRC / "evidence" / f"storybookscanada-{page}.html")


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.parse_args(argv)
    for repo in REPOS:
        clone(repo)
    core = sorted({(l, n) for l, n, _ in story_files("sbc-source", "HEAD")})
    sv = sorted({("sv", n) for l, n, _ in story_files("global-asp", "HEAD") if l == "sv"})
    jobs = [(fetch_site, "sbc", SITES["sbc"], core), (fetch_site, "sv", SITES["sv"], sv),
            (fetch_storyweaver,), (fetch_asb,)]
    with ThreadPoolExecutor(len(jobs)) as ex:
        for f in [ex.submit(*j) for j in jobs]:
            f.result()
    fetch_originals()
    fetch_evidence()


if __name__ == "__main__":
    main()
