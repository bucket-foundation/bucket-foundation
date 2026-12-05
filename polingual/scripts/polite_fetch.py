import email.utils
import fcntl
import hashlib
import http.client
import json
import math
import os
import re
import time
import urllib.error
import urllib.parse
import urllib.request
from contextlib import contextmanager
from datetime import datetime, timezone
from pathlib import Path

STATE = Path(os.environ.get("POLINGUAL_FETCH_STATE", Path.home() / ".cache/polingual-fetch-state"))
UA = "open-content-audit/1"
PRODUCT = "open-content-audit"
AGENT_PREFIXES = ("claude", "anthropic")
BLOCKED_HOSTS = ("librivox.org", "wikimedia.org", "wiktionary.org", "polingual.com", "bucket.foundation")
BLOCKED_WORD = "librivox"
DELAY = 1.0
DAY = 86400.0
SHORTEST = 3600.0
LONGEST = 3650 * DAY
TRIES = 3
HOPS = 5
MAX_ROBOTS = 500_000
MAX_BODY = 20_000_000
REFUSED = frozenset({401, 403, 429, 451, 503})
REDIRECTS = frozenset({301, 302, 303, 307, 308})
GONE = frozenset({404, 410})
UNRESERVED = frozenset(b"ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789-._~")


RUN_STOPPED = {}


class HostStopped(RuntimeError):
    pass


class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *args, **kwargs):
        return None


OPENER = urllib.request.build_opener(NoRedirect)


def transport(url):
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    try:
        with OPENER.open(req, timeout=60) as r:
            return r.status, dict(r.headers), r.read(MAX_BODY + 1)
    except urllib.error.HTTPError as e:
        with e:
            return e.code, dict(e.headers or {}), b""


def retry_after(headers, now):
    value = next((v for k, v in headers.items() if k.lower() == "retry-after"), "").strip()
    if re.fullmatch(r"[0-9]+", value):
        return now + min(float(value[:12]) if len(value) <= 12 else LONGEST, LONGEST)
    try:
        when = email.utils.parsedate_to_datetime(value)
        if when.tzinfo is None:
            when = when.replace(tzinfo=timezone.utc)
        return min(when.timestamp(), now + LONGEST)
    except (TypeError, ValueError, OverflowError, IndexError):
        return now + DAY


def normal(path):
    out = []
    for part in re.findall(rb"%[0-9A-Fa-f]{2}|.", path.encode("utf-8"), re.S):
        byte = int(part[1:], 16) if len(part) == 3 else part[0]
        if len(part) == 3 and byte not in UNRESERVED:
            out.append(f"%{byte:02X}")
        elif byte < 0x21 or byte > 0x7E:
            out.append(f"%{byte:02X}")
        else:
            out.append(chr(byte))
    return "".join(out)


class Rules:
    def __init__(self, text):
        self.groups, self.delays = {}, {}
        agents, in_rules = [], False
        for raw in text.splitlines():
            line = raw.split("#", 1)[0].strip()
            if not line:
                continue
            key, sep, value = line.partition(":")
            key, value = key.strip().lower(), value.strip()
            if not sep or not re.fullmatch(r"[a-z][a-z0-9 _-]*", key):
                raise ValueError("not a robots.txt line")
            if key == "user-agent":
                if not value:
                    raise ValueError("empty user-agent")
                agents = [] if in_rules else agents
                in_rules = False
                agents.append(value.lower().split("/")[0].strip())
                self.groups.setdefault(agents[-1], [])
            elif key in ("allow", "disallow", "crawl-delay"):
                if not agents:
                    raise ValueError("rule before user-agent")
                in_rules = True
                self.add(agents, key, value)

    def add(self, agents, key, value):
        if key == "crawl-delay":
            delay = float(value)
            if not math.isfinite(delay) or delay < 0:
                raise ValueError("bad crawl-delay")
            for a in agents:
                self.delays[a] = max(delay, self.delays.get(a, 0))
        elif value:
            if value[0] not in "/*":
                raise ValueError("bad rule path")
            for a in agents:
                self.groups[a].append((key == "allow", re.sub(r"\*+", "*", normal(value))))

    def names(self):
        named = [a for a in self.groups if a == PRODUCT or a.startswith(AGENT_PREFIXES)]
        return named + (["*"] if "*" in self.groups and PRODUCT not in named else [])

    def delay(self):
        return max([DELAY, *(self.delays.get(a, 0) for a in self.names())])

    def allowed(self, target):
        return all(self.group_allows(a, normal(target)) for a in self.names())

    def group_allows(self, agent, target):
        best = (-1, True)
        for allow, rule in self.groups[agent]:
            end = rule.endswith("$")
            body = rule[:-1] if end else rule
            pattern = ".*".join(re.escape(p) for p in body.split("*")) + (r"\Z" if end else "")
            if re.match(pattern, target, re.S):
                best = max(best, (len(rule), allow))
        return best[1]


def split(url):
    try:
        parts = urllib.parse.urlsplit(url)
        port = parts.port
    except ValueError as e:
        raise HostStopped("refused a malformed address") from e
    host = (parts.hostname or "").rstrip(".").lower()
    if parts.scheme != "https" or not re.fullmatch(r"[a-z0-9.-]+", host) or parts.username or port not in (None, 443):
        raise HostStopped(f"refused address {url[:120]}")
    if BLOCKED_WORD in urllib.parse.unquote(url).lower() or any(host == b or host.endswith("." + b) for b in BLOCKED_HOSTS):
        raise HostStopped(f"{host} is blocked")
    path = parts.path or "/"
    if any(p in (".", "..") for p in urllib.parse.unquote(path).replace("\\", "/").split("/")):
        raise HostStopped(f"refused path on {host}")
    target = normal(path + ("?" + parts.query if parts.query else ""))
    return host, target


