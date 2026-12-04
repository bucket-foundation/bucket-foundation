import "./lobby-test-env";
import test from "node:test";
import assert from "node:assert/strict";
import { NextRequest } from "next/server";
import * as groups from "../src/lib/academy/groups-server";
import { fakeDb, type Row } from "./lobby-fake-db";
import { boardLang, knownWord, thinList, wordSet, THIN_LIST } from "../src/lib/academy/polyboard-words";
import { erasePolyboardUser } from "../src/lib/academy/polyboard-server";
import {
  boardMap,
  center,
  fullBag,
  joinMatch,
  matchView,
  newMatch,
  normalizeClaims,
  normalizeLangs,
  normalizePlacement,
  passMove,
  playGeometry,
  playMove,
  premium,
  resignMatch,
  scrubPlayer,
  DELETED_NAME,
  sortViews,
  swapMove,
  type MatchRow,
} from "../src/lib/academy/polyboard";

const ID = "00000000-0000-4000-8000-0000000000b7";
const NOW = "2026-12-04T10:00:00.000Z";
const first = () => 0;

function playing(racks: Record<string, string[]>, over: Partial<MatchRow> = {}): MatchRow {
  const m = newMatch({ id: ID, creator: "a", name: "Ana", langs: ["en", "es"], seats: 2, now: NOW, code: "ABC234", random: first });
  return {
    ...m,
    player_ids: ["a", "b"],
    players: [
      { id: "a", name: "Ana", score: 0, resigned: false, used: [] },
      { id: "b", name: "Bo", score: 0, resigned: false, used: [] },
    ],
    status: "playing",
    racks,
    bag: m.bag.slice(0, 40),
    ...over,
  };
}

const place = (pairs: [number, string][]) => new Map(pairs);

test("bag holds 98 tiles and the board has a symmetric premium layout", () => {
  assert.equal(fullBag().length, 98);
  assert.equal(premium(0, 11), "tw");
  assert.equal(premium(120, 11), "tw");
  assert.equal(premium(12, 11), "dw");
  assert.equal(premium(center(11), 11), "none");
  assert.equal(center(11), 60);
});

test("input normalizers reject malformed payloads", () => {
  assert.deepEqual(normalizeLangs(["EN", "es", "en"]), ["en", "es"]);
  assert.equal(normalizeLangs(["en"]), null);
  assert.equal(normalizePlacement([{ cell: 60, letter: "a" }, { cell: 60, letter: "b" }], 11), null);
  assert.equal(normalizePlacement([{ cell: 121, letter: "a" }], 11), null);
  assert.equal(normalizeClaims([{ word: "CAT", lang: "en" }]), null);
});

test("the first play must cross the center and stay in one line", () => {
  const empty = boardMap({});
  assert.deepEqual(playGeometry(empty, place([[0, "a"], [1, "t"]]), 11), { ok: false, error: "center" });
  assert.deepEqual(playGeometry(empty, place([[60, "a"], [72, "t"]]), 11), { ok: false, error: "line" });
  assert.deepEqual(playGeometry(empty, place([[59, "a"], [61, "t"]]), 11), { ok: false, error: "gap" });
  assert.equal(playGeometry(empty, place([[59, "a"], [60, "t"]]), 11).ok, true);
});

test("a play scores on the server and doubles the first word in each language", () => {
  const m = playing({ a: ["c", "a", "t", "e", "e", "e", "e"], b: ["s", "o", "o", "o", "o", "o", "o"] });
  const r = playMove(m, "a", place([[59, "c"], [60, "a"], [61, "t"]]), [{ word: "cat", lang: "en" }], NOW, knownWord);
  assert.ok(r.ok);
  assert.equal(r.scored, 8);
  assert.equal(r.match.racks.a.length, 7);
  assert.equal(r.match.bag.length, 37);
  assert.equal(r.match.turn, 1);
  assert.deepEqual(r.match.players[0].used, ["en"]);

  const r2 = playMove(r.match, "b", place([[71, "s"]]), [{ word: "as", lang: "es" }], NOW, knownWord);
  assert.ok(r2.ok);
  assert.equal(r2.scored, 4);
});

