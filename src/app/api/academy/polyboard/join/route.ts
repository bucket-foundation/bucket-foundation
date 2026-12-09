import type { NextRequest, NextResponse } from "next/server";
import { json, preflight } from "@/lib/academy/groups-server";
import { authed, lobbyFail } from "@/lib/academy/lobbies-server";
import { blocksTouching, clientIp, NAME_NOT_ALLOWED } from "@/lib/academy/groups-server";
import { nameAllowed } from "@bucket-foundation/academy-shared/src/lib/academy/groups-names";
import { hiddenUsers, normalizeDisplayName } from "@bucket-foundation/academy-shared/src/lib/academy/groups";
import { JOIN_PER_MINUTE } from "@bucket-foundation/academy-shared/src/lib/academy/lobbies";
import { limited } from "@/lib/academy/lobbies-server";
import { joinMatch, matchCode, matchView } from "@/lib/academy/polyboard";
import { announceJoin, appliedOrThrow, matchByCode, saveMatch } from "@/lib/academy/polyboard-server";

export const runtime = "nodejs";
export const dynamic = "force-dynamic";

export function OPTIONS(): NextResponse {
  return preflight();
}

export async function POST(req: NextRequest): Promise<NextResponse> {
  const a = await authed(req);
  if (!("uid" in a)) return a;
  const name = normalizeDisplayName(a.body?.displayName);
  const code = matchCode(a.body?.code);
  if (!name) return json({ error: "bad_request" }, 400);
  if (!nameAllowed(name)) return json({ error: NAME_NOT_ALLOWED }, 422);
  if (!code) return json({ error: "not_found" }, 404);
  try {
    if ((await limited(`polyboard:join:${a.uid}`, JOIN_PER_MINUTE)) || (await limited(`polyboard:join:ip:${clientIp(req)}`, JOIN_PER_MINUTE))) return json({ error: "rate_limited" }, 429);
    const match = await matchByCode(code);
    if (!match) return json({ error: "not_found" }, 404);
    const hidden = hiddenUsers(await blocksTouching(a.uid), a.uid);
    if (!match.player_ids.includes(a.uid) && match.player_ids.some((id) => hidden.has(id))) return json({ error: "not_found" }, 404);
    const r = joinMatch(match, a.uid, name, new Date().toISOString());
    const next = appliedOrThrow(r);
    const saved = next === match ? match : await saveMatch(match, next);
    announceJoin(match, saved, a.uid);
    return json({ match: matchView(saved, a.uid) });
  } catch (err) {
    return lobbyFail(err, "polyboard join");
  }
}
