import test from "node:test";
import assert from "node:assert/strict";
import fs from "node:fs";
import path from "node:path";
import { parseCookieHeader, COOKIE_MIGRATION_MARKER, cookieDomainFor, cookieMigrationHeaders, isResearchHost, researchHref, researchRoute } from "@bucket-foundation/academy-shared/src/lib/research-host";

const R = "research.bucket.foundation";

test("research host rewrites pages under /research-os", () => {
  assert.deepEqual(researchRoute(R, "/"), { kind: "rewrite", pathname: "/research-os" });
  assert.deepEqual(researchRoute(R, "/home"), { kind: "rewrite", pathname: "/research-os/home" });
  assert.deepEqual(researchRoute(R, "/workspace/a/b"), { kind: "rewrite", pathname: "/research-os/workspace/a/b" });
  assert.deepEqual(researchRoute("Research.Bucket.Foundation:443", "/learn"), { kind: "rewrite", pathname: "/research-os/learn" });
});

test("research host leaves api, assets, auth and prefixed paths alone", () => {
  for (const p of ["/api/research-os/state", "/api", "/_next/static/x.js", "/logo.png", "/favicon.ico", "/sign-in", "/auth/callback", "/account"]) {
    assert.deepEqual(researchRoute(R, p), { kind: "none" }, p);
  }
  assert.deepEqual(researchRoute(R, "/apiary"), { kind: "rewrite", pathname: "/research-os/apiary" });
});

test("research host 308s prefixed paths and handles odd paths", () => {
  assert.deepEqual(researchRoute(R, "/research-os/home", "?a=1"), { kind: "redirect", url: "https://research.bucket.foundation/home?a=1" });
  assert.deepEqual(researchRoute(R, "/research-os"), { kind: "redirect", url: "https://research.bucket.foundation/" });
  assert.deepEqual(researchRoute(R, "/research-os/research-os"), { kind: "redirect", url: "https://research.bucket.foundation/research-os" });
  assert.deepEqual(researchRoute(R, "//"), { kind: "rewrite", pathname: "/research-os//" });
  assert.deepEqual(researchRoute(R, "/%2Fapi/x"), { kind: "rewrite", pathname: "/research-os/%2Fapi/x" });
  assert.deepEqual(researchRoute(R, "/research%2Dos/home"), { kind: "rewrite", pathname: "/research-os/research%2Dos/home" });
  for (const h of ["bucket-foundation-git-x.vercel.app", "research.bucket.foundation.evil.com", "localhost:3000"]) {
    assert.deepEqual(researchRoute(h, "/home"), { kind: "none" }, h);
  }
});

test("main host keeps /research-os unless the redirect flag is on", () => {
  for (const h of ["bucket.foundation", "www.bucket.foundation", "localhost:3000", null]) {
    assert.deepEqual(researchRoute(h, "/research-os/home"), { kind: "none" });
    assert.deepEqual(researchRoute(h, "/"), { kind: "none" });
  }
  assert.deepEqual(researchRoute("www.bucket.foundation", "/research-os/home", "?x=1", "1"), { kind: "redirect", url: "https://research.bucket.foundation/home?x=1" });
  assert.deepEqual(researchRoute("bucket.foundation", "/research-os", "", "true"), { kind: "redirect", url: "https://research.bucket.foundation/" });
  assert.deepEqual(researchRoute("www.bucket.foundation", "/research-osx", "", "1"), { kind: "none" });
  assert.deepEqual(researchRoute("preview.vercel.app", "/research-os/home", "", "1"), { kind: "none" });
  assert.deepEqual(researchRoute("www.bucket.foundation", "/research-os/home", "", "0"), { kind: "none" });
});

test("researchHref strips the prefix only on the research host", () => {
  assert.equal(researchHref("/research-os/home", R), "/home");
  assert.equal(researchHref("/research-os", R), "/");
  assert.equal(researchHref("/research-os?q=1", R), "/?q=1");
  assert.equal(researchHref("/account", R), "/account");
  assert.equal(researchHref("/research-os/home", "www.bucket.foundation"), "/research-os/home");
  assert.equal(isResearchHost(null), false);
});

test("cookie domain comes from the request host alone", () => {
  assert.equal(cookieDomainFor(R), ".bucket.foundation");
  assert.equal(cookieDomainFor("www.bucket.foundation"), ".bucket.foundation");
  assert.equal(cookieDomainFor("bucket.foundation:443"), ".bucket.foundation");
  assert.equal(cookieDomainFor("localhost:3000"), undefined);
  assert.equal(cookieDomainFor("x.vercel.app"), undefined);
  assert.equal(cookieDomainFor("evilbucket.foundation"), undefined);
});