test("cross words score each run and repeat languages lose the fresh bonus", () => {
  const m = playing(
    { a: ["e", "x", "x", "x", "x", "x", "x"], b: ["o"] },
    { board: { "59": "c", "60": "a", "61": "t", "71": "s" }, players: [
      { id: "a", name: "Ana", score: 8, resigned: false, used: ["en"] },
      { id: "b", name: "Bo", score: 4, resigned: false, used: ["es"] },
    ] },
  );
  const r = playMove(m, "a", place([[72, "e"]]), [{ word: "se", lang: "es" }, { word: "te", lang: "es" }], NOW, knownWord);
  assert.ok(r.ok);
  assert.equal(r.scored, 6);
  assert.deepEqual(r.match.players[0].used.sort(), ["en", "es"]);
});

test("the server refuses wrong turns, tiles off the rack, mislabeled words and other languages", () => {
  const m = playing({ a: ["c", "a", "t"], b: ["d", "o", "g"] });
  assert.deepEqual(playMove(m, "b", place([[60, "d"], [61, "o"]]), [{ word: "do", lang: "en" }], NOW, knownWord), { ok: false, error: "not_your_turn" });
  assert.deepEqual(playMove(m, "z", place([[60, "c"]]), [{ word: "c", lang: "en" }], NOW, knownWord), { ok: false, error: "not_member" });
  assert.deepEqual(playMove(m, "a", place([[60, "d"], [61, "o"]]), [{ word: "do", lang: "en" }], NOW, knownWord), { ok: false, error: "not_in_rack" });
  assert.deepEqual(playMove(m, "a", place([[60, "c"], [61, "a"]]), [{ word: "cat", lang: "en" }], NOW, knownWord), { ok: false, error: "words" });
  assert.deepEqual(playMove(m, "a", place([[60, "c"], [61, "a"]]), [{ word: "ca", lang: "fr" }], NOW, knownWord), { ok: false, error: "lang" });
});

test("emptying the rack with an empty bag ends the match and moves the leftover tiles", () => {
  const m = playing({ a: ["a", "t"], b: ["q"] }, { bag: [] });
  const r = playMove(m, "a", place([[60, "a"], [61, "t"]]), [{ word: "at", lang: "en" }], NOW, knownWord);
  assert.ok(r.ok);
  assert.equal(r.match.status, "done");
  assert.equal(r.match.players[0].score, 4 + 10);
  assert.equal(r.match.players[1].score, 0);
});

test("passes, swaps and resigns move the turn and end stalled games", () => {
  const m = playing({ a: ["a", "b"], b: ["c"] });
  const s = swapMove(m, "a", ["a"], NOW, first);
  assert.ok(s.ok);
  assert.equal(s.match.racks.a.length, 7);
  assert.equal(s.match.bag.length, 40 - 6 + 1);
  assert.equal(s.match.turn, 1);
  assert.deepEqual(swapMove(playing({ a: ["a"], b: [] }, { bag: [] }), "a", ["a"], NOW), { ok: false, error: "bag_low" });

  let cur = m;
  for (let i = 0; i < 4; i++) {
    const p = passMove(cur, i % 2 === 0 ? "a" : "b", NOW);
    assert.ok(p.ok);
    cur = p.match;
  }
  assert.equal(cur.status, "done");

  const q = resignMatch(m, "b", NOW);
  assert.ok(q.ok);
  assert.equal(q.match.status, "done");
  assert.deepEqual(q.match.racks.b, []);
});

test("joining fills a seat and starts the match with full racks", () => {
  const m = newMatch({ id: ID, creator: "a", name: "Ana", langs: ["en", "es"], seats: 2, now: NOW, code: "ABC234", random: first });
  const j = joinMatch(m, "b", "Bo", NOW);
  assert.ok(j.ok);
  assert.equal(j.match.status, "playing");
  assert.equal(j.match.racks.a.length, 7);
  assert.equal(j.match.racks.b.length, 7);
  assert.equal(j.match.bag.length, 84);
  assert.deepEqual(joinMatch(j.match, "c", "Cy", NOW), { ok: false, error: "match_started" });
});

