import test from "node:test";
import assert from "node:assert/strict";
import { randomUUID } from "node:crypto";
import { normalizeState, type Atom } from "@bucket-foundation/academy-shared/src/lib/academy/engine";
import { createMobileSync } from "@bucket-foundation/academy-shared/src/lib/academy/mobile-sync";
import { RETRY_MS, watchReconnect } from "@bucket-foundation/academy-shared/src/lib/academy/reconnect";
import { createRemoteSync } from "../src/lib/academy/remote-sync";
import { deviceCodeFromSearch, isSignedOut } from "../src/lib/academy/device-code";
import { corpusAtomsVersion } from "@bucket-foundation/academy-shared/src/lib/academy/replay";
import { createReviewLogHandlers, type AppendRow, type StoredReview } from "../src/lib/academy/review-log-server";
import { createReviewSync, type Fetcher, type ReviewEvent } from "@bucket-foundation/academy-shared/src/lib/academy/review-sync";
import { canonicalSyncBase, DEFAULT_SYNC_BASE } from "@bucket-foundation/academy-shared/src/lib/academy/sync-base";
import { MemoryVault, type StoredSession } from "@bucket-foundation/academy-shared/src/lib/academy/token-store";

const BRANCH = "01-mathematics";
const ATOMS = [{ id: "a1", title: "A1", shell: "nucleus" }] as unknown as Atom[];
const T0 = Date.UTC(2026, 9, 19, 9);

function memoryStorage(): Storage {
  const m = new Map<string, string>();
  return {
    getItem: (k) => m.get(k) ?? null,
    setItem: (k, v) => void m.set(k, String(v)),
    removeItem: (k) => void m.delete(k),
    clear: () => m.clear(),
    key: (i) => Array.from(m.keys())[i] ?? null,
    get length() {
      return m.size;
    },
  };
}

class Hosted {
  online = true;
  posts = 0;
  log: (AppendRow & { seq: number })[] = [];
  handlers = createReviewLogHandlers({
    enabled: () => true,
    configured: () => true,
    origins: () => [],
    now: () => T0 + 3_600_000,
    verifyUser: async () => "u1",
    readAgeBand: async () => ({ ok: true, band: "18plus" }),
    appendReviews: async (_uid, rows) =>
      rows.map((r) => {
        const prev = this.log.find((x) => x.review_id === r.review_id);
        if (prev) return { review_id: r.review_id, status: "duplicate" as const, seq: prev.seq };
        const seq = this.log.length + 1;
        this.log.push({ ...r, seq });
        return { review_id: r.review_id, status: "inserted" as const, seq };
      }),
    readLog: async (_uid, since, limit) => this.log.filter((r) => r.seq > since).slice(0, limit).map((r) => this.stored(r)),
    readBranch: async () => ({ baseline: normalizeState(null), rows: this.log.map((r) => this.stored(r)) }),
    writeFold: async () => true,
    syncMastery: async () => ({ advanced: 0 }),
    atoms: (branch) => ({ [corpusAtomsVersion(branch)]: ATOMS }),
  });

  stored(r: AppendRow & { seq: number }): StoredReview {
    return { ...r, reviewed_at: Date.parse(r.reviewed_at), seq: r.seq };
  }

  fetch: Fetcher = async (input, init) => {
    if (!this.online) throw new TypeError("offline");
    const req = new Request(new URL(String(input), "https://www.bucket.foundation"), init as RequestInit);
    if (req.method === "POST") this.posts++;
    return req.method === "POST" ? this.handlers.POST(req) : this.handlers.GET(req);
  };
}

function device(server: Hosted, storage = memoryStorage()) {
  return createReviewSync({ storage: () => storage, fetch: server.fetch, uuid: randomUUID, readLocal: () => null, pushSnapshot: async () => true, lock: (fn) => fn() });
}

const review = (id: string): ReviewEvent => ({ card_id: id, rating: 3, level: "recall", reviewed_at: T0, tz: "UTC", atoms_version: corpusAtomsVersion(BRANCH) });

class FakeEvents {
  listeners = new Map<string, Set<() => void>>();
  visibilityState = "visible";
  addEventListener(type: string, fn: EventListenerOrEventListenerObject | null) {
    if (!this.listeners.has(type)) this.listeners.set(type, new Set());
    this.listeners.get(type)!.add(fn as () => void);
  }
  removeEventListener(type: string, fn: EventListenerOrEventListenerObject | null) {
    this.listeners.get(type)?.delete(fn as () => void);
  }
  fire(type: string) {
    Array.from(this.listeners.get(type) ?? []).forEach((fn) => fn());
  }
}

class FakeTimers {
  queue: { fn: () => void; ms: number; id: number }[] = [];
  next = 0;
  setTimeout = (fn: () => void, ms: number) => {
    const id = ++this.next;
    this.queue.push({ fn, ms, id });
    return id;
  };
  clearTimeout = (id: unknown) => {
    this.queue = this.queue.filter((t) => t.id !== id);
  };
  fireNext(): number | null {
    const t = this.queue.shift();
    if (!t) return null;
    t.fn();
    return t.ms;
  }
}

const settle = () => new Promise((r) => setTimeout(r, 0));

test("the apex host maps to the www host the site redirects to", () => {
  assert.equal(canonicalSyncBase(DEFAULT_SYNC_BASE), "https://www.bucket.foundation");
  assert.equal(canonicalSyncBase("https://bucket.foundation/"), "https://www.bucket.foundation");
  assert.equal(canonicalSyncBase("https://www.bucket.foundation"), "https://www.bucket.foundation");
  assert.equal(canonicalSyncBase("http://10.0.2.2:3000"), "http://10.0.2.2:3000");
  assert.equal(canonicalSyncBase("http://127.0.0.1:3000/"), "http://127.0.0.1:3000");
});

