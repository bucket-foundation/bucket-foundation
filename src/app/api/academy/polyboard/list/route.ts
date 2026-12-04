import type { NextRequest, NextResponse } from "next/server";
import { json, preflight } from "@/lib/academy/groups-server";
import { authed, lobbyFail } from "@/lib/academy/lobbies-server";
import { matchView, sortViews } from "@/lib/academy/polyboard";
import { matchesOf } from "@/lib/academy/polyboard-server";

export const runtime = "nodejs";
export const dynamic = "force-dynamic";

export function OPTIONS(): NextResponse {
  return preflight();
}

export async function GET(req: NextRequest): Promise<NextResponse> {
  const a = await authed(req, false);
  if (!("uid" in a)) return a;
  try {
    const rows = await matchesOf(a.uid, Date.now());
    return json({ matches: sortViews(rows.map((m) => matchView(m, a.uid))) });
  } catch (err) {
    return lobbyFail(err, "polyboard list");
  }
}
