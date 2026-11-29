import { createHmac, timingSafeEqual } from "node:crypto";

export type Offer = "winback" | "cancel50";
export const OFFERS: readonly Offer[] = ["winback", "cancel50"];
export const DISCOUNT_KEY: Offer = "winback";
export type Plan = "monthly" | "yearly" | "lifetime" | Offer;
export const PLANS: readonly Plan[] = ["monthly", "yearly", "lifetime", ...OFFERS];

export function isOffer(plan: unknown): plan is Offer {
  return (OFFERS as readonly unknown[]).includes(plan);
}
export const UPGRADES: readonly Plan[] = ["lifetime"];
export type AffiliateNetwork = "rewardful" | "impact";

export interface CheckoutConfig {
  secretKey: string;
  prices: Record<"monthly" | "yearly", string> & Partial<Record<"lifetime", string>>;
  winbackCoupon: string | null;
  cancelCoupon: string | null;
  successUrl: string;
  cancelUrl: string;
  site: string;
}

export const TRIAL_DAYS = 7;
export const TRIAL_PLANS: readonly Plan[] = ["yearly"];

type Env = Record<string, string | undefined>;

export function checkoutConfig(env: Env): CheckoutConfig | null {
  const secretKey = env.STRIPE_SECRET_KEY ?? "";
  const monthly = env.STRIPE_PRICE_POLINGUAL_MONTHLY ?? "";
  const yearly = env.STRIPE_PRICE_POLINGUAL_YEARLY ?? "";
  if (!secretKey || !monthly || !yearly) return null;
  const site = (env.POLINGUAL_SITE_URL ?? "https://polingual.com").replace(/\/$/, "");
  return {
    secretKey,
    prices: {
      monthly,
      yearly,
      ...(env.STRIPE_PRICE_POLINGUAL_LIFETIME ? { lifetime: env.STRIPE_PRICE_POLINGUAL_LIFETIME } : {}),
    },
    winbackCoupon: env.STRIPE_COUPON_POLINGUAL_WINBACK || null,
    cancelCoupon: env.STRIPE_COUPON_POLINGUAL_CANCEL || null,
    successUrl: `${site}/welcome?session_id={CHECKOUT_SESSION_ID}`,
    cancelUrl: `${site}/pricing`,
    site,
  };
}

export interface CheckoutRequest {
  plan: Plan;
  referral: string | null;
  network: AffiliateNetwork | null;
  email: string | null;
  returnTo?: "app";
  visitor?: string;
  replaces?: string;
}

const REF_RE = /^[A-Za-z0-9_.-]{1,128}$/;
const EMAIL_RE = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;
const VISITOR_RE = /^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$/i;

export function parseCheckoutRequest(body: unknown): { ok: true; req: CheckoutRequest } | { ok: false; error: string } {
  const b = (body && typeof body === "object" ? body : {}) as Record<string, unknown>;
  const plan = b.plan ?? "yearly";
  if (!(PLANS as readonly unknown[]).includes(plan)) return { ok: false, error: "bad_plan" };
  const rawRef = typeof b.referral === "string" ? b.referral.trim() : "";
  if (rawRef && !REF_RE.test(rawRef)) return { ok: false, error: "bad_referral" };
  const network = b.affiliate_network ?? (rawRef ? "rewardful" : null);
  if (network !== null && network !== "rewardful" && network !== "impact") return { ok: false, error: "bad_affiliate_network" };
  const email = typeof b.email === "string" && EMAIL_RE.test(b.email.trim()) ? b.email.trim().toLowerCase() : null;
  const req: CheckoutRequest = { plan: plan as Plan, referral: rawRef || null, network: rawRef ? network : null, email };
  if (b.return_to === "app") req.returnTo = "app";
  if (typeof b.visitor === "string" && VISITOR_RE.test(b.visitor)) req.visitor = b.visitor.toLowerCase();
  return { ok: true, req };
}

export interface TrialHistory {
  used: boolean;
  customer: string | null;
}

export const FRESH: TrialHistory = { used: false, customer: null };

export function couponFor(cfg: CheckoutConfig, plan: Plan): string | null {
  if (plan === "winback") return cfg.winbackCoupon;
  if (plan === "cancel50") return cfg.cancelCoupon;
  return null;
}

export function priceFor(cfg: CheckoutConfig, plan: Plan): string | null {
  if (isOffer(plan)) return couponFor(cfg, plan) ? cfg.prices.yearly : null;
  return cfg.prices[plan] ?? null;
}

