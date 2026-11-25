import type { EntitlementEvent } from "@/lib/app-store/entitlement";

export type TrialStore = "web" | "app_store" | "play";
export const TRIAL_STORES: readonly TrialStore[] = ["web", "app_store", "play"];

export interface TrialSources {
  flag: () => Promise<TrialStore | null>;
  webRow: () => Promise<boolean>;
  appStoreEvents: () => Promise<EntitlementEvent[] | null>;
}

const PAID_KINDS = new Set(["trial", "subscribe", "renew", "cancel", "uncancel", "expire", "refund", "revoke", "billing_issue"]);

export async function trialUsed(src: TrialSources): Promise<boolean> {
  if (await src.flag()) return true;
  if (await src.webRow()) return true;
  const events = await src.appStoreEvents();
  return events === null || events.some((e) => PAID_KINDS.has(e.kind));
}

const START_KINDS = new Set(["trial", "subscribe", "renew", "uncancel", "cancel", "expire"]);

export function appStoreTrialCanceled(events: readonly EntitlementEvent[] | null): boolean {
  if (!events) return false;
  const ordered = events.filter((e) => START_KINDS.has(e.kind)).sort((a, b) => Date.parse(a.signedAt) - Date.parse(b.signedAt));
  const last = ordered.at(-1);
  if (last?.kind !== "cancel") return false;
  const began = ordered.filter((e) => e.kind === "trial" || e.kind === "subscribe" || e.kind === "renew").at(-1);
  return began?.kind === "trial";
}

export interface OpenOffers {
  cancel50: boolean;
  close25: boolean;
}

export interface TrialUsedDeps {
  userId: () => Promise<string | null>;
  sources: (userId: string) => TrialSources;
  mark: (userId: string, store: TrialStore) => Promise<void>;
  reminderEmail: () => Promise<boolean>;
  offers?: (userId: string) => Promise<OpenOffers>;
}

export type Reply = { status: number; body: Record<string, unknown> };

export async function handleTrialUsedGet(deps: TrialUsedDeps): Promise<Reply> {
  const uid = await deps.userId();
  if (!uid) return { status: 401, body: { error: "unauthorized" } };
  const offers = (await deps.offers?.(uid)) ?? { cancel50: false, close25: false };
  return { status: 200, body: { used: await trialUsed(deps.sources(uid)), reminderEmail: await deps.reminderEmail(), offer: offers.cancel50 ? "cancel50" : null, closeOffer: offers.close25 } };
}

export async function handleTrialUsedPost(deps: TrialUsedDeps, body: unknown): Promise<Reply> {
  const uid = await deps.userId();
  if (!uid) return { status: 401, body: { error: "unauthorized" } };
  const store = (body && typeof body === "object" ? (body as Record<string, unknown>).store : null) as unknown;
  if (!TRIAL_STORES.includes(store as TrialStore)) return { status: 400, body: { error: "bad_store" } };
  await deps.mark(uid, store as TrialStore);
  return { status: 200, body: { used: true } };
}