test("a view shows only the caller's rack and sorts my turn first", () => {
  const m = playing({ a: ["a"], b: ["b"] });
  const v = matchView(m, "b");
  assert.deepEqual(v.rack, ["b"]);
  assert.equal(JSON.stringify(v).includes('"racks"'), false);
  assert.equal(JSON.stringify(v).includes('"bag"'), false);
  const views = sortViews([{ ...v, id: "x", updatedAt: "2026-12-05" }, matchView(m, "a")]);
  assert.equal(views[0].me, "a");
});

function setup(rows: Row[]) {
  const { db, tables } = fakeDb({ polyboard_matches: rows, group_blocks: [] }, { polyboard_matches: ["code"] });
  const g = groups as unknown as Record<string, unknown>;
  g.service = () => db;
  g.requestUser = async (r: NextRequest) => r.headers.get("x-test-user");
  g.blocksTouching = async () => [];
  return tables;
}

function post(path: string, uid: string | null, body: Row) {
  const headers: Record<string, string> = { "content-type": "application/json", "x-polingual-client": "web" };
  if (uid) headers["x-test-user"] = uid;
  return new NextRequest(`http://x/api/academy/polyboard/${path}`, { method: "POST", headers, body: JSON.stringify(body) });
}

function get(path: string, uid: string) {
  return new NextRequest(`http://x/api/academy/polyboard/${path}`, { headers: { "x-test-user": uid } });
}

type View = { id: string; code: string; status: string; turn: string | null; rack: string[]; version: number; players: { id: string; score: number }[] };

test("routes: create, join by code, play, poll and list", async () => {
  const tables = setup([]);
  const create = await import("../src/app/api/academy/polyboard/create/route");
  const join = await import("../src/app/api/academy/polyboard/join/route");
  const move = await import("../src/app/api/academy/polyboard/move/route");
  const state = await import("../src/app/api/academy/polyboard/state/route");
  const list = await import("../src/app/api/academy/polyboard/list/route");

  assert.equal((await create.POST(post("create", null, { langs: ["en", "es"], displayName: "Ana" }))).status, 401);
  assert.equal((await create.POST(post("create", "a", { langs: ["en"], displayName: "Ana" }))).status, 400);
  const made = (await (await create.POST(post("create", "a", { langs: ["en", "es"], displayName: "Ana" }))).json()) as { match: View };
  assert.equal(made.match.status, "waiting");

  assert.equal((await join.POST(post("join", "b", { code: "ZZZ999", displayName: "Bo" }))).status, 404);
  const joined = (await (await join.POST(post("join", "b", { code: made.match.code, displayName: "Bo" }))).json()) as { match: View };
  assert.equal(joined.match.status, "playing");
  assert.equal(joined.match.rack.length, 7);
  assert.equal(joined.match.turn, "a");

  const row = tables.polyboard_matches[0] as unknown as MatchRow;
  row.racks.a = ["c", "a", "t", "e", "e", "e", "e"];

  assert.equal((await move.POST(post("move", "b", { matchId: row.id, tiles: [{ cell: 60, letter: "c" }], words: [{ word: "c", lang: "en" }] }))).status, 400);
  assert.equal((await move.POST(post("move", "c", { matchId: row.id, tiles: [{ cell: 60, letter: "c" }, { cell: 61, letter: "a" }], words: [{ word: "ca", lang: "en" }] }))).status, 404);
  const wrong = await move.POST(post("move", "b", { matchId: row.id, tiles: [{ cell: 60, letter: "c" }, { cell: 61, letter: "a" }], words: [{ word: "ca", lang: "en" }] }));
  assert.equal(wrong.status, 409);
  assert.equal(((await wrong.json()) as { error: string }).error, "not_your_turn");

  const played = await move.POST(post("move", "a", { matchId: row.id, tiles: [{ cell: 59, letter: "c" }, { cell: 60, letter: "a" }, { cell: 61, letter: "t" }], words: [{ word: "cat", lang: "en" }] }));
  assert.equal(played.status, 200);
  const after = ((await played.json()) as { match: View }).match;
  assert.equal(after.players[0].score, 8);
  assert.equal(after.turn, "b");

  const same = (await (await state.GET(get(`state?matchId=${row.id}&since=${after.version}`, "b"))).json()) as { changed: boolean };
  assert.equal(same.changed, false);
  const fresh = (await (await state.GET(get(`state?matchId=${row.id}&since=0`, "b"))).json()) as { changed: boolean; match: View };
  assert.equal(fresh.match.rack.length, 7);
  assert.notDeepEqual(fresh.match.rack, after.rack);
  assert.equal((await state.GET(get(`state?matchId=${row.id}`, "c"))).status, 404);

  const listed = (await (await list.GET(get("list", "b"))).json()) as { matches: View[] };
  assert.equal(listed.matches.length, 1);
  assert.equal(listed.matches[0].turn, "b");
  assert.equal(((await (await list.GET(get("list", "c"))).json()) as { matches: View[] }).matches.length, 0);
});

