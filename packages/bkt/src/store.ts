import { Database } from "bun:sqlite";
import { mkdirSync } from "node:fs";
import { dirname } from "node:path";
import { randomUUID } from "node:crypto";
import { open, seal } from "./crypto";
import { ADAPTIVE, grade as engineGrade, normalizeState, updateProficiency, type Depth, type EncEdge, type EngineState } from "@bucket-foundation/academy-shared/src/lib/academy/engine";
import { contentItemIds, deckOf, LEGACY_DECKS, type Card, type Item, type Rating } from "./grade";

import { cardKey } from "../../../src/lib/research-os/work-quiz/fact";
import type { Form } from "../../../src/lib/research-os/work-quiz/space";

export { deckOf, LEGACY_DECKS };

export const SCHEMA_VERSION = 14;

export const SYNC_TABLES = ["attempts"] as const;

export const LOCAL_ONLY_TABLES = ["advisor_review", "advisor_rows", "prime_directions", "people_forget", "work_quiz_source", "work_quiz_attempts", "notes", "history_snapshot", "daily_quiz", "work_quiz_cards", "work_quiz_coverage", "ros_nodes", "ros_edges", "ros_items", "ros_state", "ros_profile", "work_quiz_languages", "ros_productions"] as const;

const deckCase = `case branch ${Object.entries(LEGACY_DECKS)
  .map(([b, d]) => `when '${b}' then '${d}'`)
  .join(" ")} else branch end`;

const toProf = (p: { theta?: number; n?: number }) => ({ theta: p.theta ?? 0, n: p.n ?? 0 });

type Migration = string | ((db: Database) => void);

export function migrateLearn(db: Database) {
  db.run(`create table learn_cards (deck text not null, card_id text not null, state text not null, due integer, updated_at integer not null,
      primary key (deck, card_id));
    create index learn_cards_due on learn_cards(due);
    create table learn_prof (deck text not null, card_id text not null, theta real not null, n integer not null, primary key (deck, card_id));
    create table learn_settings (deck text primary key, data text not null, updated_at integer not null);
    create table learn_stats (deck text primary key, data text not null, updated_at integer not null);
    alter table items add column deck text;`);
  db.run(`update items set deck = ${deckCase}`);
  type Row = { deck: string; atom_id: string; state: string; updated_at: number };
  const rows = db.query<Row, []>("select i.deck, i.atom_id, c.state, c.updated_at from cards c join items i on i.id = c.item_id order by c.item_id").all();
  const best = new Map<string, { row: Row; card: Card }>();
  for (const row of rows) {
    const card = JSON.parse(row.state) as Card;
    const k = JSON.stringify([row.deck, row.atom_id]);
    const prev = best.get(k);
    if (!prev || (card.lastReview ?? 0) > (prev.card.lastReview ?? 0)) best.set(k, { row, card });
  }
  const insCard = db.query("insert into learn_cards (deck, card_id, state, due, updated_at) values (?, ?, ?, ?, ?)");
  for (const { row, card } of best.values()) insCard.run(row.deck, row.atom_id, JSON.stringify(card), card.due ?? null, row.updated_at);
  const attempts = db
    .query<{ deck: string; atom_id: string; level: string; rating: number }, []>(
      "select i.deck, i.atom_id, i.level, a.rating from attempts a join items i on i.id = a.item_id order by a.at, a.id",
    )
    .all();
  const prof = new Map<string, { deck: string; id: string; p: { theta: number; n: number } }>();
  for (const a of attempts) {
    const k = JSON.stringify([a.deck, a.atom_id]);
    const score = ADAPTIVE.PROF_RATING_SCORE[a.rating] ?? (a.rating > 1 ? 1 : 0);
    prof.set(k, { deck: a.deck, id: a.atom_id, p: toProf(updateProficiency(prof.get(k)?.p, a.level, score)) });
  }
  const insProf = db.query("insert into learn_prof (deck, card_id, theta, n) values (?, ?, ?, ?)");
  for (const { deck, id, p } of prof.values()) insProf.run(deck, id, p.theta, p.n);
  db.run("drop index cards_due; drop table cards;");
}

