import type { NextRequest, NextResponse } from "next/server";
import { json, preflight } from "@/lib/academy/groups-server";
import { nameAllowed } from "@bucket-foundation/academy-shared/src/lib/academy/groups-names";
import { hiddenUsers, normalizeDisplayName, uuidOrNull } from "@bucket-foundation/academy-shared/src/lib/academy/groups";
import { blocksTouching, clientIp, NAME_NOT_ALLOWED } from "@/lib/academy/groups-server";
import { audienceDecision, audienceEnabled, type AudienceViewer, JOIN_PER_MINUTE, joinLobbyDecision, isRace, nativePlayable, nativePlays, NATIVE_PLAYS_HEADER, normalizeLobbyCode, RACE_CLIENT_HEADER, WEB_CLIENT_HEADER, screenJoinDecision, wantsScreen } from "@bucket-foundation/academy-shared/src/lib/academy/lobbies";
import { botsEnabled } from "@bucket-foundation/academy-shared/src/lib/academy/lobby-bots";
import { bearer, isGuestToken } from "@/lib/academy/lobby-guests";
import { readAgeBand } from "@/lib/research-os/learn-gate";
import { service } from "@/lib/academy/groups-server";
import { addAudience, addPlayer, addScreen, screensOf, PLAYERS, checkLobby, authed, limited, lobbyByCode, lobbyById, lobbyFail, lobbyState, playersOf } from "@/lib/academy/lobbies-server";

export const runtime = "nodejs";
export const dynamic = "force-dynamic";

export function OPTIONS(): NextResponse {
  return preflight();
}

async function audienceViewer(req: NextRequest, uid: string): Promise<AudienceViewer | null> {
  const token = bearer(req.headers.get("authorization"));
  if (token && isGuestToken(token)) return { guest: true };
  const band = await readAgeBand(uid).catch(() => ({ ok: false as const }));
  return band.ok ? { guest: false, band: band.band } : null;
}

export async function POST(req: NextRequest): Promise<NextResponse> {
  const a = await authed(req);
  if (!("uid" in a)) return a;
  const displayName = normalizeDisplayName(a.body?.displayName);
  if (!displayName) return json({ error: "bad_request" }, 400);
  if (!nameAllowed(displayName)) return json({ error: NAME_NOT_ALLOWED }, 422);
  const code = normalizeLobbyCode(a.body?.code);
  const id = a.body?.lobbyId === undefined ? null : uuidOrNull(a.body.lobbyId);
  if (!code && !id) return json({ error: "not_found" }, 404);
  try {
    if ((await limited(`join:ip:${clientIp(req)}`, JOIN_PER_MINUTE)) || (await limited(`join:user:${a.uid}`, JOIN_PER_MINUTE))) return json({ error: "rate_limited" }, 429);
    const lobby = code ? await lobbyByCode(code) : await lobbyById(id as string);
    if (!lobby) return json({ error: "not_found" }, 404);
    const race = req.headers.get(RACE_CLIENT_HEADER) === "1";
    if (isRace(lobby.game) ? !race : !nativePlayable(lobby, false, nativePlays(req.headers.get(NATIVE_PLAYS_HEADER))) && req.headers.get(WEB_CLIENT_HEADER) !== "web") return json({ error: "update_app" }, 409);
    const [players, blocks] = await Promise.all([playersOf([lobby.id]), blocksTouching(a.uid)]);
    if (hiddenUsers(blocks, a.uid).has(lobby.host_id)) return json({ error: "not_found" }, 404);
    if (a.body?.audience === true && audienceEnabled()) {
      const viewer = await audienceViewer(req, a.uid);
      if (!viewer) return json({ error: "consent_unavailable" }, 503);
      const seat = audienceDecision(lobby, players.map((p) => p.user_id), a.uid, viewer);
      if (seat === "closed") return json({ error: "not_found" }, 404);
      if (seat === "under13") return json({ error: "audience_age" }, 409);
      if (seat === "guests_off") return json({ error: "audience_signin" }, 409);
      if (seat === "seat_open") return json({ error: "seat_open" }, 409);
      if (seat === "audience") await addAudience(lobby.id, a.uid);
      return json({ lobby: await lobbyState(lobby, a.uid, Date.now(), blocks) });
    }
    if (wantsScreen(a.body)) {
      const seat = screenJoinDecision(lobby, players.map((p) => p.user_id), await screensOf(lobby.id), a.uid);
      if (seat === "full") return json({ error: "lobby_full" }, 409);
      if (seat === "closed") return json({ error: "not_found" }, 404);
      if (seat === "add") await addScreen(lobby.id, a.uid);
      return json({ lobby: await lobbyState(lobby, a.uid, Date.now(), blocks) });
    }
    if (lobby.host_id === a.uid && !players.some((p) => p.user_id === a.uid)) return json({ lobby: await lobbyState(lobby, a.uid, Date.now(), blocks) });
    const bots = botsEnabled();
    const decision = joinLobbyDecision(bots ? lobby : { ...lobby, standing_slot: null }, players, a.uid);
    const bump = decision === "full" && bots && (lobby.standing_slot || lobby.bot_fill) ? players.find((p) => p.is_bot && p.user_id !== lobby.host_id) : undefined;
    if (bump) checkLobby(await service().from(PLAYERS).delete().eq("lobby_id", lobby.id).eq("user_id", bump.user_id), "bot bump");
    if (decision === "full" && !bump) return json({ error: "lobby_full" }, 409);
    if (decision === "started") return json({ error: "lobby_started" }, 409);
    if (decision === "ok" || bump) await addPlayer(lobby.id, a.uid, displayName);
    return json({ lobby: await lobbyState(lobby, a.uid, Date.now(), blocks) });
  } catch (err) {
    return lobbyFail(err, "join");
  }
}
