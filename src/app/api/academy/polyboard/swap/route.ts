import type { NextRequest, NextResponse } from "next/server";
import { json, preflight } from "@/lib/academy/groups-server";
import { authed, limited, lobbyFail } from "@/lib/academy/lobbies-server";
import { MOVE_PER_MINUTE, normalizeLetters, swapMove } from "@/lib/academy/polyboard";
import { commitTurn, memberMatch } from "@/lib/academy/polyboard-server";

export const runtime = "nodejs";
export const dynamic = "force-dynamic";

export function OPTIONS(): NextResponse {
  return preflight();
}

export async function POST(req: NextRequest): Promise<NextResponse> {
  const a = await authed(req);
  if (!("uid" in a)) return a;
  try {
    if (await limited(`polyboard:move:${a.uid}`, MOVE_PER_MINUTE)) return json({ error: "rate_limited" }, 429);
    const match = await memberMatch(a.uid, a.body?.matchId);
    const letters = a.body?.letters === undefined ? [] : normalizeLetters(a.body.letters);
    if (!letters) return json({ error: "bad_request" }, 400);
    const r = swapMove(match, a.uid, letters, new Date().toISOString());
    return json({ match: await commitTurn(match, r, a.uid) });
  } catch (err) {
    return lobbyFail(err, "polyboard swap");
  }
}
