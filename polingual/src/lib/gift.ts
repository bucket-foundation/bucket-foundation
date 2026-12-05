import type { Metadata } from "next";
import { SITE } from "./facts";
import { pageMeta, type OgImage } from "./meta";
import { PLANS } from "./app/plans";
import { currentHolidaySeason } from "@/lib/holiday-season";

export type GiftLang = "en" | "es";
export const GIFT_LANGS: readonly GiftLang[] = ["en", "es"];
export const NOTE_MAX = 300;
export const NAME_MAX = 80;
export const FAMILY_SEATS = 6;
export type GiftKind = "yearly" | "family";

export type GiftTail = "" | "/redeem" | "/card";

export function giftPath(lang: GiftLang, tail: GiftTail = ""): string {
  return `${lang === "es" ? "/es" : ""}/gift${tail}`;
}

const EN = {
  metaTitle: "Give a year of Polingual",
  description: "Buy one year of Polingual on the web as a gift. We email the code on the day you pick.",
  title: "Give a year of Polingual",
  lede: "One year of Polingual on the web at polingual.com. You pay once. We email a gift code to the person you choose on the day you pick.",
  price: (p: string) => `${p}, paid once.`,
  kind: "Gift",
  kindYearly: (p: string) => `One year for one person, ${p}`,
  kindFamily: (p: string) => `Holiday gift: Family plan for life, up to ${FAMILY_SEATS} people, ${p}`,
  familyHint: `Paid once, no renewals. One code opens Polingual on the web for up to ${FAMILY_SEATS} family members, each with their own account.`,
  buyerEmail: "Your email",
  buyerHint: "Your receipt goes here.",
  recipientName: "Their name",
  recipientEmail: "Their email",
  note: "A short note",
  noteHint: `Optional, up to ${NOTE_MAX} characters.`,
  deliverOn: "Delivery date",
  deliverHint: "We send the gift email on this day, one hour or more after payment.",
  buy: "Buy the gift",
  sending: "Opening checkout",
  soon: "Gifts open soon",
  paid: "Thank you. Your receipt is in your inbox, and the gift email goes out on the day you picked.",
  termsFamily: `One code opens Polingual on the web for up to ${FAMILY_SEATS} people. The first person redeems it, then shares it with up to ${FAMILY_SEATS - 1} family members, each on their own account. It has no redeem deadline and no renewals. Refunds: support@polingual.com. A refund closes the code and ends access for every seat it opened.`,
  terms: "The code works once and has no redeem deadline. The year starts when it is redeemed at polingual.com. Refunds: support@polingual.com. A refund closes the code and ends the year it opened.",
  redeemMetaTitle: "Redeem a Polingual gift",
  cardMetaTitle: "Your Polingual gift card",
  redeemTitle: "Redeem your gift",
  redeemLede: "Sign in with your email, enter the code from your gift email, and your year of Polingual on the web starts today.",
  stepsLabel: "How to redeem",
  steps: ["Sign in with the email you want the gift on.", "Enter the 16-character code from your gift card. The link in the card fills it in.", "Open Polingual on the web at polingual.com/app and start learning.", `Family gift: share the code with up to ${FAMILY_SEATS - 1} family members. Each one signs in and enters it.`],
  code: "Gift code",
  redeem: "Redeem",
  redeeming: "Redeeming",
  signIn: { label: "Polingual gift", title: "Sign in to redeem", intro: "Use the email you want the gift on. We send a one-time code." },
  done: (day: string) => `Your gift is active until ${day}.`,
  doneForever: `Your Family plan for life is active. Share the code with up to ${FAMILY_SEATS - 1} family members so each can redeem it on their own account.`,
  open: "Start learning",
  errors: {
    bad_buyer_email: "Enter your email like name@example.com.",
    bad_recipient_email: "Enter their email like name@example.com.",
    bad_recipient_name: `Enter their name, up to ${NAME_MAX} characters.`,
    bad_note: `Keep the note under ${NOTE_MAX} characters.`,
    bad_delivery_date: "Pick a delivery date from today to one year out.",
    gifts_unavailable: "Gifts open soon.",
    too_many_requests: "Too many tries. Wait an hour and try again.",
    bad_code: "Enter the 16 characters from your gift email.",
    invalid: "That code did not match. Check your gift email.",
    used: "That code was already redeemed on another account.",
    expired: "That code has expired. Write to support@polingual.com.",
    void: "That gift was refunded, so the code is closed. Write to support@polingual.com.",
    subscribed: "You already have a Polingual subscription. Keep the code for later or pass it to a friend.",
    full: `All ${FAMILY_SEATS} places on this family gift are taken.`,
    bad_kind: "Pick a gift.",
    unauthorized: "Sign in first, then redeem.",
    offline: "No connection. Check your network and try again.",
    fallback: "That did not go through. Try again in a minute.",
  },
};

