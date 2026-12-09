import type { NextRequest, NextResponse } from "next/server";
import { json, preflight } from "@/lib/academy/groups-server";
import { authed, lobbyFail } from "@/lib/academy/lobbies-server";
import { clientIp, NAME_NOT_ALLOWED } from "@/lib/academy/groups-server";
import { nameAllowed } from "@bucket-foundation/academy-shared/src/lib/academy/groups-names";
import { normalizeDisplayName } from "@bucket-foundation/academy-shared/src/lib/academy/groups";
import { CREATE_PER_MINUTE, generateLobbyCode } from "@bucket-foundation/academy-shared/src/lib/academy/lobbies";
import { limited } from "@/lib/academy/lobbies-server";
import { MAX_ACTIVE_MATCHES, matchView, newMatch, normalizeLangs, normalizeSeats } from "@/lib/academy/polyboard";
import { insertMatch, matchesOf } from "@/lib/academy/polyboard-server";
import { boardLang } from "@/lib/academy/polyboard-words";

export const runtime = "nodejs";
export const dynamic = "force-dynamic";

export function OPTIONS(): NextResponse {
  return preflight();
}

export async function POST(req: NextRequest): Promise<NextResponse> {
  const a = await authed(req);
  if (!("uid" in a)) return a;
  const langs = normalizeLangs(a.body?.langs);
  const seats = normalizeSeats(a.body?.seats);
  const name = normalizeDisplayName(a.body?.displayName);
  if (!langs || !seats || !name) return json({ error: "bad_request" }, 400);
  if (!nameAllowed(name)) return json({ error: NAME_NOT_ALLOWED }, 422);
  if (!langs.every(boardLang)) return json({ error: "unsupported_lang" }, 400);
  try {
    if ((await limited(`polyboard:create:${a.uid}`, CREATE_PER_MINUTE)) || (await limited(`polyboard:ip:${clientIp(req)}`, CREATE_PER_MINUTE * 3))) return json({ error: "rate_limited" }, 429);
    const now = Date.now();
    const open = (await matchesOf(a.uid, now)).filter((m) => m.status !== "done");
    if (open.length >= MAX_ACTIVE_MATCHES) return json({ error: "match_limit" }, 409);
    const row = await insertMatch(newMatch({ id: crypto.randomUUID(), creator: a.uid, name, langs, seats, now: new Date(now).toISOString() }), generateLobbyCode);
    return json({ match: matchView(row, a.uid) });
  } catch (err) {
    return lobbyFail(err, "polyboard create");
  }
}
