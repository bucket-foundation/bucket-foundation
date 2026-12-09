import type { NextRequest, NextResponse } from "next/server";
import { readAgeBand } from "@/lib/research-os/learn-gate";
import { familyJoinAllowed } from "@bucket-foundation/academy-shared/src/lib/academy/league";
import { chosenDisplayName, joinBlocked, joinDecision, normalizeDisplayName, normalizeInviteCode } from "@bucket-foundation/academy-shared/src/lib/academy/groups";
import { nameAllowed } from "@bucket-foundation/academy-shared/src/lib/academy/groups-names";
import {
  blocksTouching,
  clientIp,
  configured,
  fail,
  groupByCode,
  insertMember,
  joinLimited,
  GroupsError,
  json,
  limitError,
  membersOf,
  membershipsOf,
  NAME_NOT_ALLOWED,
  oneGroup,
  preflight,
  readBody,
  requestAccount,
} from "@/lib/academy/groups-server";

export const runtime = "nodejs";
export const dynamic = "force-dynamic";

export function OPTIONS(): NextResponse {
  return preflight();
}

export async function POST(req: NextRequest): Promise<NextResponse> {
  if (!configured()) return json({ error: "sync_unavailable" }, 503);
  const account = await requestAccount(req);
  if (!account) return json({ error: "unauthorized" }, 401);
  const uid = account.id;
  if (joinLimited(`ip:${clientIp(req)}`) || joinLimited(`user:${uid}`)) return json({ error: "rate_limited" }, 429);
  const body = await readBody(req);
  const displayName = normalizeDisplayName(body?.displayName);
  if (!displayName || typeof body?.code !== "string") return json({ error: "bad_request" }, 400);
  if (!nameAllowed(displayName)) return json({ error: NAME_NOT_ALLOWED }, 422);
  const code = normalizeInviteCode(body.code);
  if (!code) return json({ error: "not_found" }, 404);
  try {
    const group = await groupByCode(code);
    if (!group) return json({ error: "not_found" }, 404);
    if (group.kind === "family") {
      const band = await readAgeBand(uid);
      if (!band.ok) return json({ error: "consent_unavailable" }, 503);
      if (!familyJoinAllowed(group.kind, band.band)) return json({ error: "needs_parent" }, 403);
    }
    const [members, mine, blocks] = await Promise.all([membersOf([group.id]), membershipsOf(uid), blocksTouching(uid)]);
    if (joinBlocked(blocks, uid, group)) return json({ error: "not_found" }, 404);
    const decision = joinDecision(group.kind, members, uid, mine.length);
    if (decision === "full") return json({ error: "group_full" }, 409);
    if (decision === "joined_limit") return json({ error: "joined_limit" }, 409);
    if (decision === "ok") {
      const res = await insertMember({ group_id: group.id, user_id: uid, role: "member", display_name: displayName }, chosenDisplayName(displayName, account.email));
      if (res.error && !/duplicate key|unique/i.test(res.error.message)) {
        const limit = limitError(res.error.message);
        if (limit) throw limit;
        throw new GroupsError("write_failed", 500);
      }
    }
    return json({ group: await oneGroup(uid, group.id) });
  } catch (err) {
    return fail(err, "join");
  }
}