test("desktop and mobile clients configured with bucket.foundation call the www host directly", async () => {
  const hosts = new Set<string>();
  const spy: Fetcher = async (input) => {
    hosts.add(new URL(String(input)).host);
    return new Response(JSON.stringify({ error: "unauthorized" }), { status: 401 });
  };
  const session: StoredSession = { access_token: "at", refresh_token: "rt", expires_at: 4_000_000_000, user_id: "u1", device_id: "dev_1", supabase_url: "http://sb.test", anon_key: "anon" };
  const vault = new MemoryVault();
  await vault.set(session);
  const desktop = createRemoteSync({ base: DEFAULT_SYNC_BASE, storage: () => memoryStorage(), vault, device: { id: "dev_1", publicKey: "pk", sign: () => "sig" }, readLocal: () => null, fetch: spy });
  await desktop.signedFetch("/api/academy/progress");
  await desktop.login("cli", "test", () => undefined).catch(() => undefined);
  const mobileVault = new MemoryVault();
  await mobileVault.set({ ...session, device_id: "mobile" });
  const mobile = createMobileSync({ base: DEFAULT_SYNC_BASE, storage: () => memoryStorage(), vault: mobileVault, fetch: spy, readLocal: () => null });
  await mobile.sendCode("me@bucket.test");
  await mobile.route("/local/review-log", "GET", null);
  hosts.delete("sb.test");
  assert.deepEqual(Array.from(hosts), ["www.bucket.foundation"]);
});

test("a grade made offline lands once when the connection returns and shows on another device", async () => {
  const server = new Hosted();
  server.online = false;
  const phone = device(server);
  const events = new FakeEvents();
  const timers = new FakeTimers();
  phone.appendReview(BRANCH, review("a1"));
  const stop = watchReconnect(events, events, () => phone.flush(), () => phone.pending().length, timers);
  await settle();
  assert.equal(phone.pending().length, 1);
  assert.equal(timers.fireNext(), RETRY_MS[0]);
  await settle();
  assert.equal(timers.queue[0]?.ms, RETRY_MS[1]);
  server.online = true;
  events.fire("online");
  events.fire("focus");
  events.fire("visibilitychange");
  await settle();
  await settle();
  await phone.flush();
  assert.equal(phone.pending().length, 0);
  assert.equal(server.log.length, 1);
  assert.equal(timers.queue.length, 0);
  phone.appendReview(BRANCH, { ...review("a1"), review_id: server.log[0].review_id });
  await phone.flush();
  assert.equal(server.log.length, 1);
  const laptop = device(server);
  const pulled = await laptop.pullLog();
  assert.deepEqual(pulled?.map((r) => r.card_id), ["a1"]);
  assert.equal(laptop.cursor(), 1);
  stop();
  events.fire("online");
  await settle();
  assert.ok(server.posts >= 1);
});

test("the device page reads the code from its link", () => {
  assert.equal(deviceCodeFromSearch("?code=QVLGREFK"), "QVLGREFK");
  assert.equal(deviceCodeFromSearch("?code=qvlg-refk"), "QVLGREFK");
  assert.equal(deviceCodeFromSearch("?code=short"), null);
  assert.equal(deviceCodeFromSearch(""), null);
});

test("a device check refusal on a signed-in browser does not send the person back to sign in", async () => {
  const res = (status: number, error: string) => new Response(JSON.stringify({ error }), { status });
  assert.equal(await isSignedOut(res(401, "unauthorized")), true);
  assert.equal(await isSignedOut(res(401, "device_refused")), false);
  assert.equal(await isSignedOut(res(503, "sync_unavailable")), false);
});

function loginServer(page: number | "down", start = 200): Fetcher {
  return async (input) => {
    const u = new URL(String(input));
    if (u.pathname === "/api/academy/device/start") {
      if (start !== 200) return new Response(JSON.stringify({ error: "review_log_disabled" }), { status: start });
      return new Response(JSON.stringify({ device_code: "dc", user_code: "QVLGREFK", verification_uri: "https://www.bucket.foundation/device", expires_in: 0, interval: 1 }), { status: 200 });
    }
    if (u.pathname === "/device") {
      if (page === "down") throw new TypeError("fetch failed");
      return new Response("<html></html>", { status: page });
    }
    return new Response("{}", { status: 500 });
  };
}

async function promptFrom(f: Fetcher): Promise<{ prompt: { warning?: string; verification_uri: string } | null; error: string }> {
  const sync = createRemoteSync({ base: DEFAULT_SYNC_BASE, storage: () => memoryStorage(), vault: new MemoryVault(), device: { id: "dev_1", publicKey: "pk", sign: () => "sig" }, readLocal: () => null, fetch: f, sleep: async () => undefined });
  let prompt: { warning?: string; verification_uri: string } | null = null;
  const error = await sync.login("cli", "t", (p) => void (prompt = p)).then(() => "", (e: Error) => e.message);
  return { prompt, error };
}

test("bkt login says why when the approval page or the API cannot be reached", async () => {
  const ok = await promptFrom(loginServer(200));
  assert.equal(ok.prompt?.verification_uri, "https://www.bucket.foundation/device?code=QVLGREFK");
  assert.equal(ok.prompt?.warning, undefined);
  assert.equal((await promptFrom(loginServer(404))).prompt?.warning, "the sign-in page answered 404");
  assert.match((await promptFrom(loginServer("down"))).prompt?.warning ?? "", /unreachable/);
  assert.equal((await promptFrom(loginServer(200, 503))).error, "sign-in could not start: account sync is turned off on the site");
});