test("routes: a stale version is refused with 409", async () => {
  const m = playing({ a: ["c", "a", "t"], b: ["o"] });
  const tables = setup([m as unknown as Row]);
  const move = await import("../src/app/api/academy/polyboard/move/route");
  const g = groups as unknown as Record<string, unknown>;
  const real = g.service as () => { from: (t: string) => Record<string, unknown> };
  g.service = () => ({
    ...real(),
    from: (t: string) => {
      const q = real().from(t);
      return { ...q, update: (p: Row) => ((tables.polyboard_matches[0] as Row).version = 99, (q.update as (p: Row) => unknown)(p)) };
    },
  });
  const r = await move.POST(post("move", "a", { matchId: ID, tiles: [{ cell: 60, letter: "a" }, { cell: 61, letter: "t" }], words: [{ word: "at", lang: "en" }] }));
  assert.equal(r.status, 409);
  assert.equal(((await r.json()) as { error: string }).error, "stale_match");
});

test("the server rejects gibberish, words from another language and fake new-language claims", () => {
  const m = playing({ a: ["x", "q", "g", "a", "t", "o", "c"], b: ["o"] });
  assert.deepEqual(playMove(m, "a", place([[60, "x"], [61, "q"]]), [{ word: "xq", lang: "en" }], NOW, knownWord), { ok: false, error: "unknown_word" });
  assert.deepEqual(playMove(m, "a", place([[59, "g"], [60, "a"], [61, "t"], [62, "o"]]), [{ word: "gato", lang: "en" }], NOW, knownWord), { ok: false, error: "unknown_word" });
  assert.ok(playMove(m, "a", place([[59, "g"], [60, "a"], [61, "t"], [62, "o"]]), [{ word: "gato", lang: "es" }], NOW, knownWord).ok);

  const used = playing({ a: ["c", "a", "t", "e", "e", "e", "e"], b: ["o"] }, { players: [
    { id: "a", name: "Ana", score: 0, resigned: false, used: ["en"] },
    { id: "b", name: "Bo", score: 0, resigned: false, used: [] },
  ] });
  assert.deepEqual(playMove(used, "a", place([[59, "c"], [60, "a"], [61, "t"]]), [{ word: "cat", lang: "es" }], NOW, knownWord), { ok: false, error: "unknown_word" });
  const honest = playMove(used, "a", place([[59, "c"], [60, "a"], [61, "t"]]), [{ word: "cat", lang: "en" }], NOW, knownWord);
  assert.ok(honest.ok);
  assert.equal(honest.scored, 4);
});