const ES: typeof EN = {
  metaTitle: "Regala un año de Polingual",
  description: "Compra un año de Polingual en la web como regalo. Enviamos el código el día que elijas.",
  title: "Regala un año de Polingual",
  lede: "Un año de Polingual en la web, en polingual.com. Pagas una vez. Enviamos un código de regalo a quien elijas, el día que elijas.",
  price: (p: string) => `${p}, un solo pago.`,
  kind: "Regalo",
  kindYearly: (p: string) => `Un año para una persona, ${p}`,
  kindFamily: (p: string) => `Regalo de fiestas: plan Familia de por vida, hasta ${FAMILY_SEATS} personas, ${p}`,
  familyHint: `Un solo pago, sin renovaciones. Un código abre Polingual en la web para hasta ${FAMILY_SEATS} familiares, cada uno con su propia cuenta.`,
  buyerEmail: "Tu correo",
  buyerHint: "Aquí llega tu recibo.",
  recipientName: "Su nombre",
  recipientEmail: "Su correo",
  note: "Una nota breve",
  noteHint: `Opcional, hasta ${NOTE_MAX} caracteres.`,
  deliverOn: "Fecha de entrega",
  deliverHint: "Enviamos el correo de regalo ese día, una hora o más después del pago.",
  buy: "Comprar el regalo",
  sending: "Abriendo el pago",
  soon: "Los regalos abren pronto",
  paid: "Gracias. Tu recibo está en tu correo y el regalo sale el día que elegiste.",
  termsFamily: `Un código abre Polingual en la web para hasta ${FAMILY_SEATS} personas. La primera persona lo canjea y luego lo comparte con hasta ${FAMILY_SEATS - 1} familiares, cada uno en su propia cuenta. No tiene fecha límite para canjearlo ni renovaciones. Reembolsos: support@polingual.com. Un reembolso cierra el código y termina el acceso de todas las plazas que abrió.`,
  terms: "El código sirve una vez y no tiene fecha límite para canjearlo. El año empieza cuando se canjea en polingual.com. Reembolsos: support@polingual.com. Un reembolso cierra el código y termina el año que abrió.",
  redeemMetaTitle: "Canjea un regalo de Polingual",
  cardMetaTitle: "Tu tarjeta de regalo de Polingual",
  redeemTitle: "Canjea tu regalo",
  redeemLede: "Inicia sesión con tu correo, escribe el código de tu correo de regalo y tu año de Polingual en la web empieza hoy.",
  stepsLabel: "Cómo canjearlo",
  steps: ["Inicia sesión con el correo donde quieres el regalo.", "Escribe el código de 16 caracteres de tu tarjeta. El enlace de la tarjeta lo completa.", "Abre Polingual en la web en polingual.com/app y empieza a aprender.", `Regalo Familia: comparte el código con hasta ${FAMILY_SEATS - 1} familiares. Cada uno inicia sesión y lo escribe.`],
  code: "Código de regalo",
  redeem: "Canjear",
  redeeming: "Canjeando",
  signIn: { label: "Regalo de Polingual", title: "Inicia sesión para canjear", intro: "Usa el correo donde quieres el regalo. Enviamos un código de un solo uso." },
  done: (day: string) => `Tu regalo está activo hasta el ${day}.`,
  doneForever: `Tu plan Familia de por vida está activo. Comparte el código con hasta ${FAMILY_SEATS - 1} familiares para que cada uno lo canjee en su propia cuenta.`,
  open: "Empezar a aprender",
  errors: {
    bad_buyer_email: "Escribe tu correo, como nombre@ejemplo.com.",
    bad_recipient_email: "Escribe su correo, como nombre@ejemplo.com.",
    bad_recipient_name: `Escribe su nombre, hasta ${NAME_MAX} caracteres.`,
    bad_note: `La nota admite hasta ${NOTE_MAX} caracteres.`,
    bad_delivery_date: "Elige una fecha entre hoy y un año.",
    gifts_unavailable: "Los regalos abren pronto.",
    too_many_requests: "Demasiados intentos. Espera una hora y prueba otra vez.",
    bad_code: "Escribe los 16 caracteres de tu correo de regalo.",
    invalid: "Ese código no coincide. Revisa tu correo de regalo.",
    used: "Ese código ya se canjeó en otra cuenta.",
    expired: "Ese código venció. Escribe a support@polingual.com.",
    void: "Ese regalo se reembolsó y el código quedó cerrado. Escribe a support@polingual.com.",
    subscribed: "Ya tienes una suscripción de Polingual. Guarda el código o dáselo a un amigo.",
    full: `Las ${FAMILY_SEATS} plazas de este regalo familiar ya están ocupadas.`,
    bad_kind: "Elige un regalo.",
    unauthorized: "Inicia sesión y luego canjea.",
    offline: "Sin conexión. Revisa tu red y prueba otra vez.",
    fallback: "No se completó. Prueba otra vez en un minuto.",
  },
};