export function migrateItemIds(db: Database) {
  const cols = db.query<{ name: string }, []>("pragma table_info(items)").all();
  if (!cols.some((c) => c.name === "retired")) db.run("alter table items add column retired integer not null default 0");
  type Row = { id: string; atom_id: string; branch: string; deck: string; title: string; level: string; prompt: string; answer: string; pack_version: string };
  const rows = db.query<Row, []>("select id, atom_id, branch, deck, title, level, prompt, answer, pack_version from items order by id").all();
  const alias = new Map<string, string>();
  const insert = db.query(
    "insert into items (id, atom_id, branch, deck, title, level, prompt, answer, pack_version) values (?, ?, ?, ?, ?, ?, ?, ?, ?) on conflict(id) do nothing",
  );
  const nextIds = contentItemIds(rows.map((r) => ({ branch: r.deck, atomId: r.atom_id, prompt: r.prompt, answer: r.answer })));
  for (const [n, r] of rows.entries()) {
    const next = nextIds[n];
    if (next === r.id) continue;
    alias.set(r.id, next);
    insert.run(next, r.atom_id, r.branch, r.deck, r.title, r.level, r.prompt, r.answer, r.pack_version);
  }
  const move = db.query("update attempts set item_id = ? where item_id = ?");
  const drop = db.query("delete from items where id = ?");
  for (const [from, to] of alias) {
    move.run(to, from);
    drop.run(from);
  }
}

export const MIGRATIONS: Migration[] = [
  `create table meta (k text primary key, v text not null);
   create table device (id text primary key, public_key text not null, created_at integer not null);
   create table items (id text primary key, atom_id text not null, branch text not null, title text not null,
     level text not null, prompt text not null, answer text not null, pack_version text not null);
   create table cards (item_id text primary key references items(id), state text not null, updated_at integer not null, due integer);
   create index cards_due on cards(due);
   create table attempts (id text primary key, item_id text not null references items(id), mode text not null,
     response_enc text, correct integer not null, rating integer not null, elapsed_ms integer not null, at integer not null);
   create index attempts_item on attempts(item_id, at);
   create table outbox (id text primary key, kind text not null, ref_id text not null, payload_enc text not null,
     created_at integer not null, sent_at integer);`,
  `create table hai_probe (id text primary key, bank_version text not null, seed text not null, started_at integer not null,
     completed_at integer, due_at integer, retest_completed_at integer);
   create table hai_answer (id text primary key, probe_id text not null references hai_probe(id) on delete cascade, pair_id text not null,
     item_id text not null, condition text not null check (condition in ('solo', 'pair')), phase text not null check (phase in ('t0', 'retest')),
     response_enc text, correct integer not null, accepted_ai integer, elapsed_ms integer not null, at integer not null,
     unique (probe_id, item_id, phase));
   create index hai_answer_item on hai_answer(item_id);`,
  migrateLearn,
  `create table advisor_review (id integer primary key check (id = 1), key text not null, meta text not null, imported_at integer not null);
   create table advisor_rows (rank integer primary key, person_mark text not null, data text not null);
   create index advisor_rows_mark on advisor_rows(person_mark);
   create table prime_directions (corpus text primary key, data text not null, imported_at integer not null);
   create table people_forget (mark text primary key, at integer not null);`,
  `create table work_quiz_source (id integer primary key check (id = 1), beads text, repo text, updated_at integer not null);
   create table work_quiz_attempts (id text primary key, question_id text not null, type text not null, correct integer not null,
     rating integer not null, elapsed_ms integer not null, at integer not null);`,
  `create table notes (id text primary key, doc text not null, pinned integer not null default 0, created_at integer not null, updated_at integer not null);
   create index notes_updated on notes(updated_at);`,
  `create table history_snapshot (id integer primary key check (id = 1), doc text not null, imported_at integer not null);`,
  `create table daily_quiz (day text primary key, body text not null, created_at integer not null);
   alter table work_quiz_attempts add column log10_distance real;
   create unique index work_quiz_attempts_daily on work_quiz_attempts(question_id) where substr(question_id, 1, 6) = 'daily:';`,
  `create table work_quiz_cards (card_key text primary key, fact_id text not null, form text not null, state text not null, due integer,
     updated_at integer not null);
   create index work_quiz_cards_due on work_quiz_cards(due);`,
  `create table work_quiz_coverage (cell text not null, fact_id text not null, picks integer not null default 0, misses integer not null default 0,
     last_day text not null, primary key (cell, fact_id));
   alter table work_quiz_cards add column question text;`,
  `create table ros_nodes (id text primary key, slug text not null unique, title text not null, kind text not null, tier integer not null,
     branch text not null, summary text, frontier_flag text, provenance text not null);
   create index ros_nodes_branch on ros_nodes(branch);
   create table ros_edges (id text primary key, from_id text not null, to_id text not null, kind text not null);
   create index ros_edges_from on ros_edges(from_id);
   create index ros_edges_to on ros_edges(to_id);
   create table ros_items (id text primary key, node_id text not null, kind text not null, ordinal integer not null, body text not null);
   create index ros_items_node on ros_items(node_id);
   create table ros_state (node_id text primary key, stage text not null, confidence real, evidence text not null default '[]', updated_at integer not null);
   create table ros_profile (id integer primary key check (id = 1), role text, birth_year_bucket text, game text, updated_at integer not null);`,
  `create table if not exists work_quiz_languages (code text primary key check (length(code) between 2 and 3), added_at integer not null);`,
  migrateItemIds,
  `create table ros_productions (id text primary key, kind text not null, status text not null, claim text, target_node_id text not null,
     related_node_id text, sources text not null default '[]', created_at integer not null, updated_at integer not null);`,
];

