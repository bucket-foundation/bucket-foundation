import { existsSync, readFileSync } from "node:fs";
import path from "node:path";
import { gunzipSync } from "node:zlib";

const DIR = path.join(process.cwd(), "src/lib/academy/polyboard-words");
const cache = new Map<string, Set<string> | null>();

function file(lang: string): string | null {
  return /^[a-z]{2,3}$/.test(lang) ? path.join(DIR, `${lang}.txt.gz`) : null;
}

export function wordSet(lang: string): Set<string> | null {
  if (cache.has(lang)) return cache.get(lang) ?? null;
  const f = file(lang);
  const set = f && existsSync(f) ? new Set(gunzipSync(readFileSync(f)).toString("utf8").split("\n")) : null;
  cache.set(lang, set);
  return set;
}

export function boardLang(lang: string): boolean {
  const f = file(lang);
  return Boolean(f && existsSync(f));
}

export function knownWord(word: string, lang: string): boolean {
  return wordSet(lang)?.has(word) ?? false;
}