export function checkoutForm(cfg: CheckoutConfig, req: CheckoutRequest, userId: string, history: TrialHistory = FRESH): URLSearchParams {
  const f = new URLSearchParams();
  const once = req.plan === "lifetime";
  f.set("mode", once ? "payment" : "subscription");
  f.set("line_items[0][price]", priceFor(cfg, req.plan) ?? "");
  f.set("line_items[0][quantity]", "1");
  f.set("success_url", req.returnTo === "app" ? `${cfg.site}/app?checkout=done` : cfg.successUrl);
  f.set("cancel_url", req.returnTo === "app" ? `${cfg.site}/app` : cfg.cancelUrl);
  if (TRIAL_PLANS.includes(req.plan) && !history.used) f.set("subscription_data[trial_period_days]", String(TRIAL_DAYS));
  const coupon = couponFor(cfg, req.plan);
  if (coupon) f.set("discounts[0][coupon]", coupon);
  else f.set("allow_promotion_codes", "true");
  const meta = (k: string, v: string) => {
    f.set(`metadata[${k}]`, v);
    if (!once) f.set(`subscription_data[metadata][${k}]`, v);
  };
  meta("product", "polingual");
  meta("plan", req.plan);
  if (history.customer) f.set("customer", history.customer);
  else {
    if (req.email) f.set("customer_email", req.email);
    if (once) f.set("customer_creation", "always");
  }
  meta("user_id", userId);
  if (req.visitor) meta("visitor", req.visitor);
  if (req.replaces) f.set("metadata[replaces]", req.replaces);
  if (req.referral && req.network) {
    if (req.network === "rewardful") f.set("client_reference_id", req.referral);
    meta("referral", req.referral);
    meta("affiliate_network", req.network);
  }
  return f;
}

export function verifyStripeSignature(payload: string, header: string | null, secret: string, nowSeconds: number, toleranceSeconds = 300): boolean {
  if (!header || !secret) return false;
  let t = "";
  const sigs: string[] = [];
  for (const part of header.split(",")) {
    const [k, v] = part.split("=", 2);
    if (k === "t") t = v ?? "";
    else if (k === "v1" && v) sigs.push(v);
  }
  const ts = Number(t);
  if (!t || !Number.isFinite(ts) || Math.abs(nowSeconds - ts) > toleranceSeconds || sigs.length === 0) return false;
  const expected = Buffer.from(createHmac("sha256", secret).update(`${t}.${payload}`).digest("hex"));
  return sigs.some((s) => {
    const got = Buffer.from(s);
    return got.length === expected.length && timingSafeEqual(got, expected);
  });
}

export interface Entitlement {
  user_id: string;
  product: "polingual";
  status: string;
  plan: string | null;
  stripe_customer: string | null;
  stripe_subscription: string | null;
  referral: string | null;
  affiliate_network: string | null;
  current_period_end: string | null;
  last_event_id: string | null;
  last_event_at: string | null;
}

export interface EntitlementState {
  user_id: string;
  status: string;
  stripe_subscription: string | null;
  last_event_id: string | null;
  last_event_at: string | null;
}

export interface EntitlementPatch {
  status: string;
  last_event_id: string | null;
  last_event_at: string | null;
}

type Obj = Record<string, unknown>;
const str = (v: unknown) => (typeof v === "string" && v ? v : null);

export const ACTIVE_STATUSES = new Set(["active", "trialing", "past_due"]);
export const REVOKED_STATUSES = new Set(["canceled", "unpaid", "incomplete_expired", "refunded", "disputed"]);

export function subscriptionStatus(stripeStatus: unknown): string {
  switch (stripeStatus) {
    case "active":
    case "trialing":
    case "past_due":
    case "unpaid":
    case "incomplete":
    case "incomplete_expired":
    case "paused":
    case "canceled":
      return stripeStatus;
    default:
      return "unknown";
  }
}

function eventStamp(e: Obj): { last_event_id: string | null; last_event_at: string | null } {
  return { last_event_id: str(e.id), last_event_at: typeof e.created === "number" ? new Date(e.created * 1000).toISOString() : null };
}