export interface AttemptInput {
  itemId: string;
  mode: "quiz" | "review";
  response: string | null;
  correct: boolean;
  rating: Rating;
  elapsedMs: number;
  at: number;
}

export interface Attempt extends AttemptInput {
  id: string;
}

export const WAL_CHECKPOINT_PAGES = 256;
export const WAL_LIMIT_BYTES = 4 * 1024 * 1024;
export const CACHE_KIB = 8192;

export class Store {
  readonly db: Database;

  constructor(path: string, private key: Buffer) {
    if (path !== ":memory:") mkdirSync(dirname(path), { recursive: true, mode: 0o700 });
    this.db = new Database(path, { create: true, strict: true });
    this.db.run("pragma busy_timeout = 5000");
    this.db.run("pragma journal_mode = wal");
    this.db.run("pragma foreign_keys = on");
    this.db.run("pragma secure_delete = on");
    this.db.run(`pragma wal_autocheckpoint = ${WAL_CHECKPOINT_PAGES}`);
    this.db.run(`pragma journal_size_limit = ${WAL_LIMIT_BYTES}`);
    this.db.run(`pragma cache_size = -${CACHE_KIB}`);
    this.migrate();
    this.checkKey();
  }

  putWorkQuizCard(factId: string, form: Form, state: string, due: number | null, at: number): string {
    const key = cardKey(factId, form);
    this.db
      .query(
        `insert into work_quiz_cards (card_key, fact_id, form, state, due, updated_at) values (?, ?, ?, ?, ?, ?)
         on conflict (card_key) do update set state = excluded.state, due = excluded.due, updated_at = excluded.updated_at`,
      )
      .run(key, factId, form, state, due, at);
    return key;
  }

  private migrate() {
    const current = this.db.query<{ user_version: number }, []>("pragma user_version").get()!.user_version;
    for (let v = current; v < MIGRATIONS.length; v++) {
      this.db.transaction(() => {
        const m = MIGRATIONS[v];
        if (typeof m === "string") this.db.run(m);
        else m(this.db);
        this.db.run(`pragma user_version = ${v + 1}`);
      })();
    }
  }

  private checkKey() {
    const row = this.db.query<{ v: string }, [string]>("select v from meta where k = ?").get("key_check");
    if (!row) {
      this.db.query("insert into meta (k, v) values (?, ?)").run("key_check", seal(this.key, "bkt", "key_check"));
      return;
    }
    try {
      open(this.key, row.v, "key_check");
    } catch {
      throw new Error("data key does not match this database");
    }
  }

  journalMode(): string {
    return this.db.query<{ journal_mode: string }, []>("pragma journal_mode").get()!.journal_mode;
  }

  meta(k: string): string | null {
    return this.db.query<{ v: string }, [string]>("select v from meta where k = ?").get(k)?.v ?? null;
  }

  setMeta(k: string, v: string) {
    this.db.query("insert into meta (k, v) values (?, ?) on conflict(k) do update set v = excluded.v").run(k, v);
  }

  deleteMeta(k: string) {
    this.db.query("delete from meta where k = ?").run(k);
  }

  metaKeys(prefix: string): string[] {
    return this.db.query<{ k: string }, [string]>("select k from meta where substr(k, 1, length(?1)) = ?1 order by k").all(prefix).map((r) => r.k);
  }

  recordDevice(id: string, publicKey: string, now: number) {
    this.db.query("insert into device (id, public_key, created_at) values (?, ?, ?) on conflict(id) do nothing").run(id, publicKey, now);
  }

  device(): { id: string; public_key: string; created_at: number } | null {
    return this.db.query<{ id: string; public_key: string; created_at: number }, []>("select * from device limit 1").get() ?? null;
  }