test("word lists load for Latin-script languages and refuse unknown or unsafe codes", () => {
  for (const l of ["en", "es", "fr", "de", "it", "pt"]) assert.equal(boardLang(l), true, l);
  assert.equal(boardLang("ja"), false);
  assert.equal(boardLang("../en"), false);
  assert.equal(knownWord("chat", "fr"), true);
  assert.equal(knownWord("chat", "ja"), false);
});

test("deleting an account resigns the player and keeps the match for the others", () => {
  const three = playing({ a: ["c"], b: ["d"], c: ["e"] }, {
    seats: 3,
    player_ids: ["a", "b", "c"],
    players: [
      { id: "a", name: "Ana", score: 5, resigned: false, used: [] },
      { id: "b", name: "Bo", score: 0, resigned: false, used: [] },
      { id: "c", name: "Cy", score: 0, resigned: false, used: [] },
    ],
    moves: [{ by: "a", kind: "play", cells: [60], words: [], score: 5, at: NOW }],
  });
  const s = scrubPlayer(three, "a", "tomb", NOW);
  assert.ok(s);
  assert.equal(s.status, "playing");
  assert.equal(s.turn, 1);
  assert.deepEqual(s.player_ids, ["tomb", "b", "c"]);
  assert.equal(s.creator_id, "tomb");
  assert.deepEqual(s.players[0], { id: "tomb", name: DELETED_NAME, score: 5, resigned: true, used: [], deleted: true });
  assert.equal(JSON.stringify([s.player_ids, s.players, s.moves, Object.keys(s.racks), s.creator_id]).includes('"a"'), false);

  const two = scrubPlayer(playing({ a: ["c"], b: ["d"] }), "a", "tomb", NOW);
  assert.ok(two);
  assert.equal(two.status, "done");
  assert.equal(two.players[0].name, DELETED_NAME);

  assert.equal(scrubPlayer(s, "b", "tomb2", NOW) !== null, true);
  const lastHuman = scrubPlayer(two, "b", "tomb2", NOW);
  assert.equal(lastHuman, null);

  const waiting = joinMatch(newMatch({ id: ID, creator: "a", name: "Ana", langs: ["en", "es"], seats: 3, now: NOW, code: "ABC234", random: first }), "b", "Bo", NOW);
  assert.ok(waiting.ok);
  const left = scrubPlayer(waiting.match, "b", "tomb", NOW);
  assert.ok(left);
  assert.deepEqual(left.player_ids, ["a"]);
  assert.equal(left.status, "waiting");
  const host = scrubPlayer(waiting.match, "a", "tomb", NOW);
  assert.ok(host);
  assert.equal(host.status, "done");
});

test("erase deletes solo matches, scrubs shared ones and leaves others alone", async () => {
  const solo = { ...newMatch({ id: "m-solo", creator: "a", name: "Ana", langs: ["en", "es"], seats: 2, now: NOW, code: "SOLO22", random: first }) };
  const shared = { ...playing({ a: ["c"], b: ["d"] }), id: "m-shared", code: "SHAR22" };
  const other = { ...playing({ x: ["c"], y: ["d"] }, { player_ids: ["x", "y"] }), id: "m-other", code: "OTHR22" };
  const { db, tables } = fakeDb({ polyboard_matches: [solo, shared, other] as unknown as Row[] });
  const r = await erasePolyboardUser(db as never, "a", NOW, () => "tomb");
  assert.deepEqual(r, { failed: false });
  const ids = tables.polyboard_matches.map((m) => m.id);
  assert.deepEqual(ids, ["m-shared", "m-other"]);
  const kept = tables.polyboard_matches[0] as unknown as MatchRow;
  assert.deepEqual(kept.player_ids, ["tomb", "b"]);
  assert.equal(kept.players[0].name, DELETED_NAME);
  assert.equal(kept.version, 2);
  assert.equal(JSON.stringify([kept.player_ids, kept.players, kept.moves, Object.keys(kept.racks), kept.creator_id]).includes('"a"'), false);
  assert.deepEqual((tables.polyboard_matches[1] as unknown as MatchRow).player_ids, ["x", "y"]);
});

