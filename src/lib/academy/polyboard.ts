import { generateLobbyCode, normalizeLobbyCode } from "@bucket-foundation/academy-shared/src/lib/academy/lobbies";

export const MATCH_SIZE = 11;
export const RACK_SIZE = 7;
export const BINGO_BONUS = 20;
export const MIN_SEATS = 2;
export const MAX_SEATS = 4;
export const MIN_LANGS = 2;
export const MAX_LANGS = 4;
export const MAX_ACTIVE_MATCHES = 20;
export const DONE_SHOWN_MS = 14 * 86_400_000;
export const MOVE_PER_MINUTE = 30;
export const DELETED_NAME = "Deleted player";

export type MatchStatus = "waiting" | "playing" | "done";
export type Premium = "none" | "dl" | "tl" | "dw" | "tw";

export interface MatchPlayer {
  id: string;
  name: string;
  score: number;
  resigned: boolean;
  used: string[];
  deleted?: boolean;
}

export interface MoveWord {
  word: string;
  lang: string;
  score: number;
  fresh: boolean;
}

export interface MoveLog {
  by: string;
  kind: "play" | "pass" | "swap" | "resign";
  cells: number[];
  words: MoveWord[];
  score: number;
  at: string;
}

export interface MatchRow {
  id: string;
  code: string;
  creator_id: string;
  langs: string[];
  size: number;
  seats: number;
  player_ids: string[];
  players: MatchPlayer[];
  board: Record<string, string>;
  bag: string[];
  racks: Record<string, string[]>;
  turn: number;
  passes: number;
  status: MatchStatus;
  moves: MoveLog[];
  version: number;
  created_at: string;
  updated_at: string;
}

export interface MatchView {
  id: string;
  code: string;
  langs: string[];
  size: number;
  seats: number;
  status: MatchStatus;
  me: string;
  turn: string | null;
  players: { id: string; name: string; score: number; resigned: boolean; tiles: number; used: string[] }[];
  board: Record<string, string>;
  rack: string[];
  bagCount: number;
  moves: MoveLog[];
  version: number;
  updatedAt: string;
}

export type Placement = Map<number, string>;
export type Claim = { word: string; lang: string };
export type Random = (n: number) => number;
export type WordCheck = (word: string, lang: string) => boolean;
export type Applied = { ok: true; match: MatchRow; scored: number } | { ok: false; error: string };

const LETTER_COUNTS: Record<string, number> = {
  a: 9, b: 2, c: 2, d: 4, e: 12, f: 2, g: 3, h: 2, i: 9, j: 1, k: 1, l: 4, m: 2,
  n: 6, o: 8, p: 2, q: 1, r: 6, s: 4, t: 6, u: 4, v: 2, w: 2, x: 1, y: 2, z: 1,
};

const VALUES: Record<string, number> = (() => {
  const v: Record<string, number> = {};
  for (const c of "eaionrstlu") v[c] = 1;
  for (const c of "dgcmp") v[c] = 2;
  for (const c of "bfhv") v[c] = 3;
  for (const c of "ywk") v[c] = 4;
  for (const c of "jx") v[c] = 8;
  for (const c of "qz") v[c] = 10;
  return v;
})();

export function letterValue(letter: string): number {
  return VALUES[letter] ?? 1;
}

export const cryptoRandom: Random = (n) => {
  const buf = new Uint32Array(1);
  crypto.getRandomValues(buf);
  return buf[0] % n;
};

export function shuffle<T>(items: readonly T[], random: Random = cryptoRandom): T[] {
  const out = items.slice();
  for (let i = out.length - 1; i > 0; i--) {
    const j = random(i + 1);
    [out[i], out[j]] = [out[j], out[i]];
  }
  return out;
}

export function fullBag(): string[] {
  const out: string[] = [];
  for (const [letter, n] of Object.entries(LETTER_COUNTS)) for (let i = 0; i < n; i++) out.push(letter);
  return out;
}

export function premium(cell: number, size: number): Premium {
  const r = Math.floor(cell / size), c = cell % size, m = size - 1;
  if ((r === 0 || r === m) && (c === 0 || c === m)) return "tw";
  if ((r === 1 || r === m - 1) && (c === 1 || c === m - 1)) return "dw";
  if ((r === 2 || r === m - 2) && (c === 2 || c === m - 2)) return "tl";
  if (((r === 0 || r === m) && c === Math.floor(m / 2)) || ((c === 0 || c === m) && r === Math.floor(m / 2))) return "dl";
  return "none";
}