export function entitlementFromEvent(event: unknown): Entitlement | null {
  const e = (event && typeof event === "object" ? event : {}) as Obj;
  const o = ((e.data as Obj | undefined)?.object ?? {}) as Obj;
  const meta = (o.metadata && typeof o.metadata === "object" ? o.metadata : {}) as Obj;
  const userId = str(meta.user_id);
  if (!userId || meta.product !== "polingual") return null;
  const base = {
    user_id: userId,
    product: "polingual" as const,
    plan: str(meta.plan),
    stripe_customer: str(o.customer),
    referral: str(meta.referral),
    affiliate_network: str(meta.affiliate_network),
    ...eventStamp(e),
  };
  if (e.type === "checkout.session.completed" || e.type === "checkout.session.async_payment_succeeded") {
    if (o.payment_status !== "paid" && o.payment_status !== "no_payment_required") return null;
    const lifetime = meta.plan === "lifetime" && str(o.id) ? `lifetime:${str(o.id)}` : null;
    return { ...base, status: o.payment_status === "paid" ? "active" : "trialing", stripe_subscription: lifetime ?? str(o.subscription), current_period_end: null };
  }
  if (e.type === "customer.subscription.updated" || e.type === "customer.subscription.created" || e.type === "customer.subscription.deleted") {
    const end = typeof o.current_period_end === "number" ? new Date(o.current_period_end * 1000).toISOString() : null;
    const status = e.type === "customer.subscription.deleted" ? "canceled" : subscriptionStatus(o.status);
    return { ...base, status, stripe_subscription: str(o.id), current_period_end: end };
  }
  return null;
}

export function isLifetime(e: { stripe_subscription: string | null }): boolean {
  return e.stripe_subscription?.startsWith("lifetime:") === true;
}

export interface CustomerEvent {
  customer: string | null;
  charge: string | null;
  patch: EntitlementPatch;
}

export function customerEventFrom(event: unknown): CustomerEvent | null {
  const e = (event && typeof event === "object" ? event : {}) as Obj;
  const o = ((e.data as Obj | undefined)?.object ?? {}) as Obj;
  const stamp = eventStamp(e);
  if (e.type === "charge.refunded") return o.refunded === true ? { customer: str(o.customer), charge: null, patch: { status: "refunded", ...stamp } } : null;
  if (e.type === "charge.dispute.created") return { customer: null, charge: str(o.charge), patch: { status: "disputed", ...stamp } };
  if (e.type === "invoice.payment_failed") return { customer: str(o.customer), charge: null, patch: { status: "past_due", ...stamp } };
  return null;
}

export function isStale(current: EntitlementState | null, next: { status: string; stripe_subscription?: string | null; last_event_id: string | null; last_event_at: string | null }, fromCheckout = false): boolean {
  if (!current) return false;
  if (current.last_event_id && current.last_event_id === next.last_event_id) return true;
  if (current.last_event_at && next.last_event_at && Date.parse(next.last_event_at) < Date.parse(current.last_event_at)) return true;
  if (fromCheckout && REVOKED_STATUSES.has(current.status) && current.stripe_subscription !== null && current.stripe_subscription === next.stripe_subscription) return true;
  if (!fromCheckout && next.stripe_subscription && current.stripe_subscription !== next.stripe_subscription && (current.stripe_subscription !== null || ACTIVE_STATUSES.has(current.status))) return true;
  return false;
}

export interface CheckoutDeps {
  config: () => CheckoutConfig | null;
  userId: () => Promise<string | null>;
  currentStatus: (userId: string) => Promise<string | null>;
  trialHistory: (userId: string) => Promise<TrialHistory>;
  trialSubscription?: (userId: string) => Promise<string | null>;
  offerUsed?: (userId: string, offer: Offer) => Promise<boolean>;
  offerGranted?: (userId: string, offer: Offer) => Promise<boolean>;
  reserveOffer?: (userId: string, offer: Offer) => Promise<boolean>;
  attachOffer?: (userId: string, offer: Offer, sessionId: string) => Promise<void>;
  releaseOffer?: (userId: string, offer: Offer, sessionId: string | null) => Promise<void>;
  createSession: (cfg: CheckoutConfig, form: URLSearchParams) => Promise<{ url: string | null; id: string | null }>;
}

export type HandlerResult = { status: number; body: Record<string, unknown> };

async function offerEligible(deps: CheckoutDeps, uid: string, offer: Offer, history: TrialHistory): Promise<boolean> {
  if (offer === "winback" && !history.used) return false;
  if (offer === "cancel50" && !(await deps.offerGranted?.(uid, offer))) return false;
  return !(await deps.offerUsed?.(uid, DISCOUNT_KEY));
}

