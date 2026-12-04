import type { NextRequest, NextResponse } from "next/server";
import { json, preflight } from "@/lib/academy/groups-server";
import { authed, lobbyFail } from "@/lib/academy/lobbies-server";
import { matchView } from "@/lib/academy/polyboard";
import { memberMatch } from "@/lib/academy/polyboard-server";

export const runtime = "nodejs";
export const dynamic = "force-dynamic";

export function OPTIONS(): NextResponse {
  return preflight();
}

export async function GET(req: NextRequest): Promise<NextResponse> {
  const a = await authed(req, false);
  if (!("uid" in a)) return a;
  const params = new URL(req.url).searchParams;
  try {
    const match = await memberMatch(a.uid, params.get("matchId"));
    const since = Number(params.get("since") ?? "-1");
    if (since === match.version) return json({ changed: false, version: match.version });
    return json({ changed: true, match: matchView(match, a.uid) });
  } catch (err) {
    return lobbyFail(err, "polyboard state");
  }
}
