export interface TeachTasl {
  title: string;
  author: string | string[];
  source: string;
  licence: string;
  licenceUrl: string | null;
  retrieved: string;
  changes: string[];
}

export interface TeachPackItem {
  id: string;
  kind: "lesson" | "practice";
  topic: { cert: string; domain: string; topic: string } | null;
  certs: string[];
  section: { url: string; title: string; heading: string | null };
  text: string;
  figureExclusions: [number, number][];
  tasl: TeachTasl;
  bySa: boolean;
  reviewedBy: string;
  reviewedAt: string;
}

export interface TeachPack {
  items: TeachPackItem[];
}

export function lessonText(item: TeachPackItem): string {
  let out = "";
  let at = 0;
  for (const [a, b] of [...item.figureExclusions].sort((x, y) => x[0] - y[0])) {
    out += item.text.slice(at, Math.max(at, a));
    at = Math.max(at, b);
  }
  return out + item.text.slice(at);
}

export function creditLine(item: TeachPackItem): string {
  const t = item.tasl;
  const author = Array.isArray(t.author) ? t.author.join(", ") : t.author;
  return `${t.title}. ${author}. ${t.source}. ${t.licence}${t.licenceUrl ? ` ${t.licenceUrl}` : ""}. Retrieved ${t.retrieved}. Changes: ${t.changes.join(", ")}.`;
}

export async function loadTeachPack(base = "/academy-app/corpus/teach-pack.json"): Promise<TeachPack> {
  const res = await fetch(base);
  if (!res.ok) return { items: [] };
  return (await res.json()) as TeachPack;
}
