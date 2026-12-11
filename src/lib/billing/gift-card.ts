export type GiftCardLocale = "en" | "es";
export type GiftCardKind = "yearly" | "family";

export interface GiftCardData {
  code: string;
  to: string;
  from: string;
  note: string | null;
  kind: GiftCardKind;
  locale: GiftCardLocale;
  holiday: boolean;
}

export const CARD_GREETINGS: readonly { text: string; lang: string; dir?: "rtl" }[] = [
  { text: "Happy holidays", lang: "en" },
  { text: "Feliz Navidad", lang: "es" },
  { text: "חג חנוכה שמח", lang: "he", dir: "rtl" },
  { text: "Heri ya Kwanzaa", lang: "sw" },
  { text: "شب یلدا مبارک", lang: "fa", dir: "rtl" },
  { text: "新年快乐", lang: "zh" },
];

export const CARD_COPY = {
  en: {
    title: (kind: GiftCardKind) => (kind === "family" ? "A language for life" : "A year of languages"),
    plan: (kind: GiftCardKind, seats: number) => (kind === "family" ? `Polingual Family for life, for up to ${seats} people` : "One year of Polingual on the web"),
    to: (name: string) => `For ${name}`,
    from: (from: string) => `From ${from}`,
    codeLabel: "Your gift code",
    scan: "Scan to redeem",
    redeem: "Redeem your gift",
    print: "Print or save this card",
    printButton: "Print or save as PDF",
    redeemAt: "Redeem at polingual.com/gift/redeem",
    missing: "This card link is missing its code. Open the link from your gift email again.",
  },
  es: {
    title: (kind: GiftCardKind) => (kind === "family" ? "Un idioma de por vida" : "Un año de idiomas"),
    plan: (kind: GiftCardKind, seats: number) => (kind === "family" ? `Polingual Familia de por vida, para hasta ${seats} personas` : "Un año de Polingual en la web"),
    to: (name: string) => `Para ${name}`,
    from: (from: string) => `De ${from}`,
    codeLabel: "Tu código de regalo",
    scan: "Escanea para canjear",
    redeem: "Canjear tu regalo",
    print: "Imprime o guarda esta tarjeta",
    printButton: "Imprimir o guardar como PDF",
    redeemAt: "Canjéalo en polingual.com/es/gift/redeem",
    missing: "A este enlace le falta el código. Abre otra vez el enlace de tu correo de regalo.",
  },
} as const;

export function giftCardHash(d: GiftCardData): string {
  const p = new URLSearchParams({ c: d.code, t: d.to, f: d.from, k: d.kind, l: d.locale });
  if (d.note) p.set("n", d.note);
  if (d.holiday) p.set("h", "1");
  return p.toString();
}

export function giftCardUrl(site: string, d: GiftCardData): string {
  return `${site}${d.locale === "es" ? "/es" : ""}/gift/card#${giftCardHash(d)}`;
}

export function parseGiftCardHash(hash: string): GiftCardData | null {
  const p = new URLSearchParams(hash.replace(/^#/, ""));
  const code = (p.get("c") ?? "").toUpperCase().replace(/[^A-Z0-9-]/g, "");
  if (!/^[A-Z0-9]{4}(-?[A-Z0-9]{4}){3}$/.test(code)) return null;
  return {
    code,
    to: (p.get("t") ?? "").slice(0, 80),
    from: (p.get("f") ?? "").slice(0, 254),
    note: p.get("n")?.slice(0, 300) || null,
    kind: p.get("k") === "family" ? "family" : "yearly",
    locale: p.get("l") === "es" ? "es" : "en",
    holiday: p.get("h") === "1",
  };
}

export function qrRuns(row: boolean[]): { dark: boolean; span: number }[] {
  const runs: { dark: boolean; span: number }[] = [];
  for (const dark of row) {
    const last = runs[runs.length - 1];
    if (last && last.dark === dark) last.span++;
    else runs.push({ dark, span: 1 });
  }
  return runs;
}
