import { OUTCOMES, TRACKS, getOutcome } from "./catalog";
import type { OutcomePay } from "./types";
export const CERT_GOAL_PREFIX = "cert:";
export const GOAL_LABEL_KEY = "bucket-academy/goal-label";
export const GOAL_EVENT = "bucket-academy:goal";
const CERT_ID = /^[a-z0-9][a-z0-9-]*$/;

export function certGoalId(certId: string): string {
  return `${CERT_GOAL_PREFIX}${certId}`;
}

export function certFromGoal(goal: string): string | null {
  if (!goal.startsWith(CERT_GOAL_PREFIX)) return null;
  const id = goal.slice(CERT_GOAL_PREFIX.length);
  return CERT_ID.test(id) ? id : null;
}

export function isGoal(goal: string): boolean {
  return !!getOutcome(goal) || certFromGoal(goal) !== null;
}

export const GOAL_KEY = "bucket-academy/goal";

export interface GoalOption {
  outcomeId: string;
  label: string;
}

export interface LadderRow {
  label: string;
  url: string;
}

export function goalOptions(current?: { id: string; label: string | null }): GoalOption[] {
  const out: GoalOption[] = [];
  const seen = new Set<string>();
  for (const t of TRACKS) {
    const o = getOutcome(t.targetOutcome);
    if (!o || seen.has(o.id)) continue;
    seen.add(o.id);
    out.push({ outcomeId: o.id, label: `${o.name}, ${t.domain} ${t.level}` });
  }
  for (const o of OUTCOMES) {
    if (seen.has(o.id)) continue;
    seen.add(o.id);
    out.push({ outcomeId: o.id, label: o.name });
  }
  const cert = current ? certFromGoal(current.id) : null;
  if (cert) out.push({ outcomeId: current!.id, label: `Certification: ${current!.label ?? cert}` });
  return out;
}

export function payLabel(p: OutcomePay): string {
  return p.basis === "occupation-median"
    ? `Occupation median, ${p.occupation}${p.soc ? ` SOC ${p.soc}${p.socGroup ? " group" : ""}` : ""}: ${p.amount}`
    : `Published rate, ${p.occupation}: ${p.amount}`;
}

export function goalLadder(outcomeId: string, label?: string | null): LadderRow[] {
  const cert = certFromGoal(outcomeId);
  if (cert) return [{ label: `Study path for ${label ?? cert}`, url: `/academy/certifications/${cert}` }];
  const o = getOutcome(outcomeId);
  if (!o || o.sources.length === 0) return [];
  const src = o.sources[0];
  const rows: LadderRow[] = o.levels.map((lvl) => ({ label: `${o.framework} ${lvl}`, url: src }));
  for (const u of o.unlocks) rows.push({ label: `Opens: ${u.id.replace(/-/g, " ")}`, url: u.source });
  if (o.pay) rows.push({ label: payLabel(o.pay), url: o.pay.source });
  return rows;
}

export function readGoal(): string | null {
  try {
    const v = localStorage.getItem(GOAL_KEY);
    return v && isGoal(v) ? v : null;
  } catch {
    return null;
  }
}

export function readGoalLabel(): string | null {
  try {
    return localStorage.getItem(GOAL_LABEL_KEY);
  } catch {
    return null;
  }
}

export function writeGoal(outcomeId: string | null, label?: string): void {
  try {
    if (outcomeId) localStorage.setItem(GOAL_KEY, outcomeId);
    else localStorage.removeItem(GOAL_KEY);
    if (outcomeId && label) localStorage.setItem(GOAL_LABEL_KEY, label);
    else localStorage.removeItem(GOAL_LABEL_KEY);
    window.dispatchEvent(new Event(GOAL_EVENT));
  } catch {
  }
}