test("cookie migration expires host-only sb chunks and re-sets them on the shared domain", () => {
  const jar = [{ name: "sb-p-auth-token.0", value: "a" }, { name: "sb-p-auth-token.1", value: "b" }, { name: "other", value: "z" }];
  const h = cookieMigrationHeaders(R, jar);
  assert.deepEqual(h, [
    "sb-p-auth-token.0=; Path=/; SameSite=Lax; Secure; Max-Age=0",
    "sb-p-auth-token.0=a; Path=/; SameSite=Lax; Secure; Domain=.bucket.foundation; Max-Age=34560000",
    "sb-p-auth-token.1=; Path=/; SameSite=Lax; Secure; Max-Age=0",
    "sb-p-auth-token.1=b; Path=/; SameSite=Lax; Secure; Domain=.bucket.foundation; Max-Age=34560000",
    `${COOKIE_MIGRATION_MARKER}=1; Path=/; SameSite=Lax; Secure; Domain=.bucket.foundation; Max-Age=34560000`,
  ]);
  for (const line of h.filter((l) => l.includes("Max-Age=0"))) assert.ok(!line.includes("Domain="));
  const fresh = cookieMigrationHeaders(R, jar, true, ["sb-p-auth-token.0"]);
  assert.ok(!fresh.some((l) => l.startsWith("sb-p-auth-token.0=a")));
  assert.deepEqual(cookieMigrationHeaders(R, [...jar, { name: COOKIE_MIGRATION_MARKER, value: "1" }]), []);
  assert.deepEqual(cookieMigrationHeaders("localhost:3000", jar), []);
  assert.deepEqual(cookieMigrationHeaders("x.vercel.app", jar), []);
});

test("duplicate sb names expire the host-only copy and never re-set a stale value", () => {
  const jar = parseCookieHeader("sb-p-auth-token=stale; other=1; sb-p-auth-token=fresh; sb-p-auth-token.0=x");
  assert.equal(jar.filter((c) => c.name === "sb-p-auth-token").length, 2);
  const h = cookieMigrationHeaders(R, jar);
  assert.deepEqual(h.filter((l) => l.startsWith("sb-p-auth-token=")), ["sb-p-auth-token=; Path=/; SameSite=Lax; Secure; Max-Age=0"]);
  assert.ok(!h.some((l) => l.includes("stale") || l.includes("fresh")));
  assert.ok(h.includes("sb-p-auth-token.0=x; Path=/; SameSite=Lax; Secure; Domain=.bucket.foundation; Max-Age=34560000"));
});

test("after migration a duplicated sb name still loses its host-only copy", () => {
  const jar = parseCookieHeader(`${COOKIE_MIGRATION_MARKER}=1; sb-p-auth-token=stale; sb-p-auth-token=fresh; sb-p-auth-token.0=x`);
  assert.deepEqual(cookieMigrationHeaders(R, jar), ["sb-p-auth-token=; Path=/; SameSite=Lax; Secure; Max-Age=0"]);
  assert.deepEqual(cookieMigrationHeaders(R, parseCookieHeader(`${COOKIE_MIGRATION_MARKER}=1; sb-p-auth-token=one`)), []);
});

test("the session middleware runs on academy API routes so a refreshed session is saved", () => {
  const source = fs.readFileSync(path.join(__dirname, "../src/middleware.ts"), "utf8");
  const pattern = source.match(/"(\/\(\(\?!_next[^"]+)"/)?.[1]?.replace(/\\\\/g, "\\");
  assert.ok(pattern);
  const re = new RegExp(`^${pattern}$`);
  assert.ok(re.test("/api/academy/devices"));
  assert.ok(re.test("/api/academy/device/approve"));
  assert.ok(re.test("/api/kruse/search"));
  assert.ok(!re.test("/api/academy/review-log"));
  assert.ok(!re.test("/api/academy/progress"));
  assert.ok(!re.test("/api/polingual"));
  assert.ok(re.test("/device"));
});

test("middleware on the device approve route expires a stale host-only session copy and passes the request through", async () => {
  process.env.NEXT_PUBLIC_SUPABASE_URL = "http://127.0.0.1:9";
  process.env.NEXT_PUBLIC_SUPABASE_ANON_KEY = "anon";
  /* eslint-disable-next-line @typescript-eslint/no-require-imports */
  const { middleware } = require("../src/middleware") as typeof import("../src/middleware");
  const { NextRequest } = await import("next/server");
  const req = new NextRequest("https://www.bucket.foundation/api/academy/device/approve", {
    method: "POST",
    headers: { host: "www.bucket.foundation", cookie: `${COOKIE_MIGRATION_MARKER}=1; sb-p-auth-token=stale; sb-p-auth-token=fresh` },
  });
  const res = await middleware(req);
  assert.equal(res.status, 200);
  assert.equal(res.headers.get("location"), null);
  assert.ok(res.headers.getSetCookie().includes("sb-p-auth-token=; Path=/; SameSite=Lax; Secure; Max-Age=0"));
});