export function center(size: number): number {
  const mid = Math.floor(size / 2);
  return mid * size + mid;
}

export function normalizeLangs(input: unknown): string[] | null {
  if (!Array.isArray(input)) return null;
  const out: string[] = [];
  for (const raw of input) {
    if (typeof raw !== "string") return null;
    const code = raw.trim().toLowerCase();
    if (!/^[a-z]{2,3}$/.test(code)) return null;
    if (!out.includes(code)) out.push(code);
  }
  return out.length >= MIN_LANGS && out.length <= MAX_LANGS ? out : null;
}

export function normalizeSeats(input: unknown): number | null {
  if (input === undefined) return MIN_SEATS;
  return typeof input === "number" && Number.isInteger(input) && input >= MIN_SEATS && input <= MAX_SEATS ? input : null;
}

export function normalizeLetters(input: unknown): string[] | null {
  if (!Array.isArray(input) || input.length > RACK_SIZE) return null;
  const out: string[] = [];
  for (const l of input) {
    if (typeof l !== "string" || !/^[a-z]$/.test(l)) return null;
    out.push(l);
  }
  return out;
}

export function normalizePlacement(input: unknown, size: number): Placement | null {
  if (!Array.isArray(input) || input.length === 0 || input.length > RACK_SIZE) return null;
  const out: Placement = new Map();
  for (const p of input) {
    if (!p || typeof p !== "object") return null;
    const { cell, letter } = p as { cell?: unknown; letter?: unknown };
    if (typeof cell !== "number" || !Number.isInteger(cell) || cell < 0 || cell >= size * size) return null;
    if (typeof letter !== "string" || !/^[a-z]$/.test(letter)) return null;
    if (out.has(cell)) return null;
    out.set(cell, letter);
  }
  return out;
}

export function normalizeClaims(input: unknown): Claim[] | null {
  if (!Array.isArray(input) || input.length === 0 || input.length > RACK_SIZE + 1) return null;
  const out: Claim[] = [];
  for (const c of input) {
    if (!c || typeof c !== "object") return null;
    const { word, lang } = c as { word?: unknown; lang?: unknown };
    if (typeof word !== "string" || !/^[a-z]{2,15}$/.test(word) || typeof lang !== "string") return null;
    out.push({ word, lang });
  }
  return out;
}

export function takeFromRack(rack: readonly string[], letters: readonly string[]): string[] | null {
  const left = rack.slice();
  for (const l of letters) {
    const i = left.indexOf(l);
    if (i < 0) return null;
    left.splice(i, 1);
  }
  return left;
}

function runThrough(board: Map<number, string>, cell: number, horizontal: boolean, size: number): number[] {
  const step = horizontal ? 1 : size;
  const r = Math.floor(cell / size), c = cell % size;
  const inLine = (i: number) => i >= 0 && i < size * size && (horizontal ? Math.floor(i / size) === r : i % size === c);
  let lo = cell, hi = cell;
  while (inLine(lo - step) && board.has(lo - step)) lo -= step;
  while (inLine(hi + step) && board.has(hi + step)) hi += step;
  const out: number[] = [];
  for (let i = lo; i <= hi; i += step) out.push(i);
  return out;
}

function neighbors(cell: number, size: number): number[] {
  const r = Math.floor(cell / size), c = cell % size;
  return [[r - 1, c], [r + 1, c], [r, c - 1], [r, c + 1]].filter(([a, b]) => a >= 0 && a < size && b >= 0 && b < size).map(([a, b]) => a * size + b);
}

export function boardMap(board: Record<string, string>): Map<number, string> {
  return new Map(Object.entries(board).map(([k, v]) => [Number(k), v]));
}

export type Geometry = { ok: true; runs: number[][] } | { ok: false; error: "taken" | "line" | "gap" | "alone" | "center" | "short" };