export async function handleCheckout(deps: CheckoutDeps, body: unknown): Promise<HandlerResult> {
  const cfg = deps.config();
  if (!cfg) return { status: 503, body: { error: "checkout_unavailable" } };
  const parsed = parseCheckoutRequest(body);
  if (!parsed.ok) return { status: 400, body: { error: parsed.error } };
  const uid = await deps.userId();
  if (!uid) return { status: 401, body: { error: "unauthorized" } };
  const plan = parsed.req.plan;
  if (!priceFor(cfg, plan)) return { status: 503, body: { error: "plan_unavailable" } };
  const current = await deps.currentStatus(uid);
  const upgrade = current === "trialing" && (UPGRADES.includes(plan) || plan === "cancel50");
  if (current && ACTIVE_STATUSES.has(current) && !upgrade) return { status: 409, body: { error: "already_subscribed", portal: true } };
  const history = await deps.trialHistory(uid);
  const offer = isOffer(plan) ? plan : null;
  if (offer && !(await offerEligible(deps, uid, offer, history))) return { status: 409, body: { error: "not_eligible" } };
  const reserved = offer && deps.reserveOffer ? await deps.reserveOffer(uid, DISCOUNT_KEY) : null;
  if (reserved === false) return { status: 409, body: { error: "not_eligible" } };
  const release = async () => {
    if (reserved) await deps.releaseOffer?.(uid, DISCOUNT_KEY, null).catch(() => undefined);
  };
  const replaces = upgrade ? ((await deps.trialSubscription?.(uid)) ?? undefined) : undefined;
  let s: { url: string | null; id: string | null };
  try {
    s = await deps.createSession(cfg, checkoutForm(cfg, replaces ? { ...parsed.req, replaces } : parsed.req, uid, history));
  } catch (e) {
    await release();
    throw e;
  }
  if (!s.url) {
    await release();
    return { status: 502, body: { error: "checkout_failed" } };
  }
  if (reserved && s.id) await deps.attachOffer?.(uid, DISCOUNT_KEY, s.id);
  return { status: 200, body: { url: s.url, id: s.id } };
}

export interface TrialEnding {
  eventId: string;
  customer: string;
  trialEnd: number;
}

export function trialEndingFrom(event: unknown): TrialEnding | null {
  const e = (event && typeof event === "object" ? event : {}) as Obj;
  if (e.type !== "customer.subscription.trial_will_end") return null;
  const o = ((e.data as Obj | undefined)?.object ?? {}) as Obj;
  const meta = (o.metadata ?? {}) as Obj;
  const eventId = str(e.id);
  const customer = str(o.customer);
  if (!eventId || !customer || meta.product !== "polingual" || typeof o.trial_end !== "number" || o.cancel_at_period_end === true) return null;
  return { eventId, customer, trialEnd: o.trial_end };
}

export function trialEndingEmail(trialEnd: number, site: string): { subject: string; text: string } {
  const day = new Date(trialEnd * 1000).toLocaleDateString("en-US", { weekday: "long", month: "long", day: "numeric", timeZone: "UTC" });
  return {
    subject: "Your Polingual trial ends in 3 days",
    text: `Your free trial ends on ${day}, when your yearly plan starts at $59.99. To cancel and pay nothing, open ${site}/app/account before then.`,
  };
}

export interface TrialCancel {
  eventId: string;
  userId: string;
  subscription: string;
  customer: string | null;
}

export function trialCancelFrom(event: unknown): TrialCancel | null {
  const e = (event && typeof event === "object" ? event : {}) as Obj;
  if (e.type !== "customer.subscription.updated") return null;
  const data = (e.data ?? {}) as Obj;
  const o = (data.object ?? {}) as Obj;
  const prev = (data.previous_attributes ?? {}) as Obj;
  const meta = (o.metadata ?? {}) as Obj;
  const eventId = str(e.id);
  const userId = str(meta.user_id);
  const subscription = str(o.id);
  if (!eventId || !userId || !subscription || meta.product !== "polingual") return null;
  if (o.status !== "trialing" || o.cancel_at_period_end !== true || prev.cancel_at_period_end !== false) return null;
  return { eventId, userId, subscription, customer: str(o.customer) };
}

export function trialCancelEmail(site: string): { subject: string; text: string } {
  return {
    subject: "Half off Polingual for your first year",
    text: `Your trial is canceled and you will not be charged. If you want to keep going, your first year is $29.99, half the usual $59.99. Open ${site}/app?offer=cancel50 to claim it.`,
  };
}

