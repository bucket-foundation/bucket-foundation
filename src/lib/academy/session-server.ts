import { createHash } from "node:crypto";
import type { GoogleIdentity } from "./google-token";
import { forwardedClientIp, proxyVerdict, verifiedProxyIp } from "@bucket-foundation/academy-shared/src/lib/academy/proxy-ip";
import { isReviewDemoEmail, reviewCodeMatches, type ReviewDemo, type ReviewDemoOutcome } from "./review-demo";

const EMAIL_RE = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;
const WINDOW_S = 600;

export const SESSION_LIMITS = {
  otpEmail: 5,
  otpIp: 20,
  verifyEmail: 10,
  verifyIp: 40,
  reviewVerifyIp: 5,
  refreshIp: 120,
  deleteIp: 10,
  appleIp: 40,
  googleIp: 40,
  googleEmail: 10,
} as const;

export interface AuthSession {
  access_token: string;
  refresh_token: string;
  expires_at?: number;
  expires_in?: number;
  user?: { id: string; email_confirmed_at?: string | null; last_sign_in_at?: string | null };
}

export type AuthResult = { session: AuthSession | null; status: number | null };

export interface SessionDeps {
  enabled: () => boolean;
  configured: () => boolean;
  rateHit: (key: string, limit: number, windowSeconds: number) => Promise<boolean>;
  sendOtp: (email: string, redirectTo?: string, create?: boolean) => Promise<{ status: number | null }>;
  verifyOtp: (email: string, code: string) => Promise<AuthResult>;
  refresh: (refreshToken: string) => Promise<AuthResult>;
  signInWithApple: (token: string, nonce: string) => Promise<AuthResult>;
  appleAudiences?: () => string[];
  google?: {
    clientId: () => string | null;
    verify: (idToken: string, rawNonce: string, clientId: string) => Promise<GoogleIdentity | null>;
    signIn: (identity: GoogleIdentity) => Promise<AuthResult>;
  };
  linkAppleCode?: (userId: string, app: string, code: string) => Promise<void>;
  defer?: (work: Promise<unknown>) => void;
  linkBudgetMs?: number;
  deleteAccount: (accessToken: string) => Promise<{ status: number | null }>;
  now: () => number;
  reviewDemo?: {
    config: () => ReviewDemo | null;
    signIn: (email: string) => Promise<AuthResult>;
    log: (event: { outcome: ReviewDemoOutcome; ip: string }) => void;
  };
}

export type SessionResult = { status: number; body: Record<string, unknown> };

export function bearerToken(headers: Headers): string {
  const m = /^Bearer\s+(\S+)$/i.exec(headers.get("authorization") ?? "");
  return m ? m[1] : "";
}

export function clientIp(headers: Headers, proxy?: { secret?: string; now?: number }): string {
  return verifiedProxyIp(headers, proxy?.secret, proxy?.now ?? Date.now()) ?? forwardedClientIp(headers);
}

export function sessionClientIp(headers: Headers, proxy: { secret?: string; now?: number }): { ip: string } | { reject: SessionResult } {
  if (proxyVerdict(headers, proxy.secret, proxy.now ?? Date.now()) === "invalid") return { reject: { status: 400, body: { error: "bad_proxy_signature" } } };
  return { ip: clientIp(headers, proxy) };
}

export const APPLE_SIGNIN_REPLY_BUDGET_MS = 3000;

export const OTP_LOCKOUT_MESSAGE = "Bucket sent several codes to this email. Wait ten minutes and try again.";
export const GOOGLE_MISMATCH_MESSAGE = "This email belongs to a different Google account. Sign in with that Google account or use an email code.";
export const RATE_MESSAGE = "Too many tries from here. Wait ten minutes and try again.";

export const DEFAULT_APPLE_AUDIENCES = ["foundation.bucket.app", "com.polingual.app"];
export const APPLE_APPS = ["bucket", "polingual"];
export const GOOGLE_APPS = ["polingual"];

export function appleAudiences(raw: string | undefined): string[] {
  const list = (raw ?? "").split(",").map((v) => v.trim()).filter(Boolean);
  return list.length ? list : DEFAULT_APPLE_AUDIENCES;
}

export function appleTokenOk(idToken: string, rawNonce: string, audiences: string[]): boolean {
  const parts = idToken.split(".");
  if (parts.length !== 3 || !rawNonce) return false;
  try {
    const claims = JSON.parse(Buffer.from(parts[1], "base64url").toString("utf8")) as { nonce?: unknown; aud?: unknown };
    const auds = Array.isArray(claims.aud) ? claims.aud : [claims.aud];
    const audOk = auds.some((v) => typeof v === "string" && audiences.includes(v));
    return audOk && typeof claims.nonce === "string" && claims.nonce === createHash("sha256").update(rawNonce).digest("hex");
  } catch {
    return false;
  }
}