export const FAMILY_VALUE_YEARS = 4;

export function familyYearly(): string {
  return PLANS.find((p) => p.id === "family")?.price ?? "";
}

export function familyValue(lang: GiftLang, yearly: string = familyYearly()): string | null {
  const n = Number(yearly.replace(/[^0-9.]/g, ""));
  if (!Number.isFinite(n) || n <= 0) return null;
  return new Intl.NumberFormat(lang === "es" ? "es-US" : "en-US", { style: "currency", currency: "USD", maximumFractionDigits: 0 }).format(Math.round(n * FAMILY_VALUE_YEARS));
}

export const HOLIDAY_GREETINGS: readonly { text: string; lang: string; dir?: "rtl" }[] = [
  { text: "Happy holidays", lang: "en" },
  { text: "Feliz Navidad", lang: "es" },
  { text: "חג חנוכה שמח", lang: "he", dir: "rtl" },
  { text: "Heri ya Kwanzaa", lang: "sw" },
  { text: "شب یلدا مبارک", lang: "fa", dir: "rtl" },
  { text: "冬至快乐", lang: "zh" },
  { text: "Joyeuses fêtes", lang: "fr" },
  { text: "С Новым годом", lang: "ru" },
  { text: "あけましておめでとう", lang: "ja" },
  { text: "Feliz Día de Reyes", lang: "es" },
];

const HOLIDAY_EN = {
  eyebrow: "Holiday gift card",
  title: "Give a language for life",
  lede: "Pick a gift and add a note. On the day you choose, we email them a holiday card with their code, a QR code and a printable copy.",
  familyName: "Family for life",
  familyValue: (value: string) => `${FAMILY_VALUE_YEARS} years of Family, a ${value} value.`,
  familyBasis: (p: string) => `Family is ${p} a year.`,
  familyPrice: (p: string) => `Yours for life: ${p}`,
  familySeats: `Up to ${FAMILY_SEATS} people, paid once, no renewals.`,
  yearlyName: "One year",
  yearlyPrice: (p: string) => `${p} for one person`,
  yearlySeats: "A full year of Polingual on the web.",
  choose: "Choose this gift",
  greetings: "Season's greetings in ten languages",
  ogAlt: "Give a language for life: a Polingual holiday gift card",
};

const HOLIDAY_ES: typeof HOLIDAY_EN = {
  eyebrow: "Tarjeta de regalo de fiestas",
  title: "Regala un idioma de por vida",
  lede: "Elige un regalo y añade una nota. El día que elijas, le enviamos una tarjeta de fiestas con su código, un código QR y una copia para imprimir.",
  familyName: "Familia de por vida",
  familyValue: (value: string) => `${FAMILY_VALUE_YEARS} años de Familia, un valor de ${value}.`,
  familyBasis: (p: string) => `Familia cuesta ${p} al año.`,
  familyPrice: (p: string) => `Tuyo de por vida: ${p}`,
  familySeats: `Hasta ${FAMILY_SEATS} personas, un solo pago, sin renovaciones.`,
  yearlyName: "Un año",
  yearlyPrice: (p: string) => `${p} para una persona`,
  yearlySeats: "Un año completo de Polingual en la web.",
  choose: "Elegir este regalo",
  greetings: "Felices fiestas en diez idiomas",
  ogAlt: "Regala un idioma de por vida: tarjeta de regalo de Polingual",
};

export type HolidayCopy = typeof HOLIDAY_EN;

export function holidayCopy(lang: GiftLang): HolidayCopy {
  return lang === "es" ? HOLIDAY_ES : HOLIDAY_EN;
}

