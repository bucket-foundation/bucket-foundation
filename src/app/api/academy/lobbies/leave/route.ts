import type { NextRequest, NextResponse } from "next/server";
import { json, preflight } from "@/lib/academy/groups-server";
import { endEnabled } from "@bucket-foundation/academy-shared/src/lib/academy/lobbies";
import { service } from "@/lib/academy/groups-server";
import { authed, closeRace, handOffHost, lobbyById, lobbyFail, lobbyIdOf } from "@/lib/academy/lobbies-server";

export const runtime = "nodejs";
export const dynamic = "force-dynamic";

export function OPTIONS(): NextResponse {
  return preflight();
}

export async function POST(req: NextRequest): Promise<NextResponse> {
  const a = await authed(req);
  if (!("uid" in a)) return a;
  try {
    const lobbyId = lobbyIdOf(a.body?.lobbyId);
    const current = await lobbyById(lobbyId);
    if (endEnabled() && current && current.host_id === a.uid && !current.standing_slot && current.status !== "done") {
      const result = await handOffHost(current, a.uid, Date.now());
      if (result !== "moved") return json({ ok: true, result });
    }
    const res = await service().rpc("leave_lobby", { p_lobby: lobbyId, p_user: a.uid });
    if (res.error) throw new Error(res.error.message);
    if (res.data === "not_found" || res.data === "not_member") return json({ error: "not_found" }, 404);
    const left = res.data === "closed" ? null : await lobbyById(lobbyId);
    if (left) await closeRace(left);
    return json({ ok: true, result: res.data });
  } catch (err) {
    return lobbyFail(err, "leave");
  }
}