export const APP_REDIRECTS: Record<string, string> = { polingual: "https://polingual.com/" };

const hashed = (v: string) => createHash("sha256").update(v.toLowerCase()).digest("hex").slice(0, 32);

const FIRST_SIGN_IN_WINDOW_MS = 60_000;

export function firstSignIn(user: AuthSession["user"]): boolean {
  const confirmed = Date.parse(user?.email_confirmed_at ?? "");
  const signedIn = Date.parse(user?.last_sign_in_at ?? "");
  return Number.isFinite(confirmed) && Number.isFinite(signedIn) && Math.abs(signedIn - confirmed) <= FIRST_SIGN_IN_WINDOW_MS;
}

export function createSessionHandler(deps: SessionDeps) {
  const tokens = (s: AuthSession) => ({
    access_token: s.access_token,
    refresh_token: s.refresh_token,
    expires_at: s.expires_at ?? Math.floor(deps.now() / 1000) + (s.expires_in ?? 3600),
    user_id: s.user?.id ?? null,
    new_account: firstSignIn(s.user),
  });

  async function within(keys: [string, number][]): Promise<boolean> {
    for (const [key, limit] of keys) if (!(await deps.rateHit(key, limit, WINDOW_S))) return false;
    return true;
  }

  return async function handle(body: unknown, ip: string, bearer = ""): Promise<SessionResult> {
    const b0 = (body && typeof body === "object" ? body : {}) as Record<string, unknown>;
    if (b0.action === "delete_account") {
      if (!deps.configured()) return { status: 503, body: { error: "sync_unavailable" } };
      if (!bearer || bearer.length > 4096) return { status: 401, body: { error: "revoked" } };
      if (!(await within([[`delete:ip:${ip}`, SESSION_LIMITS.deleteIp]]))) return { status: 429, body: { error: "too_many_requests" } };
      const r = await deps.deleteAccount(bearer);
      if (r.status === null) return { status: 200, body: { ok: true } };
      if (r.status === 401 || r.status === 403) return { status: 401, body: { error: "revoked" } };
      return { status: 502, body: { error: "delete_failed" } };
    }
    if (!deps.enabled()) return { status: 503, body: { error: "review_log_disabled" } };
    if (!deps.configured()) return { status: 503, body: { error: "sync_unavailable" } };
    const b = (body && typeof body === "object" ? body : {}) as Record<string, unknown>;
    const email = typeof b.email === "string" ? b.email.trim() : "";
    const demo = deps.reviewDemo?.config() ?? null;
    const reviewer = demo !== null && isReviewDemoEmail(email, demo) ? demo : null;
    const logReview = (outcome: ReviewDemoOutcome) => deps.reviewDemo?.log({ outcome, ip: hashed(ip) });

    if (b.action === "otp") {
      if (!EMAIL_RE.test(email)) return { status: 400, body: { error: "bad_email" } };
      if (!(await within([[`otp:ip:${ip}`, SESSION_LIMITS.otpIp]]))) return { status: 429, body: { error: "too_many_requests", message: RATE_MESSAGE } };
      if (!reviewer && !(await within([[`otp:email:${hashed(email)}`, SESSION_LIMITS.otpEmail]]))) return { status: 429, body: { error: "too_many_requests", message: OTP_LOCKOUT_MESSAGE } };
      if (reviewer) {
        logReview("code_requested");
        return { status: 200, body: { ok: true } };
      }
      const redirectTo = typeof b.app === "string" && Object.hasOwn(APP_REDIRECTS, b.app) ? APP_REDIRECTS[b.app] : undefined;
      const r = b.create === false ? await deps.sendOtp(email, redirectTo, false) : redirectTo ? await deps.sendOtp(email, redirectTo) : await deps.sendOtp(email);
      if (r.status === 429) return { status: 429, body: { error: "too_many_requests" } };
      return r.status === null ? { status: 200, body: { ok: true } } : { status: 400, body: { error: "send_failed" } };
    }

    if (b.action === "verify") {
      const code = typeof b.code === "string" ? b.code.trim() : "";
      if (!EMAIL_RE.test(email) || !/^\d{6,10}$/.test(code)) return { status: 400, body: { error: "bad_code" } };
      const second: [string, number] = reviewer ? [`verify:review:ip:${ip}`, SESSION_LIMITS.reviewVerifyIp] : [`verify:email:${hashed(email)}`, SESSION_LIMITS.verifyEmail];
      if (!(await within([[`verify:ip:${ip}`, SESSION_LIMITS.verifyIp], second]))) {
        if (reviewer) logReview("rate_limited");
        return { status: 429, body: { error: "too_many_requests" } };
      }
      if (reviewer && deps.reviewDemo) {
        if (!reviewCodeMatches(code, reviewer.code)) {
          logReview("bad_code");
          return { status: 400, body: { error: "bad_code" } };
        }
        const minted = await deps.reviewDemo.signIn(reviewer.email);
        logReview(minted.session ? "signed_in" : "sign_in_failed");
        return minted.session ? { status: 200, body: tokens(minted.session) } : { status: 400, body: { error: "bad_code" } };
      }
      const r = await deps.verifyOtp(email, code);
      if (r.status === 429) return { status: 429, body: { error: "too_many_requests" } };
      return r.session ? { status: 200, body: tokens(r.session) } : { status: 400, body: { error: "bad_code" } };
    }

    if (b.action === "apple") {
      const token = typeof b.id_token === "string" ? b.id_token : "";
      const nonce = typeof b.nonce === "string" ? b.nonce : "";
      const app = b.app === undefined ? "bucket" : b.app;
      if (!token || token.length > 8192 || !nonce || nonce.length > 512 || typeof app !== "string" || !APPLE_APPS.includes(app)) return { status: 400, body: { error: "bad_request" } };
      if (!(await within([[`apple:ip:${ip}`, SESSION_LIMITS.appleIp]]))) return { status: 429, body: { error: "too_many_requests" } };
      if (!appleTokenOk(token, nonce, deps.appleAudiences?.() ?? DEFAULT_APPLE_AUDIENCES)) return { status: 401, body: { error: "bad_token" } };
      const code = typeof b.authorization_code === "string" && b.authorization_code.length <= 1024 ? b.authorization_code : "";
      const r = await deps.signInWithApple(token, nonce);
      if (r.session) {
        const userId = r.session.user?.id;
        if (code && userId && deps.linkAppleCode) {
          const job = deps.linkAppleCode(userId, app, code).then(
            () => "done" as const,
            (e: unknown) => (console.error("apple code exchange", e instanceof Error ? e.message : e), "failed" as const),
          );
          let timer: ReturnType<typeof setTimeout> | undefined;
          const late = new Promise<"late">((resolve) => (timer = setTimeout(() => resolve("late"), deps.linkBudgetMs ?? APPLE_SIGNIN_REPLY_BUDGET_MS)));
          const first = await Promise.race([job, late]);
          clearTimeout(timer);
          if (first === "late") deps.defer?.(job);
        }
        return { status: 200, body: tokens(r.session) };
      }
      if (r.status === 429) return { status: 429, body: { error: "too_many_requests" } };
      if (r.status === null || r.status >= 500) return { status: 502, body: { error: "apple_failed" } };
      return { status: 401, body: { error: "bad_token" } };
    }

    if (b.action === "google") {
      const token = typeof b.id_token === "string" ? b.id_token : "";
      const nonce = typeof b.nonce === "string" ? b.nonce : "";
      const app = b.app === undefined ? "polingual" : b.app;
      if (!token || token.length > 8192 || !nonce || nonce.length > 512 || typeof app !== "string" || !GOOGLE_APPS.includes(app)) return { status: 400, body: { error: "bad_request" } };
      const clientId = deps.google?.clientId() ?? null;
      if (!deps.google || !clientId) return { status: 503, body: { error: "google_unavailable" } };
      if (!(await within([[`google:ip:${ip}`, SESSION_LIMITS.googleIp]]))) return { status: 429, body: { error: "too_many_requests" } };
      const who = await deps.google.verify(token, nonce, clientId);
      if (!who) return { status: 401, body: { error: "bad_token" } };
      if (!(await within([[`google:email:${hashed(who.email)}`, SESSION_LIMITS.googleEmail]]))) return { status: 429, body: { error: "too_many_requests", message: RATE_MESSAGE } };
      const r = await deps.google.signIn(who);
      if (r.session) return { status: 200, body: tokens(r.session) };
      if (r.status === 409) return { status: 409, body: { error: "google_account_mismatch", message: GOOGLE_MISMATCH_MESSAGE } };
      if (r.status === 429) return { status: 429, body: { error: "too_many_requests" } };
      return { status: 502, body: { error: "google_failed" } };
    }

    if (b.action === "refresh") {
      const rt = typeof b.refresh_token === "string" ? b.refresh_token : "";
      if (!rt || rt.length > 512) return { status: 400, body: { error: "bad_request" } };
      if (!(await within([[`refresh:ip:${ip}`, SESSION_LIMITS.refreshIp]]))) return { status: 429, body: { error: "too_many_requests" } };
      const r = await deps.refresh(rt);
      if (r.session) return { status: 200, body: tokens(r.session) };
      if (r.status === 400 || r.status === 401 || r.status === 403) return { status: 401, body: { error: "revoked" } };
      if (r.status === 429) return { status: 429, body: { error: "too_many_requests" } };
      return { status: 502, body: { error: "refresh_failed" } };
    }

    return { status: 400, body: { error: "bad_request" } };
  };
}
