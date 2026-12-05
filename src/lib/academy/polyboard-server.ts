import type { SupabaseClient } from "@supabase/supabase-js";
import { vercelDefer } from "../capture/legs";
import { GroupsError, service } from "./groups-server";
import { pushPolyboardTurn } from "./push-server";
import { DONE_SHOWN_MS, joinPushText, matchView, scrubPlayer, turnOf, turnPushText, type Applied, type MatchRow, type MatchView } from "./polyboard";

export const MATCHES = "polyboard_matches";
export const MATCH_COLS = "id,code,creator_id,langs,size,seats,player_ids,players,board,bag,racks,turn,passes,status,moves,version,created_at,updated_at";

function checked<T>(res: { data: T | null; error: { message: string } | null }, what: string): T {
  if (res.error) throw new Error(`polyboard ${what}: ${res.error.message}`);
  return res.data as T;
}

export async function matchById(id: string): Promise<MatchRow | null> {
  return checked(await service().from(MATCHES).select(MATCH_COLS).eq("id", id).maybeSingle(), "read") as MatchRow | null;
}

export async function matchByCode(code: string): Promise<MatchRow | null> {
  return checked(await service().from(MATCHES).select(MATCH_COLS).eq("code", code).maybeSingle(), "code") as MatchRow | null;
}

export async function memberMatch(uid: string, id: unknown): Promise<MatchRow> {
  if (typeof id !== "string" || !/^[0-9a-f-]{36}$/i.test(id)) throw new GroupsError("not_found", 404);
  const m = await matchById(id);
  if (!m || !m.player_ids.includes(uid)) throw new GroupsError("not_found", 404);
  return m;
}

export async function matchesOf(uid: string, now: number): Promise<MatchRow[]> {
  const rows = checked(await service().from(MATCHES).select(MATCH_COLS).contains("player_ids", [uid]).order("updated_at", { ascending: false }).limit(60), "list") as MatchRow[];
  const since = new Date(now - DONE_SHOWN_MS).toISOString();
  return rows.filter((m) => m.status !== "done" || m.updated_at >= since);
}

export async function insertMatch(row: MatchRow, fresh: () => string): Promise<MatchRow> {
  for (let i = 0; i < 5; i++) {
    const candidate = i === 0 ? row : { ...row, code: fresh() };
    const res = await service().from(MATCHES).insert(candidate);
    if (!res.error) return candidate;
    if (!/duplicate key|unique/i.test(res.error.message)) throw new Error(`polyboard insert: ${res.error.message}`);
  }
  throw new Error("polyboard insert: code collisions");
}

export async function saveMatch(before: MatchRow, after: MatchRow): Promise<MatchRow> {
  const next = { ...after, version: before.version + 1 };
  const { id: _id, code: _code, creator_id: _creator, created_at: _created, ...patch } = next;
  const res = await service().from(MATCHES).update(patch).eq("id", before.id).eq("version", before.version).select("id");
  const rows = checked(res, "save") as unknown[];
  if (!rows.length) throw new GroupsError("stale_match", 409);
  return next;
}

export function appliedOrThrow(r: Applied): MatchRow {
  if (r.ok) return r.match;
  const status = r.error === "not_member" ? 404 : r.error === "bad_request" ? 400 : 409;
  throw new GroupsError(r.error, status);
}

export function pushLater(userId: string, body: string, matchId: string): void {
  const work = pushPolyboardTurn(userId, body, matchId).catch(() => null);
  vercelDefer(work);
}

export async function commitTurn(before: MatchRow, r: Applied, uid: string): Promise<MatchView> {
  const saved = await saveMatch(before, appliedOrThrow(r));
  const next = turnOf(saved);
  if (next && next !== uid && turnOf(before) !== next) {
    const name = saved.players.find((p) => p.id === uid)?.name ?? "A friend";
    pushLater(next, turnPushText(name), saved.id);
  }
  return matchView(saved, uid);
}

export function announceJoin(before: MatchRow, saved: MatchRow, uid: string): void {
  if (saved === before) return;
  const name = saved.players.find((p) => p.id === uid)?.name ?? "A friend";
  const started = before.status === "waiting" && saved.status === "playing";
  for (const p of saved.players) if (p.id !== uid && !p.deleted) pushLater(p.id, joinPushText(name, started), saved.id);
}

export const ERASE_TRIES = 3;

export async function erasePolyboardUser(db: SupabaseClient, uid: string, now = new Date().toISOString(), tomb: () => string = () => crypto.randomUUID()): Promise<{ failed: boolean }> {
  const res = await db.from(MATCHES).select(MATCH_COLS).contains("player_ids", [uid]);
  if (res.error) return { failed: true };
  for (const first of (res.data ?? []) as MatchRow[]) {
    let m: MatchRow | null = first;
    let done = false;
    for (let i = 0; i < ERASE_TRIES && m && !done; i++) {
      const next = scrubPlayer(m, uid, tomb(), now);
      if (next === m) break;
      const write = next
        ? (() => {
            const { id: _id, code: _code, created_at: _created, ...patch } = { ...next, version: m.version + 1 };
            return db.from(MATCHES).update(patch).eq("id", m.id).eq("version", m.version).select("id");
          })()
        : db.from(MATCHES).delete().eq("id", m.id).eq("version", m.version).select("id");
      const out = await write;
      if (out.error) return { failed: true };
      done = ((out.data ?? []) as unknown[]).length > 0;
      if (!done) {
        const again = await db.from(MATCHES).select(MATCH_COLS).eq("id", m.id).maybeSingle();
        if (again.error) return { failed: true };
        m = again.data as MatchRow | null;
      }
    }
    if (m && !done && m.player_ids.includes(uid)) return { failed: true };
  }
  return { failed: false };
}