test("routes: unsupported languages, rate limits, gibberish and blocked players are refused", async () => {
  const create = await import("../src/app/api/academy/polyboard/create/route");
  const move = await import("../src/app/api/academy/polyboard/move/route");
  const join = await import("../src/app/api/academy/polyboard/join/route");
  setup([]);
  assert.equal((await create.POST(post("create", "a", { langs: ["en", "ja"], displayName: "Ana" }))).status, 400);

  const m = playing({ a: ["x", "q", "c", "a", "t"], b: ["o"] });
  setup([m as unknown as Row]);
  const bad = await move.POST(post("move", "a", { matchId: ID, tiles: [{ cell: 60, letter: "x" }, { cell: 61, letter: "q" }], words: [{ word: "xq", lang: "en" }] }));
  assert.equal(bad.status, 409);
  assert.equal(((await bad.json()) as { error: string }).error, "unknown_word");

  const g = groups as unknown as Record<string, unknown>;
  const real = g.service as () => Record<string, unknown>;
  g.service = () => ({ ...real(), rpc: async () => ({ data: false, error: null }) });
  assert.equal((await move.POST(post("move", "a", { matchId: ID, tiles: [{ cell: 60, letter: "c" }, { cell: 61, letter: "a" }], words: [{ word: "ca", lang: "en" }] }))).status, 429);

  const open = newMatch({ id: ID, creator: "a", name: "Ana", langs: ["en", "es"], seats: 3, now: NOW, code: "ABC234", random: first });
  const tables = setup([{ ...open, player_ids: ["a", "b"], players: [...open.players, { id: "b", name: "Bo", score: 0, resigned: false, used: [] }] } as unknown as Row]);
  g.blocksTouching = async () => [{ blocker_id: "b", target_user_id: "c" }];
  assert.equal((await join.POST(post("join", "c", { code: "ABC234", displayName: "Cy" }))).status, 404);
  assert.deepEqual((tables.polyboard_matches[0] as unknown as MatchRow).player_ids, ["a", "b"]);
});

test("the app offers exactly the languages the server has word lists for", () => {
  const fs = require("node:fs") as typeof import("node:fs");
  const swift = fs.readFileSync("apple/BucketKit/Sources/BucketKit/Play/PolyboardMatch.swift", "utf8");
  const declared = /serverLangs: Set<String> = \[([^\]]*)\]/.exec(swift)?.[1].match(/[a-z]+/g)?.sort();
  const shipped = fs.readdirSync("src/lib/academy/polyboard-words").map((f) => f.split(".")[0]).sort();
  assert.deepEqual(declared, shipped);
});

test("a list too thin to judge accepts any well-formed word, a full list still rejects gibberish", () => {
  assert.equal(thinList("vi"), true);
  assert.ok((wordSet("vi")?.size ?? 0) < THIN_LIST);
  assert.equal(knownWord("xq", "vi"), true);
  assert.equal(knownWord("x", "vi"), false);
  for (const l of ["en", "es", "fr", "de", "it", "pt"]) assert.equal(thinList(l), false, l);
  assert.equal(knownWord("qzxw", "es"), false);
});

test("erase retries when another write bumps the version first", async () => {
  const shared = { ...playing({ a: ["c"], b: ["d"] }), id: "m-race", code: "RACE22" };
  const { db, tables } = fakeDb({ polyboard_matches: [shared] as unknown as Row[] });
  let raced = false;
  const racing = {
    ...db,
    from: (t: string) => {
      const q = db.from(t);
      return {
        ...q,
        update: (p: Row) => {
          if (!raced) {
            raced = true;
            (tables.polyboard_matches[0] as Row).version = 7;
          }
          return (q.update as (p: Row) => unknown)(p);
        },
      };
    },
  };
  const r = await erasePolyboardUser(racing as never, "a", NOW, () => "tomb");
  assert.deepEqual(r, { failed: false });
  const kept = tables.polyboard_matches[0] as unknown as MatchRow;
  assert.equal(kept.version, 8);
  assert.deepEqual(kept.player_ids, ["tomb", "b"]);
});
