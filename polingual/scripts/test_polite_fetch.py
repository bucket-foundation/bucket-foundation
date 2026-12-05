import ast
import hashlib
import http.client
import json
import multiprocessing
import sys
import tempfile
import time
import unittest
from email.utils import formatdate
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent))

import open_news
import open_stories
import polite_fetch as pf

HERE = Path(__file__).resolve().parent
OPEN = b"User-agent: *\nDisallow:\n"


class Web:
    def __init__(self, pages=None):
        self.pages, self.calls, self.times, self.now, self.slept = dict(pages or {}), [], [], 1_000_000.0, []

    def clock(self):
        return self.now

    def sleep(self, seconds):
        self.slept.append(seconds)
        self.now += seconds

    def send(self, url):
        self.calls.append(url)
        self.times.append(self.now)
        answer = self.pages.get(url, (200, {}, OPEN if url.endswith("/robots.txt") else b"ok"))
        answer = answer.pop(0) if isinstance(answer, list) else answer
        if isinstance(answer, Exception):
            raise answer
        return answer


class Case(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.dir = Path(tmp.name)

    def run_with(self, web):
        return pf.Fetcher(self.dir, web.send, web.sleep, web.clock, stopped={})

    def refused(self, fetcher, url):
        with self.assertRaises(pf.HostStopped):
            fetcher.read(url)


class TooManyRequests(Case):
    def test_first_429_ends_the_host_with_no_retry_or_sleep(self):
        web = Web({"https://a.org/1": (429, {"Retry-After": "0"}, b"")})
        f = self.run_with(web)
        self.refused(f, "https://a.org/1")
        slept = list(web.slept)
        web.now += 10 * pf.DAY
        self.refused(f, "https://a.org/2")
        self.assertEqual(web.calls, ["https://a.org/robots.txt", "https://a.org/1"])
        self.assertEqual(web.slept, slept)

    def test_stop_covers_every_fetcher_in_the_run(self):
        with mock.patch.dict(pf.RUN_STOPPED, clear=True):
            web = Web({"https://a.org/1": (429, {"Retry-After": "0"}, b"")})
            first, second = (pf.Fetcher(self.dir, web.send, web.sleep, web.clock) for _ in range(2))
            self.refused(first, "https://a.org/1")
            self.refused(second, "https://a.org/2")
            self.assertEqual(len(web.calls), 2)

    def test_429_on_robots_stops_the_host(self):
        web = Web({"https://a.org/robots.txt": (429, {}, b"")})
        f = self.run_with(web)
        self.refused(f, "https://a.org/1")
        self.refused(f, "https://a.org/1")
        self.assertEqual(len(web.calls), 1)

    def restart(self, headers, before, after):
        web = Web({"https://a.org/1": (429, headers, b"")})
        self.refused(self.run_with(web), "https://a.org/1")
        start = web.now
        web.now = start + before
        self.refused(self.run_with(web), "https://a.org/2")
        self.assertEqual(len(web.calls), 2)
        web.now = start + after
        self.assertEqual(self.run_with(web).read("https://a.org/2"), (200, b"ok"))

    def test_restart_honors_seconds(self):
        self.restart({"retry-after": "7200"}, 7199, 7201)

    def test_restart_honors_longer_than_a_day(self):
        self.restart({"Retry-After": str(int(3 * pf.DAY))}, 3 * pf.DAY - 1, 3 * pf.DAY + 1)

    def test_restart_honors_http_date(self):
        self.restart({"Retry-After": formatdate(1_000_000 + 7200, usegmt=True)}, 7190, 7210)

    def test_restart_waits_a_day_without_a_usable_header(self):
        for n, headers in enumerate(({}, {"Retry-After": "soon"}, {"Retry-After": "-5"}, {"Retry-After": ""})):
            with self.subTest(headers=headers), tempfile.TemporaryDirectory() as d:
                self.dir = Path(d)
                self.restart(headers, pf.DAY - 1, pf.DAY + 1)

    def test_short_or_past_retry_after_waits_for_the_floor(self):
        for value in ("0", "1", formatdate(1, usegmt=True)):
            with self.subTest(value=value), tempfile.TemporaryDirectory() as d:
                self.dir = Path(d)
                self.restart({"Retry-After": value}, 3599, 3601)

    def test_download_receipt_names_the_exact_source(self):
        web = Web({"https://a.org/1": (302, {"Location": "/2"}, b"")})
        path = self.run_with(web).get("https://a.org/1", self.dir / "out/x.jpg")
        receipt = json.loads(path.with_name("x.jpg.receipt.json").read_text())
        self.assertEqual({k: receipt[k] for k in ("url", "finalUrl", "status", "sha256")},
                         {"url": "https://a.org/1", "finalUrl": "https://a.org/2", "status": 200,
                          "sha256": hashlib.sha256(b"ok").hexdigest()})
        self.assertRegex(receipt["fetchedAt"], r"^1970-01-1\dT.*\+00:00$")

    def test_huge_retry_after_stays_stopped(self):
        self.assertEqual(pf.retry_after({"Retry-After": "9" * 400}, 5), 5 + pf.LONGEST)

    def test_clock_rollback_does_not_release_a_stop(self):
        web = Web({"https://a.org/1": (429, {}, b"")})
        self.refused(self.run_with(web), "https://a.org/1")
        web.now -= 5 * pf.DAY
        self.refused(self.run_with(web), "https://a.org/2")
        self.assertEqual(len(web.calls), 2)

    def test_failed_save_after_429_never_retries(self):
        web = Web({"https://a.org/1": (429, {}, b"")})
        f, real = self.run_with(web), pf.Fetcher.save

        def save(self, host, data):
            if data["until"]:
                raise OSError("disk full")
            real(self, host, data)

        with mock.patch.object(pf.Fetcher, "save", save):
            with self.assertRaises(OSError):
                f.read("https://a.org/1")
            self.refused(f, "https://a.org/1")
        self.assertEqual(web.calls.count("https://a.org/1"), 1)

    def test_unreadable_state_stops_the_host(self):
        for text in ("", "{", '{"last":1}', '{"last":NaN,"until":0,"reason":""}', "[]"):
            with self.subTest(text=text):
                web = Web()
                (self.dir / "a.org.json").write_text(text)
                self.refused(self.run_with(web), "https://a.org/1")
                self.assertEqual(web.calls, [])

    def test_other_hosts_continue(self):
        web = Web({"https://a.org/1": (429, {}, b"")})
        f = self.run_with(web)
        self.refused(f, "https://a.org/1")
        self.assertEqual(f.read("https://b.org/1"), (200, b"ok"))


class Refusals(Case):
    def test_other_refusals_stop_at_once_for_a_day(self):
        for status in (401, 403, 451, 503):
            with self.subTest(status=status), tempfile.TemporaryDirectory() as d:
                self.dir = Path(d)
                web = Web({"https://a.org/1": (status, {"Retry-After": "1"}, b"")})
                self.refused(self.run_with(web), "https://a.org/1")
                web.now += pf.DAY - 10
                self.refused(self.run_with(web), "https://a.org/2")
                self.assertEqual(len(web.calls), 2)

    def test_failures_are_bounded_then_stop(self):
        for failure in (OSError("down"), http.client.IncompleteRead(b""), (500, {}, b"")):
            with self.subTest(failure=failure), tempfile.TemporaryDirectory() as d:
                self.dir = Path(d)
                web = Web({"https://a.org/1": failure})
                f = self.run_with(web)
                self.refused(f, "https://a.org/1")
                self.refused(f, "https://a.org/2")
                self.assertEqual(web.calls.count("https://a.org/1"), pf.TRIES)
                self.assertNotIn("https://a.org/2", web.calls)

    def test_429_during_a_retry_ends_it(self):
        web = Web({"https://a.org/1": [(500, {}, b""), (429, {}, b""), (200, {}, b"late")]})
        self.refused(self.run_with(web), "https://a.org/1")
        self.assertEqual(web.calls.count("https://a.org/1"), 2)

    def test_blocked_and_unsafe_addresses_are_never_sent(self):
        web = Web()
        f = self.run_with(web)
        for url in ("https://librivox.org/a", "https://forum.LibriVox.org./a", "https://archive.org/details/x_librivox",
                    "https://archive.org/details/x_%6cibrivox", "https://commons.wikimedia.org/w", "https://en.wiktionary.org/a",
                    "https://polingual.com/", "https://www.bucket.foundation/", "http://a.org/", "file:///etc/passwd",
                    "https://u:p@a.org/", "https://a.org:8443/", "https://a.org:x/", "https://a.org/x/../private",
                    "https://a.org/x/%2e%2e/private", "https://../x"):
            with self.subTest(url=url):
                self.refused(f, url)
        self.assertEqual(web.calls, [])

    def test_missing_page_is_none_and_cache_is_reused(self):
        web = Web({"https://a.org/gone": (404, {}, b"")})
        f = self.run_with(web)
        self.assertIsNone(f.get("https://a.org/gone", self.dir / "gone"))
        (self.dir / "have").write_text("x")
        self.assertTrue(f.get("https://a.org/have", self.dir / "have"))
        self.assertNotIn("https://a.org/have", web.calls)


class RobotsFile(Case):
    def test_robots_is_read_before_any_page(self):
        web = Web()
        self.run_with(web).read("https://a.org/x")
        self.assertEqual(web.calls, ["https://a.org/robots.txt", "https://a.org/x"])

    def test_disallowed_path_stops_the_host_and_a_restart(self):
        web = Web({"https://a.org/robots.txt": (200, {}, b"User-agent: *\nDisallow: /no\n")})
        f = self.run_with(web)
        self.refused(f, "https://a.org/no/1")
        self.refused(f, "https://a.org/yes")
        self.refused(self.run_with(web), "https://a.org/yes")
        self.assertEqual(web.calls, ["https://a.org/robots.txt"])

    def test_unreadable_or_unparsable_robots_stops_the_host(self):
        bad = [(400, {}, b""), (401, {}, b""), (403, {}, b""), (418, {}, b""), (429, {}, b""), (503, {}, b""), (302, {"Location": "https://b.org/robots.txt"}, b""), (500, {}, b""),
               (200, {}, b"<!DOCTYPE html>\n<html>"), (200, {}, b"\xff\xfe"), (200, {}, b"Disallow: /\n"),
               (200, {}, b"User-agent:\nDisallow: /\n"), (200, {}, b"User-agent: *\nCrawl-delay: soon\n"),
               (200, {}, b"User-agent: *\nCrawl-delay: nan\n"), (200, {}, b"User-agent: *\nDisallow: no-slash\n"),
               (200, {}, b"#" * (pf.MAX_ROBOTS + 1)), OSError("down")]
        for answer in bad:
            with self.subTest(answer=str(answer)[:60]), tempfile.TemporaryDirectory() as d:
                self.dir = Path(d)
                web = Web({"https://a.org/robots.txt": answer})
                f = self.run_with(web)
                self.refused(f, "https://a.org/x")
                self.refused(f, "https://a.org/y")
                self.assertEqual(set(web.calls), {"https://a.org/robots.txt"})

    def test_missing_robots_means_the_host_is_allowed(self):
        for status in (404, 410):
            with self.subTest(status=status), tempfile.TemporaryDirectory() as d:
                self.dir = Path(d)
                web = Web({"https://a.org/robots.txt": (status, {}, b"<html>not here")})
                f = self.run_with(web)
                self.assertEqual(f.read("https://a.org/x"), (200, b"ok"))
                f.read("https://a.org/y")
                self.assertEqual(web.calls, ["https://a.org/robots.txt", "https://a.org/x", "https://a.org/y"])
                self.assertTrue(all(b - a >= pf.DELAY for a, b in zip(web.times, web.times[1:])))

    def test_missing_robots_does_not_open_a_blocked_or_stopped_host(self):
        web = Web({"https://a.org/robots.txt": (404, {}, b""), "https://a.org/x": (429, {}, b"")})
        f = self.run_with(web)
        self.refused(f, "https://librivox.org/x")
        self.refused(f, "https://a.org/x")
        self.refused(self.run_with(web), "https://a.org/y")
        self.assertEqual(len(web.calls), 2)

    def test_rules_aimed_at_claude_apply_even_when_star_allows(self):
        for agent in ("ClaudeBot", "Claude-Web/1.0", "Claude-User", "anthropic-ai"):
            rules = pf.Rules(f"User-agent: *\nAllow: /\n\nUser-agent: {agent}\nDisallow: /\n")
            self.assertFalse(rules.allowed("/x"), agent)
        self.assertTrue(pf.Rules("User-agent: GPTBot\nDisallow: /\n").allowed("/x"))

    def test_claude_group_never_widens_star(self):
        self.assertFalse(pf.Rules("User-agent: *\nDisallow: /p\n\nUser-agent: ClaudeBot\nAllow: /\n").allowed("/p"))

    def test_wildcards_end_marks_queries_and_longest_rule(self):
        rules = pf.Rules("User-agent: *\nDisallow: /*?p=*\nDisallow: /a\nAllow: /a/b\nDisallow: /*.pdf$\nDisallow: /%7Eme\n")
        for path, ok in (("/x?p=1", False), ("/x?q=1", True), ("/a/c", False), ("/a/b", True), ("/f.pdf", False),
                         ("/f.pdf?x", True), ("/~me", False), ("/%7eme", False)):
            self.assertEqual(rules.allowed(path), ok, path)

    def test_grouped_agents_share_rules(self):
        rules = pf.Rules("User-agent: x\nUser-agent: *\nDisallow: /p # note\nSitemap: https://a.org/s\n")
        self.assertFalse(rules.allowed("/p"))


class Redirects(Case):
    def test_each_hop_is_checked_on_its_own_host(self):
        web = Web({"https://a.org/1": (302, {"Location": "https://b.org/no"}, b""),
                   "https://b.org/robots.txt": (200, {}, b"User-agent: *\nDisallow: /no\n")})
        self.refused(self.run_with(web), "https://a.org/1")
        self.assertEqual(web.calls, ["https://a.org/robots.txt", "https://a.org/1", "https://b.org/robots.txt"])

    def test_same_host_redirect_to_a_disallowed_path_stops(self):
        web = Web({"https://a.org/robots.txt": (200, {}, b"User-agent: *\nDisallow: /no\n"),
                   "https://a.org/1": (301, {"location": "/no"}, b"")})
        self.refused(self.run_with(web), "https://a.org/1")
        self.assertNotIn("https://a.org/no", web.calls)

    def test_redirect_to_blocked_or_plain_http_is_refused(self):
        for target in ("https://librivox.org/x", "http://b.org/x", "//commons.wikimedia.org/x"):
            with self.subTest(target=target), tempfile.TemporaryDirectory() as d:
                self.dir = Path(d)
                web = Web({"https://a.org/1": (302, {"Location": target}, b"")})
                self.refused(self.run_with(web), "https://a.org/1")
                self.assertEqual(len(web.calls), 2)

    def test_redirect_to_429_stops_the_target_and_loops_end(self):
        web = Web({"https://a.org/1": (302, {"Location": "https://b.org/1"}, b""), "https://b.org/1": (429, {}, b""),
                   "https://c.org/1": (302, {"Location": "/1"}, b"")})
        f = self.run_with(web)
        self.refused(f, "https://a.org/1")
        self.refused(f, "https://b.org/2")
        self.assertEqual(web.calls.count("https://b.org/1"), 1)
        self.refused(f, "https://c.org/1")
        self.assertEqual(web.calls.count("https://c.org/1"), pf.HOPS + 1)

    def test_builtin_client_does_not_follow_redirects(self):
        self.assertIsNone(pf.NoRedirect().redirect_request(None, None, 302, "", {}, "https://b.org"))
        self.assertTrue(any(isinstance(h, pf.NoRedirect) for h in pf.OPENER.handlers))


def worker(state, log, count):
    def send(url):
        with open(log, "a") as f:
            f.write(f"{time.time()}\n")
        return 200, {}, OPEN

    f = pf.Fetcher(state, send, stopped={})
    for n in range(count):
        f.read(f"https://a.org/{n}")


class Rate(Case):
    def test_requests_including_robots_retries_and_redirects_are_spaced(self):
        web = Web({"https://a.org/1": [(500, {}, b""), (302, {"Location": "/2"}, b"")]})
        self.run_with(web).read("https://a.org/1")
        self.assertEqual(len(web.calls), 4)
        self.assertTrue(all(b - a >= pf.DELAY for a, b in zip(web.times, web.times[1:])))

    def test_spacing_survives_a_restart_and_clock_rollback(self):
        web = Web()
        self.run_with(web).read("https://a.org/1")
        web.slept.clear()
        web.now -= 500
        self.run_with(web).read("https://a.org/2")
        self.assertEqual(web.slept, [pf.DELAY, pf.DELAY])

    def test_crawl_delay_is_honored(self):
        web = Web({"https://a.org/robots.txt": (200, {}, b"User-agent: *\nCrawl-delay: 10\nDisallow: /no\n")})
        f = self.run_with(web)
        f.read("https://a.org/1")
        f.read("https://a.org/2")
        self.assertGreaterEqual(web.times[2] - web.times[1], 10)
        self.assertGreaterEqual(web.times[1] - web.times[0], 10)

    def test_processes_share_one_limit(self):
        log, ctx = self.dir / "log", multiprocessing.get_context("spawn")
        jobs = [ctx.Process(target=worker, args=(self.dir / "state", log, 1)) for _ in range(3)]
        for j in jobs:
            j.start()
        for j in jobs:
            j.join(60)
            self.assertEqual(j.exitcode, 0)
        times = sorted(float(t) for t in log.read_text().split())
        self.assertEqual(len(times), 6)
        self.assertTrue(all(b - a >= pf.DELAY - 0.01 for a, b in zip(times, times[1:])), times)


class OneClient(unittest.TestCase):
    def test_every_content_script_uses_this_fetcher(self):
        self.assertTrue(issubclass(open_stories.Fetcher, pf.Fetcher))
        self.assertIs(open_news.st.Fetcher, open_stories.Fetcher)
        for name in ("open_news.py", "open_catalog.py", "open_catalog_fetch.py"):
            tree = ast.parse((HERE / name).read_text())
            names = {a.name for n in ast.walk(tree) if isinstance(n, ast.Import) for a in n.names}
            self.assertFalse(names & {"urllib.request", "requests", "http.client", "socket"}, name)
        self.assertNotIn('"clone"', (HERE / "open_catalog_fetch.py").read_text())


if __name__ == "__main__":
    unittest.main()