export function playGeometry(board: Map<number, string>, placed: Placement, size: number): Geometry {
  const cells = Array.from(placed.keys()).sort((a, b) => a - b);
  if (cells.some((c) => board.has(c))) return { ok: false, error: "taken" };
  const rows = new Set(cells.map((c) => Math.floor(c / size))), cols = new Set(cells.map((c) => c % size));
  if (rows.size !== 1 && cols.size !== 1) return { ok: false, error: "line" };
  const merged = new Map(board);
  placed.forEach((l, c) => merged.set(c, l));
  const horizontal = cells.length > 1 ? rows.size === 1 : runThrough(merged, cells[0], true, size).length > 1 || runThrough(merged, cells[0], false, size).length === 1;
  const main = runThrough(merged, cells[0], horizontal, size);
  if (!cells.every((c) => main.includes(c))) return { ok: false, error: "gap" };
  if (board.size === 0) {
    if (!cells.includes(center(size))) return { ok: false, error: "center" };
  } else if (!cells.some((c) => neighbors(c, size).some((n) => board.has(n)))) {
    return { ok: false, error: "alone" };
  }
  if (main.length < 2) return { ok: false, error: "short" };
  const runs = [main];
  for (const c of cells) {
    const cross = runThrough(merged, c, !horizontal, size);
    if (cross.length > 1) runs.push(cross);
  }
  return { ok: true, runs };
}

function runScore(cells: number[], merged: Map<number, string>, placed: Placement, size: number, fresh: boolean): number {
  let sum = 0, mult = 1;
  for (const c of cells) {
    const v = letterValue(merged.get(c) ?? "");
    if (!placed.has(c)) {
      sum += v;
      continue;
    }
    const p = premium(c, size);
    if (p === "dl") sum += v * 2;
    else if (p === "tl") sum += v * 3;
    else {
      sum += v;
      if (p === "dw") mult *= 2;
      if (p === "tw") mult *= 3;
    }
  }
  return sum * mult * (fresh ? 2 : 1);
}

export type Scored = { ok: true; words: MoveWord[]; score: number; used: string[] } | { ok: false; error: "words" | "lang" | "unknown_word" };

export function scorePlay(board: Map<number, string>, placed: Placement, runs: number[][], claims: readonly Claim[], used: readonly string[], langs: readonly string[], size: number, known: WordCheck): Scored {
  if (claims.length !== runs.length) return { ok: false, error: "words" };
  const merged = new Map(board);
  placed.forEach((l, c) => merged.set(c, l));
  const seen = new Set(used);
  const words: MoveWord[] = [];
  for (let i = 0; i < runs.length; i++) {
    const word = runs[i].map((c) => merged.get(c)).join("");
    if (claims[i].word !== word) return { ok: false, error: "words" };
    if (!langs.includes(claims[i].lang)) return { ok: false, error: "lang" };
    if (!known(word, claims[i].lang)) return { ok: false, error: "unknown_word" };
    const fresh = !seen.has(claims[i].lang);
    seen.add(claims[i].lang);
    words.push({ word, lang: claims[i].lang, score: runScore(runs[i], merged, placed, size, fresh), fresh });
  }
  const bingo = placed.size === RACK_SIZE ? BINGO_BONUS : 0;
  return { ok: true, words, score: words.reduce((s, w) => s + w.score, 0) + bingo, used: Array.from(seen) };
}

function clone(m: MatchRow): MatchRow {
  return {
    ...m,
    langs: m.langs.slice(),
    player_ids: m.player_ids.slice(),
    players: m.players.map((p) => ({ ...p, used: p.used.slice() })),
    board: { ...m.board },
    bag: m.bag.slice(),
    racks: Object.fromEntries(Object.entries(m.racks).map(([k, v]) => [k, v.slice()])),
    moves: m.moves.slice(),
  };
}

function active(m: MatchRow): MatchPlayer[] {
  return m.players.filter((p) => !p.resigned);
}

function draw(m: MatchRow, uid: string): void {
  const rack = m.racks[uid] ?? [];
  const n = Math.max(0, Math.min(RACK_SIZE - rack.length, m.bag.length));
  m.racks[uid] = rack.concat(m.bag.slice(0, n));
  m.bag = m.bag.slice(n);
}

function advance(m: MatchRow): void {
  if (active(m).length === 0) return;
  let i = m.turn;
  do i = (i + 1) % m.players.length;
  while (m.players[i].resigned);
  m.turn = i;
}

function finish(m: MatchRow, closer: string | null): void {
  m.status = "done";
  if (!closer) return;
  let bonus = 0;
  for (const p of m.players) {
    if (p.id === closer || p.resigned) continue;
    const left = (m.racks[p.id] ?? []).reduce((s, l) => s + letterValue(l), 0);
    p.score = Math.max(0, p.score - left);
    bonus += left;
  }
  const c = m.players.find((p) => p.id === closer);
  if (c) c.score += bonus;
}