export const DAY_S = 86_400;

export function dayZeroCancel(event: unknown): string | null {
  const e = (event && typeof event === "object" ? event : {}) as Obj;
  if (e.type !== "customer.subscription.updated") return null;
  const o = ((e.data as Obj | undefined)?.object ?? {}) as Obj;
  const meta = (o.metadata ?? {}) as Obj;
  const visitor = str(meta.visitor);
  const at = typeof o.canceled_at === "number" ? o.canceled_at : typeof e.created === "number" ? e.created : null;
  if (meta.product !== "polingual" || !visitor || !VISITOR_RE.test(visitor) || o.status !== "trialing" || o.cancel_at_period_end !== true) return null;
  if (typeof o.trial_start !== "number" || at === null || at - o.trial_start >= DAY_S) return null;
  return visitor.toLowerCase();
}

export interface WebhookDeps {
  secret: () => string | null;
  now: () => number;
  record: (e: Entitlement) => Promise<boolean>;
  current: (userId: string) => Promise<EntitlementState | null>;
  byCustomer: (customer: string) => Promise<EntitlementState | null>;
  chargeCustomer: (charge: string) => Promise<string | null>;
  patch: (userId: string, p: EntitlementPatch) => Promise<boolean>;
  gift?: (event: unknown) => Promise<HandlerResult | null>;
  trialEnding?: (t: TrialEnding) => Promise<boolean>;
  funnel?: (visitor: string, name: FunnelBillingStep) => Promise<void>;
  claimPaid?: (userId: string) => Promise<boolean>;
  cancelSubscription?: (subscription: string) => Promise<boolean>;
  markOffer?: (userId: string, offer: Offer) => Promise<void>;
  releaseOffer?: (userId: string, offer: Offer, sessionId: string | null) => Promise<void>;
  trialCanceled?: (t: TrialCancel) => Promise<boolean>;
}

async function emitPaid(deps: WebhookDeps, event: unknown, ent: Pick<Entitlement, "user_id">): Promise<void> {
  if (!deps.funnel) return;
  if (deps.claimPaid && !(await deps.claimPaid(ent.user_id))) return;
  await deps.funnel(funnelVisitor(event, ent), "paid");
}

export type FunnelBillingStep = "trial_cancel_d0" | "trial_start" | "paid";

export function billingStep(prev: EntitlementState | null, ent: Entitlement): "trial_start" | "paid" | null {
  if (ent.status === "trialing") return prev ? null : "trial_start";
  if (ent.status === "active") return prev?.status === "active" ? null : "paid";
  return null;
}

export function funnelVisitor(event: unknown, ent: Pick<Entitlement, "user_id">): string {
  const o = (((event as Obj)?.data as Obj | undefined)?.object ?? {}) as Obj;
  const v = str(((o.metadata ?? {}) as Obj).visitor);
  return (v && VISITOR_RE.test(v) ? v : ent.user_id).toLowerCase();
}

async function applyCustomerEvent(deps: WebhookDeps, ce: CustomerEvent, event: unknown): Promise<HandlerResult> {
  const customer = ce.customer ?? (ce.charge ? await deps.chargeCustomer(ce.charge) : null);
  const current = customer ? await deps.byCustomer(customer) : null;
  if (!current) return { status: 200, body: { received: true, ignored: true } };
  if (isStale(current, ce.patch)) return { status: 200, body: { received: true, stale: true } };
  if (ce.patch.status === "past_due" && !ACTIVE_STATUSES.has(current.status)) return { status: 200, body: { received: true, ignored: true } };
  if (!(await deps.patch(current.user_id, ce.patch))) return { status: 500, body: { error: "record_failed" } };
  if (ce.patch.status === "active" && current.status !== "active") await emitPaid(deps, event, current).catch(() => undefined);
  return { status: 200, body: { received: true, status: ce.patch.status } };
}

export function expiredOffer(event: unknown): { userId: string; sessionId: string; offer: Offer } | null {
  const e = (event && typeof event === "object" ? event : {}) as Obj;
  if (e.type !== "checkout.session.expired") return null;
  const object = ((e.data as Obj | undefined)?.object ?? {}) as Obj;
  const meta = (object.metadata ?? {}) as Obj;
  const userId = str(meta.user_id);
  const sessionId = str(object.id);
  const plan = meta.plan;
  return meta.product === "polingual" && isOffer(plan) && userId && sessionId ? { userId, sessionId, offer: plan } : null;
}

