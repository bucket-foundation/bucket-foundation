#!/usr/bin/env python3
import argparse
import hashlib
import json
import os
import re
import subprocess
import sys
import tempfile
import time
from pathlib import Path

CLI_VERSION = "50.26.1"
PROJECT = "polingual"
DEPLOYMENT_ID = re.compile(r"^dpl_[A-Za-z0-9]+$")
DEPLOYMENT_HOST = re.compile(r"^polingual-[a-z0-9-]+\.vercel\.app$")
MAX_PAGES = 200
VIDEO_IDS = ("-TcPOLkccaI", "D1kHs14kcw4", "GVwdwoC5Lvk")
OLD_BASES = ("de.e629bd0b92cd.json", "en.7c1b1e9995cf.json", "es.32b6f1d49094.json", "fr.87921aeb706c.json",
             "it.eef23380c0ae.json", "ja.85391d7a3d4b.json", "pt.94af632f546f.json")


class Stop(Exception):
    pass


def require(ok, message):
    if not ok:
        raise Stop(message)


def run(args, timeout=1800):
    try:
        return subprocess.run(args, capture_output=True, text=True, timeout=timeout)
    except subprocess.TimeoutExpired:
        raise Stop(f"{' '.join(args[:2])} timed out")


def vercel_json(*args, timeout=1800):
    done = run(["vercel", *args, "--format=json"], timeout)
    require(done.returncode == 0, f"vercel {args[0]} failed: {done.stderr.strip()[-300:]}")
    try:
        data = json.loads(done.stdout)
    except ValueError:
        raise Stop(f"vercel {args[0]} did not print one JSON object")
    require(isinstance(data, dict), f"vercel {args[0]} did not print one JSON object")
    return data


def check_cli():
    done = run(["vercel", "--version"], 60)
    require(done.returncode == 0 and done.stdout.strip().splitlines()[-1:] == [CLI_VERSION],
            f"Vercel CLI must be {CLI_VERSION}, the version whose deploy and promote behavior was checked")
    done = run(["vercel", "deploy", "--help"], 60)
    require("--skip-domain" in done.stdout + done.stderr, "this Vercel CLI has no --skip-domain")


def host(url):
    return str(url or "").removeprefix("https://")


def list_deployments():
    out, cursor, seen = {}, None, set()
    for _ in range(MAX_PAGES):
        data = vercel_json("list", *(["--next", str(cursor)] if cursor else []))
        rows, page = data.get("deployments"), data.get("pagination")
        require(isinstance(rows, list) and isinstance(page, dict) and "next" in page, "deployment list is incomplete")
        for row in rows:
            require(isinstance(row, dict) and DEPLOYMENT_ID.match(str(row.get("id"))), "deployment list has a row with no id")
            out[row["id"]] = row
        cursor = page["next"]
        if cursor is None:
            return out
        require(type(cursor) is int and cursor not in seen, "deployment list paging did not advance")
        seen.add(cursor)
    raise Stop("deployment list is too long to check")


def live_id(site):
    found = vercel_json("inspect", host(site), timeout=120).get("id")
    require(DEPLOYMENT_ID.match(str(found)), f"cannot tell which deployment {host(site)} uses")
    return found


def identify(created, before, started):
    new, name = created.get("id"), host(created.get("url"))
    require(DEPLOYMENT_ID.match(str(new)), "deploy output has no deployment id")
    require(DEPLOYMENT_HOST.match(name), "deploy output has no polingual deployment URL")
    require(new not in before, f"{new} existed before this run")
    require(created.get("target") == "production", f"{new} is not a production deployment")
    info = vercel_json("inspect", new, timeout=300)
    require(info.get("id") == new and host(info.get("url")) == name, "inspect and deploy disagree about the new deployment")
    require(info.get("name") == PROJECT, f"{new} belongs to project {info.get('name')!r}")
    require(info.get("target") == "production" and info.get("readyState") == "READY", f"{new} is not a ready production deployment")
    at = info.get("createdAt")
    require(type(at) is int and started < at <= int(time.time() * 1000) + 300_000, f"{new} was not created during this run")
    after = list_deployments()
    added = set(after) - set(before)
    require(added == {new}, f"expected only {new} to be new, found {sorted(added)}")
    row = after[new]
    require((row.get("name"), host(row.get("url")), row.get("createdAt")) == (PROJECT, name, at), "list and inspect disagree about the new deployment")
    return new, name


def fetch(url):
    with tempfile.TemporaryDirectory() as d:
        body = Path(d) / "body"
        done = run(["curl", "-sS", "--max-time", "30", "-o", str(body), "-w", "%{http_code}", url], 60)
        require(done.returncode == 0, f"{url} did not load")
        return done.stdout.strip(), body.read_bytes() if body.is_file() else b""


