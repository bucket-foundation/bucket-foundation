#!/usr/bin/env python3
import argparse
import json
import os
import re
import subprocess
import sys
import urllib.parse
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import open_stories as st
import polite_fetch

SRC = Path(os.environ.get("POLINGUAL_CATALOG_SRC", Path.home() / ".cache/polingual-catalog-v1-src"))
REPOS = ("global-asp", "asp-source", "pb-source", "global-pb", "guidelines-process", "sbc-source")
ATTESTED_UNTIL = "2018-11-28"
SITES = {"sbc": "https://www.storybookscanada.ca", "sv": "https://berattelser.se"}


def git(repo, *args):
    return subprocess.run(["git", "-C", str(SRC / "git" / repo), "-c", "core.quotepath=off", *args],
                          capture_output=True, check=True).stdout


def require_repo(repo):
    if not (SRC / "git" / repo / ".git").exists():
        sys.exit(f"open_catalog_fetch: {repo} is not in {SRC / 'git'}; it must be supplied, this script does not clone")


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
    host = polite_fetch.Fetcher()
    for n, (lang, num) in enumerate(jobs):
        host.get(f"{base}/stories/{lang}/{num}/", site_path(site, lang, num))
        if n % 100 == 0:
            st.log(site, n, len(jobs))


def sw_key(lang, num):
    return SRC / "storyweaver" / f"{lang}-{num}"


def sw_match(data, title):
    return [b for b in data if b["title"].strip().casefold() == title.strip().casefold()]


def fetch_storyweaver():
    host = polite_fetch.Fetcher()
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
    host = polite_fetch.Fetcher()
    host.get(st.ASB + "/", st.CACHE / "asb_home.html")
    host.get(st.ASB + "/booklistjs.php", st.CACHE / "booklist.js")
    books = [r for r in st.parse_asb_catalog() if r["language"] in st.ASB_LANGS and r["approved"] == "1"]
    for n, r in enumerate(books):
        host.get(f"{st.ASB}/newviewer/index.php?id={int(r['id'])}", st.CACHE / "asb" / f"{int(r['id'])}.html")
        if n % 100 == 0:
            st.log("asb", n, len(books))


def fetch_originals():
    host = polite_fetch.Fetcher()
    ids = set()
    for p in sorted((SRC / "site").glob("*/*/*.html")):
        ids.update(re.findall(r"africanstorybook\.org/reader\.php\?id=(\d+)", p.read_text(encoding="utf-8", errors="ignore")))
    for n in sorted(ids, key=int):
        host.get(f"{st.ASB}/newviewer/index.php?id={n}", SRC / "open-stories/asb" / f"{n}.html")
    st.log("originals", len(ids))


def fetch_evidence():
    raw, pages = polite_fetch.Fetcher(), polite_fetch.Fetcher()
    for repo in ("gsn-audio", "gsn-imagebank"):
        raw.get(f"https://raw.githubusercontent.com/global-asp/{repo}/master/README.md", SRC / "evidence" / f"{repo}.md")
    for page in ("faq", "source"):
        pages.get(f"{SITES['sbc']}/about/{page}/", SRC / "evidence" / f"storybookscanada-{page}.html")


def run_until_stopped(job):
    try:
        job()
        return True
    except polite_fetch.HostStopped as e:
        st.log("stopped", e)
        return False


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.parse_args(argv)
    for repo in REPOS:
        require_repo(repo)
    core = sorted({(l, n) for l, n, _ in story_files("sbc-source", "HEAD")})
    sv = sorted({("sv", n) for l, n, _ in story_files("global-asp", "HEAD") if l == "sv"})
    jobs = [(fetch_site, "sbc", SITES["sbc"], core), (fetch_site, "sv", SITES["sv"], sv),
            (fetch_storyweaver,), (fetch_asb,)]
    with ThreadPoolExecutor(len(jobs)) as ex:
        finished = [run_until_stopped(f.result) for f in [ex.submit(*j) for j in jobs]]
    finished += [run_until_stopped(fetch_originals), run_until_stopped(fetch_evidence)]
    sys.exit(0 if all(finished) else 1)


if __name__ == "__main__":
    main()