export async function handleWebhook(deps: WebhookDeps, payload: string, signature: string | null): Promise<HandlerResult> {
  const secret = deps.secret();
  if (!secret) return { status: 503, body: { error: "webhook_unavailable" } };
  if (!verifyStripeSignature(payload, signature, secret, Math.floor(deps.now() / 1000))) return { status: 400, body: { error: "bad_signature" } };
  let event: unknown;
  try {
    event = JSON.parse(payload);
  } catch {
    return { status: 400, body: { error: "bad_payload" } };
  }
  const ending = trialEndingFrom(event);
  if (ending) {
    if (deps.trialEnding && !(await deps.trialEnding(ending))) return { status: 500, body: { error: "reminder_failed" } };
    return { status: 200, body: { received: true, reminded: !!deps.trialEnding } };
  }
  const lapsed = expiredOffer(event);
  if (lapsed) {
    if (deps.releaseOffer) await deps.releaseOffer(lapsed.userId, DISCOUNT_KEY, lapsed.sessionId);
    return { status: 200, body: { received: true, released: !!deps.releaseOffer } };
  }
  const canceled = trialCancelFrom(event);
  if (canceled && deps.trialCanceled && !(await deps.trialCanceled(canceled))) return { status: 500, body: { error: "offer_failed" } };
  const d0 = dayZeroCancel(event);
  if (d0 && deps.funnel) await deps.funnel(d0, "trial_cancel_d0").catch(() => undefined);
  const ce = customerEventFrom(event);
  const sub = ce ? await applyCustomerEvent(deps, ce, event) : null;
  if (sub && sub.status !== 200) return sub;
  const gift = await deps.gift?.(event);
  if (gift) return gift;
  if (sub) return sub;
  const ent = entitlementFromEvent(event);
  if (!ent) return { status: 200, body: { received: true, ignored: true } };
  const type = (event as Obj).type;
  const fromCheckout = type === "checkout.session.completed" || type === "checkout.session.async_payment_succeeded";
  const before = await deps.current(ent.user_id);
  const stale = isStale(before, ent, fromCheckout);
  if (!stale && !(await deps.record(ent))) return { status: 500, body: { error: "record_failed" } };
  const step = stale ? null : billingStep(before, ent);
  if (step === "paid") await emitPaid(deps, event, ent).catch(() => undefined);
  else if (step && deps.funnel) await deps.funnel(funnelVisitor(event, ent), step).catch(() => undefined);
  const follow = fromCheckout ? await afterPurchase(deps, event, ent) : null;
  if (follow) return follow;
  return { status: 200, body: stale ? { received: true, stale: true } : { received: true, status: ent.status } };
}

export function replacesFrom(event: unknown): string | null {
  const o = (((event as Obj)?.data as Obj | undefined)?.object ?? {}) as Obj;
  const meta = (o.metadata ?? {}) as Obj;
  const r = str(meta.replaces);
  return r && r.startsWith("sub_") ? r : null;
}

async function afterPurchase(deps: WebhookDeps, event: unknown, ent: Entitlement): Promise<HandlerResult | null> {
  if (ent.status !== "active") return null;
  const replaced = replacesFrom(event);
  if (replaced && replaced !== ent.stripe_subscription && deps.cancelSubscription && !(await deps.cancelSubscription(replaced))) return { status: 500, body: { error: "cancel_failed" } };
  if (isOffer(ent.plan) && deps.markOffer) await deps.markOffer(ent.user_id, DISCOUNT_KEY);
  return null;
}

export interface PortalDeps {
  secretKey: () => string | null;
  userId: () => Promise<string | null>;
  customer: (userId: string) => Promise<string | null>;
  createPortal: (secretKey: string, form: URLSearchParams) => Promise<string | null>;
  returnUrl: string;
}

export async function handlePortal(deps: PortalDeps): Promise<HandlerResult> {
  const key = deps.secretKey();
  if (!key) return { status: 503, body: { error: "portal_unavailable" } };
  const uid = await deps.userId();
  if (!uid) return { status: 401, body: { error: "unauthorized" } };
  const customer = await deps.customer(uid);
  if (!customer) return { status: 404, body: { error: "no_web_subscription" } };
  const f = new URLSearchParams();
  f.set("customer", customer);
  f.set("return_url", deps.returnUrl);
  const url = await deps.createPortal(key, f);
  if (!url) return { status: 502, body: { error: "portal_failed" } };
  return { status: 200, body: { url } };
}