def fetch_ok(url):
    code, body = fetch(url)
    require(code not in ("301", "302", "303", "307", "308", "401", "403"),
            f"{url} returned {code}; deployment protection or a redirect blocks this check, and it was not bypassed")
    require(code == "200", f"{url} returned {code}")
    return body


def check_site(origin, public_input, attempt):
    manifest = (public_input / "manifest.json").read_bytes()
    for suffix in ("", f"?deploy={attempt}"):
        require(fetch_ok(f"{origin}/input/manifest.json{suffix}") == manifest, f"{origin} manifest{suffix} does not match this build")
    names = [e["file"] for e in json.loads(manifest)["langs"].values()]
    require(len(set(names)) == len(names) == 29, "manifest does not name 29 bases")
    for name in names:
        body = fetch_ok(f"{origin}/input/{name}")
        require(hashlib.sha256(body).hexdigest()[:12] == name.split(".")[-2], f"{origin}/input/{name} does not match its hash")
    gone = [f"input/{n}" for n in OLD_BASES]
    for v in VIDEO_IDS:
        gone += [f"videos/{v}.json", f"videos/{v}.jpg", f"play/video/{v}"]
    for path in gone:
        code, _ = fetch(f"{origin}/{path}")
        require(code == "404", f"{origin}/{path} returned {code}, not 404")
    page = fetch_ok(f"{origin}/play").decode("utf-8", "replace")
    title = re.search(r"<title>([^<]*)", page)
    require(title and "Polingual" in title.group(1), f"{origin}/play has the wrong title")


class Attempt:
    def __init__(self, state, commit):
        self.state, self.id = state, f"{int(time.time())}-{os.getpid()}"
        self.data = {"id": self.id, "commit": commit, "deployment": "", "url": "", "domain_before": "", "reason": ""}

    def record(self, reason, **data):
        self.data.update(data, reason=reason)
        self.state.mkdir(parents=True, exist_ok=True)
        tmp = self.state / "failed-attempt.tmp"
        with open(tmp, "w") as f:
            f.write("".join(f"{k}={' '.join(str(v).split())}\n" for k, v in self.data.items()))
            f.flush()
            os.fsync(f.fileno())
        tmp.replace(self.state / "failed-attempt")

    def succeed(self):
        tmp = self.state / "last.tmp"
        tmp.write_text(f"{int(time.time())}\n")
        tmp.replace(self.state / "last")
        (self.state / "failed-attempt").unlink()


def promote(new, site, attempt, tries, wait):
    attempt.record("promotion started and did not finish")
    problem = ""
    try:
        done = run(["vercel", "promote", new, "--timeout", "3m"], 240)
        if done.returncode != 0:
            problem = f"vercel promote exited {done.returncode}"
    except Stop as e:
        problem = str(e)
    now = "unknown"
    for n in range(1 if problem else tries):
        if n:
            time.sleep(wait)
        try:
            now = live_id(site)
        except Stop:
            now = "unknown"
        if now == new:
            break
    require(not problem, f"{problem}; the domain uses {now}")
    require(now == new, f"promote exited 0 but the domain uses {now}, not {new}")


def release(a, attempt):
    check_cli()
    before = list_deployments()
    domain = live_id(a.site)
    require(domain in before, "the live deployment is not in this project's list")
    started = int(time.time() * 1000)
    attempt.record("upload started and did not finish", domain_before=domain)
    created = vercel_json("deploy", "--prebuilt", "--prod", "--skip-domain", "--archive=tgz")
    attempt.record("uploaded, not identified", deployment=created.get("id", ""), url=created.get("url", ""))
    new, name = identify(created, before, started)
    require(live_id(a.site) == domain, "the domain moved before promotion")
    attempt.record("uploaded, not verified")
    check_site(f"https://{name}", a.input, attempt.id)
    require(live_id(a.site) == domain, "the domain moved before promotion")
    promote(new, a.site, attempt, a.tries, a.wait)
    attempt.record("promoted, live checks not finished")
    check_site(a.site, a.input, attempt.id)
    require(live_id(a.site) == new, "the domain moved after promotion")
    attempt.succeed()
    print(f"polingual-deploy: {new} is live at {a.site} and every check passed")


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--input", type=Path, required=True)
    ap.add_argument("--state", type=Path, required=True)
    ap.add_argument("--site", required=True)
    ap.add_argument("--commit", required=True)
    ap.add_argument("--tries", type=int, default=12)
    ap.add_argument("--wait", type=float, default=10)
    a = ap.parse_args(argv)
    attempt = Attempt(a.state, a.commit)
    try:
        release(a, attempt)
    except Exception as e:
        reason = str(e) if isinstance(e, Stop) else f"unexpected {type(e).__name__}: {e}"
        if attempt.data["reason"]:
            attempt.record(reason)
            reason += f". Deployment: {attempt.data['deployment'] or 'unknown'}. Inspect it, then pass --ack-failed {attempt.id}"
        print(f"polingual-deploy: {reason}. Nothing was rolled back. Never restore an earlier deployment", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