export function giftOgImage(lang: GiftLang): OgImage {
  return { url: `${SITE}${lang === "es" ? "/es" : ""}/gift/og`, width: 1200, height: 630, type: "image/png", alt: holidayCopy(lang).ogAlt };
}

export type GiftCopy = typeof EN;

export function giftCopy(lang: GiftLang): GiftCopy {
  return lang === "es" ? ES : EN;
}

export function giftError(lang: GiftLang, code: string | undefined): string {
  const errors = giftCopy(lang).errors as Record<string, string>;
  return errors[code ?? ""] ?? errors.fallback;
}

export function giftMeta(lang: GiftLang, tail: GiftTail, holiday: boolean = currentHolidaySeason() !== null): Metadata {
  const c = giftCopy(lang);
  const title = tail === "/card" ? c.cardMetaTitle : tail ? c.redeemMetaTitle : c.metaTitle;
  return pageMeta({
    path: giftPath(lang, tail),
    title,
    documentTitle: `${title} | Polingual`,
    description: tail ? c.redeemLede : c.description,
    locale: lang === "es" ? "es_US" : "en_US",
    languages: { en: `${SITE}${giftPath("en", tail)}`, es: `${SITE}${giftPath("es", tail)}`, "x-default": `${SITE}${giftPath("en", tail)}` },
    noindex: tail !== "",
    ...(holiday && !tail ? { image: giftOgImage(lang) } : {}),
  });
}

export interface GiftStatus {
  open: boolean;
  price: string | null;
  family: string | null;
}

export const GIFT_CLOSED: GiftStatus = { open: false, price: null, family: null };

export async function loadGiftStatus(f: typeof fetch = fetch): Promise<GiftStatus> {
  try {
    const r = await f("/api/academy/gift", { cache: "no-store" });
    const b = (await r.json().catch(() => null)) as { open?: unknown; price?: unknown; family?: unknown } | null;
    if (!r.ok || b?.open !== true || typeof b.price !== "string" || !b.price) return GIFT_CLOSED;
    return { open: true, price: b.price, family: typeof b.family === "string" && b.family ? b.family : null };
  } catch {
    return GIFT_CLOSED;
  }
}

type Result<T> = { ok: true; value: T } | { ok: false; error: string };

async function post(f: typeof fetch, url: string, body: unknown, headers: Record<string, string> = {}): Promise<{ status: number; body: Record<string, unknown> } | null> {
  try {
    const r = await f(url, { method: "POST", headers: { "Content-Type": "application/json", ...headers }, body: JSON.stringify(body) });
    return { status: r.status, body: ((await r.json().catch(() => ({}))) ?? {}) as Record<string, unknown> };
  } catch {
    return null;
  }
}

export async function startGiftCheckout(form: Record<string, unknown>, lang: GiftLang, f: typeof fetch = fetch): Promise<Result<string>> {
  const r = await post(f, "/api/academy/gift/checkout", { ...form, locale: lang });
  if (!r) return { ok: false, error: giftError(lang, "offline") };
  if (r.status !== 200 || typeof r.body.url !== "string") return { ok: false, error: giftError(lang, typeof r.body.error === "string" ? r.body.error : undefined) };
  return { ok: true, value: r.body.url };
}

export async function redeemGift(code: string, token: string | null, lang: GiftLang, f: typeof fetch = fetch): Promise<Result<string | null>> {
  if (!token) return { ok: false, error: giftError(lang, "unauthorized") };
  const r = await post(f, "/api/academy/gift/redeem", { code }, { Authorization: `Bearer ${token}` });
  if (!r) return { ok: false, error: giftError(lang, "offline") };
  const outcome = typeof r.body.outcome === "string" ? r.body.outcome : typeof r.body.error === "string" ? r.body.error : undefined;
  if (r.status !== 200) return { ok: false, error: giftError(lang, outcome) };
  return { ok: true, value: typeof r.body.until === "string" ? r.body.until : null };
}

export function giftDone(until: string | null, lang: GiftLang): string {
  const day = giftDay(until, lang);
  return day ? giftCopy(lang).done(day) : giftCopy(lang).doneForever;
}

export function giftDay(iso: string | null, lang: GiftLang): string {
  if (!iso || !Number.isFinite(Date.parse(iso))) return "";
  return new Intl.DateTimeFormat(lang === "es" ? "es-US" : "en-US", { dateStyle: "long", timeZone: "UTC" }).format(new Date(iso));
}