function settle(m: MatchRow, mover: string): void {
  const live = active(m);
  if (live.length < 2) return finish(m, null);
  if (m.bag.length === 0 && (m.racks[mover] ?? []).length === 0) return finish(m, mover);
  if (m.passes >= live.length * 2) return finish(m, null);
  advance(m);
}

export function turnOf(m: MatchRow): string | null {
  return m.status === "playing" ? m.players[m.turn]?.id ?? null : null;
}

function guard(m: MatchRow, uid: string): string | null {
  if (!m.player_ids.includes(uid)) return "not_member";
  if (m.status !== "playing") return "not_playing";
  if (turnOf(m) !== uid) return "not_your_turn";
  return null;
}

export function newMatch(input: { id: string; creator: string; name: string; langs: string[]; seats: number; now: string; code?: string; random?: Random }): MatchRow {
  return {
    id: input.id,
    code: input.code ?? generateLobbyCode(),
    creator_id: input.creator,
    langs: input.langs,
    size: MATCH_SIZE,
    seats: input.seats,
    player_ids: [input.creator],
    players: [{ id: input.creator, name: input.name, score: 0, resigned: false, used: [] }],
    board: {},
    bag: shuffle(fullBag(), input.random),
    racks: {},
    turn: 0,
    passes: 0,
    status: "waiting",
    moves: [],
    version: 1,
    created_at: input.now,
    updated_at: input.now,
  };
}

export function startMatch(m: MatchRow, uid: string, now: string): Applied {
  if (m.status !== "waiting") return { ok: false, error: "match_started" };
  if (m.creator_id !== uid) return { ok: false, error: "not_creator" };
  if (m.players.length < MIN_SEATS) return { ok: false, error: "need_players" };
  const next = clone(m);
  next.status = "playing";
  next.turn = 0;
  for (const p of next.players) draw(next, p.id);
  next.updated_at = now;
  return { ok: true, match: next, scored: 0 };
}

export function joinMatch(m: MatchRow, uid: string, name: string, now: string): Applied {
  if (m.player_ids.includes(uid)) return { ok: true, match: m, scored: 0 };
  if (m.status !== "waiting") return { ok: false, error: "match_started" };
  if (m.players.length >= m.seats) return { ok: false, error: "match_full" };
  const next = clone(m);
  next.player_ids.push(uid);
  next.players.push({ id: uid, name, score: 0, resigned: false, used: [] });
  next.updated_at = now;
  if (next.players.length === next.seats) return startMatch(next, next.creator_id, now);
  return { ok: true, match: next, scored: 0 };
}

export function playMove(m: MatchRow, uid: string, placed: Placement, claims: readonly Claim[], now: string, known: WordCheck): Applied {
  const bad = guard(m, uid);
  if (bad) return { ok: false, error: bad };
  const left = takeFromRack(m.racks[uid] ?? [], Array.from(placed.values()));
  if (!left) return { ok: false, error: "not_in_rack" };
  const board = boardMap(m.board);
  const geo = playGeometry(board, placed, m.size);
  if (!geo.ok) return { ok: false, error: geo.error };
  const player = m.players[m.turn];
  const scored = scorePlay(board, placed, geo.runs, claims, player.used, m.langs, m.size, known);
  if (!scored.ok) return { ok: false, error: scored.error };
  const next = clone(m);
  placed.forEach((l, c) => (next.board[String(c)] = l));
  next.racks[uid] = left;
  const me = next.players[next.turn];
  me.score += scored.score;
  me.used = scored.used;
  next.passes = 0;
  next.moves.push({ by: uid, kind: "play", cells: Array.from(placed.keys()).sort((a, b) => a - b), words: scored.words, score: scored.score, at: now });
  draw(next, uid);
  settle(next, uid);
  next.updated_at = now;
  return { ok: true, match: next, scored: scored.score };
}

export function passMove(m: MatchRow, uid: string, now: string): Applied {
  const bad = guard(m, uid);
  if (bad) return { ok: false, error: bad };
  const next = clone(m);
  next.passes += 1;
  next.moves.push({ by: uid, kind: "pass", cells: [], words: [], score: 0, at: now });
  settle(next, uid);
  next.updated_at = now;
  return { ok: true, match: next, scored: 0 };
}

