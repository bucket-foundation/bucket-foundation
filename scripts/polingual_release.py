#!/usr/bin/env python3
import argparse
import hashlib
import json
import os
import re
import stat
import subprocess
import sys
import time
from pathlib import Path
from urllib.parse import urlsplit

CLI_VERSION = "50.26.1"
PROJECT = "polingual"
DEPLOYMENT_ID = re.compile(r"^dpl_[A-Za-z0-9]+$")
DEPLOYMENT_HOST = re.compile(r"^polingual-[a-z0-9-]+\.vercel\.app$")
MAX_PAGES = 200
NO_PROMOTION = "No deployment promotion in progress"
KEY_HEADER = "x-vercel-protection-bypass"
KEY_VALUE = re.compile(rb"[A-Za-z0-9]{32}\n?")
KEY_PATH = Path(".config/bucket/polingual-deploy-check-key")
CURL_ENV_DROP = {"sslkeylogfile", "curl_home", "curl_ca_bundle", "ssl_cert_file", "ssl_cert_dir", "http_proxy", "https_proxy", "all_proxy"}
VIDEO_IDS = ("-TcPOLkccaI", "D1kHs14kcw4", "GVwdwoC5Lvk")
OLD_BASES = ("de.e629bd0b92cd.json", "en.7c1b1e9995cf.json", "es.32b6f1d49094.json", "fr.87921aeb706c.json",
             "it.eef23380c0ae.json", "ja.85391d7a3d4b.json", "pt.94af632f546f.json")


class Stop(Exception):
    pass


def require(ok, message):
    if not ok:
        raise Stop(message)


class CheckKey:
    __slots__ = ("_value", "_host")

    def __init__(self, value):
        self._value, self._host = value, None

    def __repr__(self):
        return "<check key>"

    def allow(self, name):
        require(DEPLOYMENT_HOST.fullmatch(name), "the check key needs a polingual deployment host")
        self._host = name

    def header(self, url):
        parts = urlsplit(url)
        require(self._host and parts.scheme == "https" and parts.netloc == self._host, "the check key may only go to the new deployment over https")
        return f"{KEY_HEADER}: {self._value}\n".encode()

    def hide(self, text):
        return text.replace(self._value, "[check key]")


def key_path():
    return Path(os.environ.get("POLINGUAL_DEPLOY_KEY_FILE") or Path.home() / KEY_PATH)


def read_key(path, checkout):
    path = Path(os.path.abspath(path))
    real = path.parent.resolve() / path.name
    inside = checkout.resolve() in real.parents or any((p / ".git").exists() for p in real.parents)
    require(not inside, "the check key file must be outside every repo")
    try:
        fd = os.open(real, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK | os.O_CLOEXEC)
    except OSError:
        raise Stop("the check key file is missing, unreadable or a symlink") from None
    try:
        info = os.fstat(fd)
        require(stat.S_ISREG(info.st_mode), "the check key file is not a regular file")
        require(info.st_uid == os.geteuid(), "the check key file belongs to another user")
        require(info.st_nlink == 1, "the check key file has another hard link")
        require(real.parent.stat().st_mode & 0o022 == 0, "the check key folder lets group or others write to it")
        require(info.st_mode & 0o077 == 0, "the check key file allows group or other access; run chmod 600 on it")
        value = os.read(fd, 64)
    finally:
        os.close(fd)
    require(KEY_VALUE.fullmatch(value), "the check key must be 32 letters and digits")
    return CheckKey(value.decode("ascii").strip())


def run(args, timeout=1800, **options):
    try:
        return subprocess.run(args, capture_output=True, timeout=timeout, **{"text": True, **options})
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
            require(isinstance(row, dict) and DEPLOYMENT_ID.fullmatch(str(row.get("id"))), "deployment list has a row with no id")
            out[row["id"]] = row
        cursor = page["next"]
        if cursor is None:
            return out
        require(type(cursor) is int and cursor not in seen, "deployment list paging did not advance")
        seen.add(cursor)
    raise Stop("deployment list is too long to check")