class Fetcher:
    def __init__(self, state=None, send=transport, sleep=time.sleep, clock=time.time, stopped=None):
        self.state, self.send, self.sleep, self.clock = Path(state or STATE), send, sleep, clock
        self.stopped, self.rules = RUN_STOPPED if stopped is None else stopped, {}

    @contextmanager
    def locked(self, host):
        self.state.mkdir(parents=True, exist_ok=True)
        with open(self.state / f"{host}.lock", "a") as lock:
            fcntl.flock(lock, fcntl.LOCK_EX)
            yield

    def load(self, host):
        path = self.state / f"{host}.json"
        if not path.exists():
            return {"last": 0.0, "until": 0.0, "reason": ""}
        try:
            data = json.loads(path.read_text(encoding="utf-8"))
            last, until = float(data["last"]), float(data["until"])
            if not (math.isfinite(last) and math.isfinite(until)):
                raise ValueError("not a time")
            return {"last": last, "until": until, "reason": str(data["reason"])}
        except (OSError, ValueError, KeyError, TypeError) as e:
            self.stopped[host] = "saved state is unreadable"
            raise HostStopped(f"{host}: saved state is unreadable") from e

    def save(self, host, data):
        path = self.state / f"{host}.json"
        part = path.with_suffix(".part")
        with open(part, "w", encoding="utf-8") as f:
            json.dump(data, f)
            f.flush()
            os.fsync(f.fileno())
        part.replace(path)

    def stop(self, host, reason, until=None):
        self.stopped[host] = reason
        data = self.load_for_stop(host)
        data.update(until=max(data["until"], self.clock() + DAY if until is None else until), reason=reason)
        self.save(host, data)
        raise HostStopped(f"{host}: {reason}")

    def load_for_stop(self, host):
        path = self.state / f"{host}.json"
        return self.load(host) if path.exists() else {"last": self.clock(), "until": 0.0, "reason": ""}

    def check(self, host):
        if host in self.stopped:
            raise HostStopped(f"{host}: {self.stopped[host]}")
        data = self.load(host)
        if self.clock() < data["until"]:
            self.stopped[host] = data["reason"]
            raise HostStopped(f"{host}: {data['reason']}")
        return data

    def once(self, host, url, delay):
        data = self.check(host)
        wait = data["last"] + delay - self.clock()
        if wait > 0:
            self.sleep(min(wait, delay))
        data["last"] = self.clock()
        self.save(host, data)
        try:
            status, headers, body = self.send(url)
        except (OSError, http.client.HTTPException):
            status, headers, body = 0, {}, b""
        if status in REFUSED:
            now = self.clock()
            until = retry_after(headers, now)
            self.stop(host, f"answered {status}", max(until, now + SHORTEST) if status == 429 else max(until, now + DAY))
        data["last"] = self.clock()
        self.save(host, data)
        return status, headers, body

    def attempt(self, host, url, delay):
        for _ in range(TRIES):
            status, headers, body = self.once(host, url, delay)
            if 0 < status < 500:
                return status, headers, body
        self.stop(host, "kept failing")

    def robots(self, host):
        if host in self.rules:
            return self.rules[host]
        status, _, body = self.attempt(host, f"https://{host}/robots.txt", DELAY)
        if status in GONE:
            body = b""
        elif status != 200 or len(body) > MAX_ROBOTS:
            self.stop(host, f"robots.txt could not be read ({status})")
        try:
            rules = Rules(body.decode("utf-8-sig"))
        except ValueError:
            self.stop(host, "robots.txt could not be parsed")
        self.rules[host] = rules
        return rules

    def hop(self, url):
        host, target = split(url)
        safe = f"https://{host}{target}"
        with self.locked(host):
            self.check(host)
            rules = self.robots(host)
            if not rules.allowed(target):
                self.stop(host, "robots.txt disallows a requested path")
            status, headers, body = self.attempt(host, safe, rules.delay())
            if status not in REDIRECTS and status not in GONE and status != 200:
                self.stop(host, f"answered {status}")
            if len(body) > MAX_BODY:
                self.stop(host, "sent an oversized response")
        return safe, status, headers, body

    def read(self, url):
        _, status, body = self.follow(url)
        return status, body

    def follow(self, url):
        for _ in range(HOPS + 1):
            safe, status, headers, body = self.hop(url)
            if status not in REDIRECTS:
                return safe, status, body
            where = next((v for k, v in headers.items() if k.lower() == "location"), "")
            if not where:
                raise HostStopped(f"redirect without an address from {safe}")
            url = urllib.parse.urljoin(safe, where)
        raise HostStopped("too many redirects")

    def get(self, url, dest):
        if dest.exists() and dest.stat().st_size > 0:
            return dest
        final, status, body = self.follow(url)
        if status != 200:
            return None
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.with_name(f"{dest.name}.receipt.json").write_text(json.dumps({
            "url": url, "finalUrl": final, "status": status, "sha256": hashlib.sha256(body).hexdigest(),
            "fetchedAt": datetime.fromtimestamp(self.clock(), timezone.utc).isoformat()}) + "\n", encoding="utf-8")
        part = dest.with_suffix(f"{dest.suffix}.{os.getpid()}.part")
        part.write_bytes(body)
        part.replace(dest)
        return dest
