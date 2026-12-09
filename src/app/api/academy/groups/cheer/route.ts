import type { NextRequest, NextResponse } from "next/server";
import { cheerDecision, normalizeCheerKind, normalizeCheerReaction, toCheer, uuidOrNull, type CheerRow } from "@bucket-foundation/academy-shared/src/lib/academy/groups";
import {
  configured,
  fail,
  isHidden,
  json,
  membersOf,
  preflight,
  readBody,
  requestUser,
  service,
  groupSummaries,
} from "@/lib/academy/groups-server";
import { pushCheerToDevices } from "@/lib/academy/push-server";

export const runtime = "nodejs";
export const dynamic = "force-dynamic";

export function OPTIONS(): NextResponse {
  return preflight();
}

export async function POST(req: NextRequest): Promise<NextResponse> {
  if (!configured()) return json({ error: "sync_unavailable" }, 503);
  const uid = await requestUser(req);
  if (!uid) return json({ error: "unauthorized" }, 401);
  const body = await readBody(req);
  const groupId = uuidOrNull(body?.groupId);
  const to = uuidOrNull(body?.to);
  const kind = normalizeCheerKind(body?.kind);
  const reaction = normalizeCheerReaction(body?.reaction);
  if (!groupId || !to || !kind) return json({ error: "bad_request" }, 400);
  if (body?.reaction !== undefined && (!reaction || kind !== "cheer")) return json({ error: "bad_request" }, 400);
  try {
    const now = Date.now();
    const members = await membersOf([groupId]);
    if (!members.some((m) => m.user_id === uid)) return json({ error: "not_found" }, 404);
    if (await isHidden(uid, to)) return json({ error: "not_found" }, 404);
    const sums = kind === "nudge" ? await groupSummaries(groupId, [to], now, "UTC") : null;
    const decision = cheerDecision(members, uid, to, kind, sums?.get(to)?.todayReviews ?? 0);
    if (decision === "self") return json({ error: "bad_request" }, 400);
    if (decision === "not_member") return json({ error: "not_found" }, 404);
    if (decision === "nudge_not_needed") return json({ error: decision }, 409);
    const res = await service().rpc("send_cheer", { p_group: groupId, p_from: uid, p_to: to, p_kind: reaction ?? kind });
    if (res.error) {
      const m = res.error.message || "";
      if (m.includes("cheer_limit")) return json({ error: "cheer_limit" }, 409);
      if (m.includes("not_member")) return json({ error: "not_found" }, 404);
      throw new Error(`send_cheer: ${m}`);
    }
    const row = (Array.isArray(res.data) ? res.data[0] : res.data) as CheerRow | undefined;
    if (!row) throw new Error("send_cheer: no row");
    const cheer = toCheer(row, members);
    await pushCheerToDevices(row, cheer.fromName || "A friend").catch(() => null);
    return json({ cheer });
  } catch (err) {
    return fail(err, "cheer");
  }
}