def live_id(site):
    found = vercel_json("inspect", host(site), timeout=120).get("id")
    require(DEPLOYMENT_ID.fullmatch(str(found)), f"cannot tell which deployment {host(site)} uses")
    return found


def identify(created, before, started):
    new, name = created.get("id"), host(created.get("url"))
    require(DEPLOYMENT_ID.fullmatch(str(new)), "deploy output has no deployment id")
    require(DEPLOYMENT_HOST.fullmatch(name), "deploy output has no polingual deployment URL")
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


def fetch(url, key=None):
    args = ["curl", "-q", "-sS", "--proto", "=https", "--max-redirs", "0", "--max-time", "30", "-o", "-", "-w", "%{stderr}%{http_code}"]
    sent, env = b"", None
    if key is not None:
        sent = key.header(url)
        args += ["--noproxy", "*", "-H", "@-"]
        env = {k: v for k, v in os.environ.items() if k.lower() not in CURL_ENV_DROP}
    done = run([*args, url], 60, text=False, input=sent, env=env)
    code = done.stderr.decode("ascii", "replace").strip()
    require(done.returncode == 0 and re.fullmatch(r"[0-9]{3}", code), f"{url} did not load")
    return code, done.stdout


def fetch_ok(url, key=None):
    code, body = fetch(url, key)
    require(code not in ("301", "302", "303", "307", "308", "401", "403"),
            f"{url} returned {code}; deployment protection or a redirect blocks this check, and it was not bypassed")
    require(code == "200", f"{url} returned {code}")
    return body


def check_site(origin, public_input, attempt, key=None):
    manifest = (public_input / "manifest.json").read_bytes()
    for suffix in ("", f"?deploy={attempt}"):
        require(fetch_ok(f"{origin}/input/manifest.json{suffix}", key) == manifest, f"{origin} manifest{suffix} does not match this build")
    names = [e["file"] for e in json.loads(manifest)["langs"].values()]
    require(len(set(names)) == len(names) == 29, "manifest does not name 29 bases")
    for name in names:
        body = fetch_ok(f"{origin}/input/{name}", key)
        require(hashlib.sha256(body).hexdigest()[:12] == name.split(".")[-2], f"{origin}/input/{name} does not match its hash")
    gone = [f"input/{n}" for n in OLD_BASES]
    for v in VIDEO_IDS:
        gone += [f"videos/{v}.json", f"videos/{v}.jpg", f"play/video/{v}"]
    for path in gone:
        code, _ = fetch(f"{origin}/{path}", key)
        require(code == "404", f"{origin}/{path} returned {code}, not 404")
    page = fetch_ok(f"{origin}/play", key).decode("utf-8", "replace")
    title = re.search(r"<title>([^<]*)", page)
    require(title and "Polingual" in title.group(1), f"{origin}/play has the wrong title")


class Attempt:
    def __init__(self, state, commit):
        self.state, self.id = state, f"{int(time.time())}-{os.getpid()}"
        self.data = {"id": self.id, "commit": commit, "deployment": "", "url": "", "domain_before": "", "allowed": "", "reason": "", "next": ""}
        self.hide = str

    def record(self, reason, **data):
        self.data.update(data, reason=reason)
        self.state.mkdir(parents=True, exist_ok=True)
        tmp = self.state / "failed-attempt.tmp"
        with open(tmp, "w") as f:
            f.write("".join(f"{k}={self.hide(' '.join(str(v).split()))}\n" for k, v in self.data.items()))
            f.flush()
            os.fsync(f.fileno())
        tmp.replace(self.state / "failed-attempt")

    def succeed(self):
        tmp = self.state / "last.tmp"
        tmp.write_text(f"{int(time.time())}\n")
        tmp.replace(self.state / "last")
        (self.state / "failed-attempt").unlink()


