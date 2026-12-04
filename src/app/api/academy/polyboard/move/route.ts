import type { NextRequest, NextResponse } from "next/server";
import { json, preflight } from "@/lib/academy/groups-server";
import { authed, lobbyFail } from "@/lib/academy/lobbies-server";
import { normalizeClaims, normalizePlacement, playMove } from "@/lib/academy/polyboard";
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
    const match = await memberMatch(a.uid, a.body?.matchId);
    const placed = normalizePlacement(a.body?.tiles, match.size);
    const claims = normalizeClaims(a.body?.words);
    if (!placed || !claims) return json({ error: "bad_request" }, 400);
    const r = playMove(match, a.uid, placed, claims, new Date().toISOString());
    return json({ match: await commitTurn(match, r, a.uid) });
  } catch (err) {
    return lobbyFail(err, "polyboard move");
  }
}