  importPack(version: string, items: Item[]): number {
    if (this.meta("pack_version") === version) return 0;
    const ins = this.db.query(
      `insert into items (id, atom_id, branch, deck, title, level, prompt, answer, pack_version) values (?, ?, ?, ?, ?, ?, ?, ?, ?)
       on conflict(id) do update set atom_id = excluded.atom_id, branch = excluded.branch, deck = excluded.deck, title = excluded.title,
       level = excluded.level, prompt = excluded.prompt, answer = excluded.answer, pack_version = excluded.pack_version, retired = 0`,
    );
    this.db.transaction(() => {
      for (const i of items) ins.run(i.id, i.atomId, i.branch, deckOf(i.branch), i.title, i.level, i.prompt, i.answer, version);
      const live = new Set(items.map((i) => i.id));
      const absent = this.db.query<{ id: string }, []>("select id from items").all().filter((r) => !live.has(r.id));
      const drop = this.db.query("delete from items where id = ? and not exists (select 1 from attempts where item_id = ?)");
      const retire = this.db.query("update items set retired = 1 where id = ?");
      for (const { id } of absent) {
        drop.run(id, id);
        retire.run(id);
      }
      this.setMeta("pack_version", version);
    })();
    return items.length;
  }

  items(): Item[] {
    return this.db
      .query<{ id: string; atom_id: string; branch: string; title: string; level: string; prompt: string; answer: string }, []>(
        "select id, atom_id, branch, title, level, prompt, answer from items where retired = 0 order by id",
      )
      .all()
      .map((r) => ({ id: r.id, atomId: r.atom_id, branch: r.branch, title: r.title, level: r.level, prompt: r.prompt, answer: r.answer }));
  }

  private itemKey(itemId: string): { deck: string; atom: string; level: string } | null {
    const r = this.db.query<{ deck: string; atom_id: string; level: string }, [string]>("select deck, atom_id, level from items where id = ?").get(itemId);
    return r ? { deck: r.deck, atom: r.atom_id, level: r.level } : null;
  }

  card(itemId: string): Card | null {
    const k = this.itemKey(itemId);
    if (!k) return null;
    const row = this.db.query<{ state: string }, [string, string]>("select state from learn_cards where deck = ? and card_id = ?").get(k.deck, k.atom);
    return row ? (JSON.parse(row.state) as Card) : null;
  }

  dueItemIds(now: number, limit: number): string[] {
    return this.db
      .query<{ id: string }, [number, number]>(
        `select (select min(i.id) from items i where i.retired = 0 and i.deck = c.deck and i.atom_id = c.card_id) id from learn_cards c
         where c.due is not null and c.due <= ? and exists (select 1 from items i where i.retired = 0 and i.deck = c.deck and i.atom_id = c.card_id)
         order by c.due, c.deck, c.card_id limit ?`,
      )
      .all(now, limit)
      .map((r) => r.id);
  }

  newItemIds(limit: number): string[] {
    return this.db
      .query<{ id: string }, [number]>(
        `select min(i.id) id from items i where i.retired = 0 and not exists (select 1 from learn_cards c where c.deck = i.deck and c.card_id = i.atom_id)
         group by i.deck, i.atom_id order by id limit ?`,
      )
      .all(limit)
      .map((r) => r.id);
  }

  learnDecks(): string[] {
    return this.db
      .query<{ deck: string }, []>("select deck from learn_cards union select deck from learn_prof union select deck from learn_settings union select deck from learn_stats order by deck")
      .all()
      .map((r) => r.deck);
  }

  learnUpdatedAt(deck: string): number {
    const q = (table: string) => this.db.query<{ t: number | null }, [string]>(`select max(updated_at) t from ${table} where deck = ?`).get(deck)?.t ?? 0;
    return Math.max(q("learn_cards"), q("learn_settings"), q("learn_stats"));
  }

  learnState(deck: string): EngineState {
    const cards: Record<string, Card> = {};
    for (const r of this.db.query<{ card_id: string; state: string }, [string]>("select card_id, state from learn_cards where deck = ?").all(deck))
      cards[r.card_id] = JSON.parse(r.state) as Card;
    const prof: EngineState["prof"] = {};
    for (const r of this.db.query<{ card_id: string; theta: number; n: number }, [string]>("select card_id, theta, n from learn_prof where deck = ?").all(deck))
      prof[r.card_id] = { theta: r.theta, n: r.n };
    const settings = this.db.query<{ data: string }, [string]>("select data from learn_settings where deck = ?").get(deck);
    const stats = this.db.query<{ data: string }, [string]>("select data from learn_stats where deck = ?").get(deck);
    return normalizeState({ cards, prof, settings: settings ? JSON.parse(settings.data) : undefined, stats: stats ? JSON.parse(stats.data) : undefined });
  }