def check_ack(state, ack, site):
    path = state / "failed-attempt"
    if not path.is_file():
        require(not ack, "there is no failed attempt to acknowledge")
        return
    saved = dict(line.split("=", 1) for line in path.read_text().splitlines() if "=" in line)
    require(ack and saved.get("id") == ack, "--ack-failed does not match the failed attempt")
    allowed = saved.get("allowed", "").split()
    require(allowed and all(DEPLOYMENT_ID.fullmatch(i) for i in allowed), "the failed attempt does not say which deployment may be live")
    done = run(["vercel", "promote", "status", PROJECT, "--timeout", "30s"], 60)
    lines = [line.strip().removeprefix("> ") for line in (done.stdout + done.stderr).splitlines()]
    require(done.returncode == 0 and NO_PROMOTION in lines, "cannot confirm that no promotion is pending or recent; wait 3 minutes and check again")
    live = live_id(site)
    require(live in allowed, f"{host(site)} uses {live}, but the failed attempt allows only {' or '.join(allowed)}")


def promote(new, site, attempt, tries, wait):
    attempt.record("promotion started and did not finish", allowed=f"{attempt.data['domain_before']} {new}",
                   next=f"The promotion outcome is uncertain and {host(site)} may still move. Before --ack-failed, run vercel inspect {host(site)} "
                        f"and vercel promote status {PROJECT}. Confirm which deployment is live and that no promotion is pending. The script checks both again")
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
    key = read_key(key_path(), a.input.parents[2])
    attempt.hide = key.hide
    check_ack(a.state, a.ack, a.site)
    before = list_deployments()
    domain = live_id(a.site)
    require(domain in before, "the live deployment is not in this project's list")
    started = int(time.time() * 1000)
    attempt.record("upload started and did not finish", domain_before=domain, allowed=domain)
    created = vercel_json("deploy", "--prebuilt", "--prod", "--skip-domain", "--archive=tgz")
    attempt.record("uploaded, not identified", deployment=created.get("id", ""), url=created.get("url", ""))
    new, name = identify(created, before, started)
    require(live_id(a.site) == domain, "the domain moved before promotion")
    attempt.record("uploaded, not verified")
    key.allow(name)
    check_site(f"https://{name}", a.input, attempt.id, key)
    require(live_id(a.site) == domain, "the domain moved before promotion")
    promote(new, a.site, attempt, a.tries, a.wait)
    attempt.record("promoted, live checks not finished", allowed=new, next="")
    check_site(a.site, a.input, attempt.id)
    require(live_id(a.site) == new, "the domain moved after promotion")
    attempt.succeed()
    print(f"polingual-deploy: {new} is live at {a.site} and every check passed")


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--input", type=Path, required=True)
    ap.add_argument("--preflight", action="store_true")
    ap.add_argument("--state", type=Path)
    ap.add_argument("--site")
    ap.add_argument("--commit")
    ap.add_argument("--ack", default="")
    ap.add_argument("--tries", type=int, default=12)
    ap.add_argument("--wait", type=float, default=10)
    a = ap.parse_args(argv)
    a.input = a.input.resolve()
    if not (a.state and a.site):
        ap.error("--state and --site are required")
    if a.preflight:
        try:
            read_key(key_path(), a.input.parents[2])
            check_cli()
            check_ack(a.state, a.ack, a.site)
        except Exception as e:
            print(f"polingual-deploy: {e if isinstance(e, Stop) else type(e).__name__}. Nothing was built or uploaded", file=sys.stderr)
            return 1
        return 0
    if not a.commit:
        ap.error("--commit is required")
    attempt = Attempt(a.state, a.commit)
    try:
        release(a, attempt)
    except Exception as e:
        reason = attempt.hide(str(e) if isinstance(e, Stop) else f"unexpected {type(e).__name__}: {e}")
        if attempt.data["reason"]:
            attempt.record(reason)
            reason += f". Deployment: {attempt.data['deployment'] or 'unknown'}. {attempt.data['next'] or 'Inspect it'}, then pass --ack-failed {attempt.id}"
        print(f"polingual-deploy: {reason}. Nothing was rolled back. Never restore an earlier deployment", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