export function swapMove(m: MatchRow, uid: string, letters: readonly string[], now: string, random: Random = cryptoRandom): Applied {
  const bad = guard(m, uid);
  if (bad) return { ok: false, error: bad };
  const rack = m.racks[uid] ?? [];
  const give = letters.length ? letters : rack;
  if (give.length === 0) return { ok: false, error: "bad_request" };
  if (m.bag.length < give.length) return { ok: false, error: "bag_low" };
  const left = takeFromRack(rack, give);
  if (!left) return { ok: false, error: "not_in_rack" };
  const next = clone(m);
  next.racks[uid] = left;
  draw(next, uid);
  next.bag = shuffle(next.bag.concat(give), random);
  next.passes += 1;
  next.moves.push({ by: uid, kind: "swap", cells: [], words: [], score: 0, at: now });
  settle(next, uid);
  next.updated_at = now;
  return { ok: true, match: next, scored: 0 };
}

export function resignMatch(m: MatchRow, uid: string, now: string): Applied {
  if (!m.player_ids.includes(uid)) return { ok: false, error: "not_member" };
  if (m.status === "done") return { ok: false, error: "not_playing" };
  const next = clone(m);
  const i = next.players.findIndex((p) => p.id === uid);
  if (next.status === "waiting") {
    if (uid === next.creator_id) {
      next.status = "done";
    } else {
      next.players.splice(i, 1);
      next.player_ids = next.player_ids.filter((id) => id !== uid);
    }
    next.updated_at = now;
    return { ok: true, match: next, scored: 0 };
  }
  const wasTurn = next.turn === i;
  next.players[i].resigned = true;
  next.bag = shuffle(next.bag.concat(next.racks[uid] ?? []));
  next.racks[uid] = [];
  next.moves.push({ by: uid, kind: "resign", cells: [], words: [], score: 0, at: now });
  if (active(next).length < 2) finish(next, null);
  else if (wasTurn) advance(next);
  next.updated_at = now;
  return { ok: true, match: next, scored: 0 };
}

export function matchView(m: MatchRow, uid: string): MatchView {
  return {
    id: m.id,
    code: m.code,
    langs: m.langs,
    size: m.size,
    seats: m.seats,
    status: m.status,
    me: uid,
    turn: turnOf(m),
    players: m.players.map((p) => ({ id: p.id, name: p.name, score: p.score, resigned: p.resigned, tiles: (m.racks[p.id] ?? []).length, used: p.used })),
    board: m.board,
    rack: m.racks[uid] ?? [],
    bagCount: m.bag.length,
    moves: m.moves,
    version: m.version,
    updatedAt: m.updated_at,
  };
}

export function sortViews(views: MatchView[]): MatchView[] {
  const rank = (v: MatchView) => (v.status === "playing" && v.turn === v.me ? 0 : v.status === "playing" ? 1 : v.status === "waiting" ? 2 : 3);
  return views.slice().sort((a, b) => rank(a) - rank(b) || b.updatedAt.localeCompare(a.updatedAt));
}

export function matchCode(input: unknown): string | null {
  return normalizeLobbyCode(input);
}

export function turnPushText(fromName: string): string {
  return `${fromName} played. Your turn in Polyboard.`;
}

export function joinPushText(name: string, started: boolean): string {
  return started ? `${name} joined. Your Polyboard match has started.` : `${name} joined your Polyboard match.`;
}

export function scrubPlayer(m: MatchRow, uid: string, tomb: string, now: string): MatchRow | null {
  if (!m.player_ids.includes(uid)) return m;
  if (!m.players.some((p) => p.id !== uid && !p.deleted)) return null;
  let next = clone(m);
  if (next.status !== "done") {
    const r = resignMatch(next, uid, now);
    if (r.ok) next = r.match;
  }
  const swap = (id: string) => (id === uid ? tomb : id);
  next.player_ids = next.player_ids.map(swap);
  next.creator_id = swap(next.creator_id);
  next.players = next.players.map((p) => (p.id === uid ? { ...p, id: tomb, name: DELETED_NAME, resigned: true, deleted: true } : p));
  next.moves = next.moves.map((mv) => (mv.by === uid ? { ...mv, by: tomb } : mv));
  if (uid in next.racks) {
    next.racks[tomb] = next.racks[uid];
    delete next.racks[uid];
  }
  if (next.status === "waiting" && next.creator_id === tomb) next.status = "done";
  next.updated_at = now;
  return next;
}