  putLearnState(deck: string, raw: unknown, now: number) {
    const s = normalizeState(raw);
    this.db.transaction(() => {
      const existing = new Map(
        this.db.query<{ card_id: string; state: string }, [string]>("select card_id, state from learn_cards where deck = ?").all(deck).map((r) => [r.card_id, r.state]),
      );
      const keep = new Set<string>();
      const up = this.db.query(
        "insert into learn_cards (deck, card_id, state, due, updated_at) values (?, ?, ?, ?, ?) on conflict(deck, card_id) do update set state = excluded.state, due = excluded.due, updated_at = excluded.updated_at",
      );
      for (const [id, c] of Object.entries(s.cards)) {
        if (!c || typeof c !== "object") continue;
        keep.add(id);
        const state = JSON.stringify(c);
        if (existing.get(id) !== state) up.run(deck, id, state, typeof c.due === "number" ? c.due : null, now);
      }
      const del = this.db.query("delete from learn_cards where deck = ? and card_id = ?");
      for (const id of existing.keys()) if (!keep.has(id)) del.run(deck, id);
      this.db.query("delete from learn_prof where deck = ?").run(deck);
      const ip = this.db.query("insert into learn_prof (deck, card_id, theta, n) values (?, ?, ?, ?)");
      for (const [id, p] of Object.entries(s.prof)) if (p && Number.isFinite(p.theta)) ip.run(deck, id, p.theta ?? 0, Number.isFinite(p.n) ? (p.n as number) : 0);
      for (const table of ["learn_settings", "learn_stats"] as const) {
        const data = JSON.stringify(table === "learn_settings" ? s.settings : s.stats);
        const prev = this.db.query<{ data: string }, [string]>(`select data from ${table} where deck = ?`).get(deck)?.data;
        if (prev !== data)
          this.db
            .query(`insert into ${table} (deck, data, updated_at) values (?, ?, ?) on conflict(deck) do update set data = excluded.data, updated_at = excluded.updated_at`)
            .run(deck, data, now);
      }
    })();
  }

  gradeItem(itemId: string, rating: Rating, now: number, encompassing: Record<string, EncEdge[]> = {}): Card {
    const k = this.itemKey(itemId);
    if (!k) throw new Error(`unknown item ${itemId}`);
    return this.db.transaction(() => {
      const next = engineGrade(this.learnState(k.deck), [], encompassing, k.atom, rating, k.level as Depth, now);
      this.putLearnState(k.deck, next, now);
      return next.cards[k.atom];
    }).immediate();
  }

  recordAttempt(a: AttemptInput): string {
    const id = randomUUID();
    const responseEnc = a.response === null ? null : seal(this.key, a.response, `attempt:${id}`);
    const payload = seal(this.key, JSON.stringify({ id, ...a }), `outbox:${id}`);
    this.db.transaction(() => {
      this.db
        .query("insert into attempts (id, item_id, mode, response_enc, correct, rating, elapsed_ms, at) values (?, ?, ?, ?, ?, ?, ?, ?)")
        .run(id, a.itemId, a.mode, responseEnc, a.correct ? 1 : 0, a.rating, Math.round(a.elapsedMs), a.at);
      this.db.query("insert into outbox (id, kind, ref_id, payload_enc, created_at) values (?, ?, ?, ?, ?)").run(randomUUID(), "attempt", id, payload, a.at);
    })();
    return id;
  }

  attempts(itemId?: string): Attempt[] {
    type Row = { id: string; item_id: string; mode: "quiz" | "review"; response_enc: string | null; correct: number; rating: Rating; elapsed_ms: number; at: number };
    const rows = itemId
      ? this.db.query<Row, [string]>("select * from attempts where item_id = ? order by at").all(itemId)
      : this.db.query<Row, []>("select * from attempts order by at").all();
    return rows.map((r) => ({
      id: r.id,
      itemId: r.item_id,
      mode: r.mode,
      response: r.response_enc === null ? null : open(this.key, r.response_enc, `attempt:${r.id}`),
      correct: r.correct === 1,
      rating: r.rating,
      elapsedMs: r.elapsed_ms,
      at: r.at,
    }));
  }

  outboxCount(): number {
    return this.db.query<{ n: number }, []>("select count(*) n from outbox where sent_at is null").get()!.n;
  }

  stats(now: number): { items: number; seen: number; due: number; attempts: number } {
    const q = (sql: string, ...args: number[]) => this.db.query<{ n: number }, number[]>(sql).get(...args)!.n;
    return {
      items: q("select count(*) n from items where retired = 0"),
      seen: q("select count(*) n from learn_cards"),
      due: q("select count(*) n from learn_cards where due <= ?", now),
      attempts: q("select count(*) n from attempts"),
    };
  }

  close() {
    this.db.close();
  }
}
