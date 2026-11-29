import { readFileSync } from "node:fs";
import { join } from "node:path";
import { runInNewContext } from "node:vm";

let failures = 0;
function check(cond: boolean, msg: string) {
  if (!cond) {
    failures++;
    console.error("FAIL", msg);
  }
}

interface FakeNode {
  tag: string;
  className: string;
  innerHTML: string;
  textContent: string;
  children: FakeNode[];
  appendChild(n: FakeNode): FakeNode;
}
function node(tag: string): FakeNode {
  return {
    tag, className: "", innerHTML: "", textContent: "", children: [],
    appendChild(n) { this.children.push(n); return n; },
  };
}

const phrase = (id: string, category: string, situation?: string) => ({
  id, category, situation, outcomes: ["osha-10-spanish"], forms: { en: id, es: id + "-es" },
});
const tracks = [
  {
    id: "es-construction-a2", target: "es", label: "Construction", icon: "🦺",
    phrases: [
      phrase("a", "safety-ppe", "Bareheaded on site."), phrase("b", "safety-ppe"), phrase("c", "measurements"),
      phrase("d", "measurements"), phrase("e", "measurements"), phrase("f", "pay-hours"),
      phrase("g", "pay-hours"), { id: "h", category: "pay-hours", forms: { en: "h" } },
    ],
  },
  { id: "fr-x", target: "fr", label: "Other", phrases: [{ id: "z", category: "x", forms: { fr: "z" } }] },
];
const mastery: Record<string, number> = { "phrase:a": 0.9, "phrase:b": 0.2, "phrase:c": 0.8 };
const fetched: string[] = [];
let fetchOk = true;
const root: Record<string, unknown> = {
  __DuoBridge: {
    E: { cardFor: (id: string) => id in mastery, masteryFor: (id: string) => mastery[id] ?? 0 },
    allTracks: () => tracks,
  },
  __BUCKET_SUPABASE: { url: "", anonKey: "" },
  fetch: (url: string) => {
    fetched.push(url);
    return fetchOk
      ? Promise.resolve({ ok: true, json: () => Promise.resolve({ outcomes: [{ id: "x" }], tracks: [] }) })
      : Promise.resolve({ ok: false, status: 503 });
  },
};
const src = readFileSync(join(process.cwd(), "learning/app/js/duo.js"), "utf8");
runInNewContext(src, { window: root, document: { createElement: node }, fetch: root.fetch, localStorage: undefined, console });
const D = root.DuoLang as Record<string, (...a: unknown[]) => unknown>;

const units = D._trackUnits("es", 5) as { track: string; n: number; nodes: { ids: string[]; cardIds: string[] }[] }[];
check(units.length === 1 && units[0].track === "es-construction-a2", "trackUnits keeps tracks for the target only");
check(units[0].n === 5, "trackUnits numbers from n");
const ids = units[0].nodes.flatMap((n) => n.ids);
check(ids.length === 7 && !ids.includes("h"), "trackUnits drops phrases without a target form");
check(units[0].nodes.every((n) => n.cardIds.every((c, i) => c === "phrase:" + n.ids[i])), "trackUnits card ids are phrase ids");
check((D._trackUnits("de", 1) as unknown[]).length === 0, "no track yields no unit");

const line = D._situationLine(tracks[0].phrases[0]) as FakeNode;
check(line.className === "duo-situation" && line.textContent === "Bareheaded on site.", "situation line renders text");
check(D._situationLine(tracks[0].phrases[1]) === null, "no situation yields no line");

const r = D._readinessFor("osha-10-spanish") as { aligned: number; retained: number; percent: number; skills: { skill: string; percent: number }[] };
check(r.aligned === 7 && r.retained === 2 && r.percent === 29, "readiness counts retained aligned cards");
check(r.skills.map((s) => s.skill).join() === "measurements,pay-hours,safety-ppe", "readiness skills sorted");
check(r.skills[2].percent === 50 && r.skills[0].percent === 33, "readiness per skill percent");
check((D._readinessFor("none") as { aligned: number; percent: number }).percent === 0, "unaligned outcome reads 0");

const lad = D._outcomeLadder({ framework: "CEFR", levels: ["A2"], unlocks: [{ id: "spanish-nationality", source: "https://u" }], sources: ["https://s"] }) as { t: string; u: string }[];
check(lad[0].u === "https://s" && lad[1].u === "https://u" && lad[1].t === "Opens: spanish nationality", "unlock row links to its own source");

check(D._outcomesUrl() === "https://bucket.foundation/api/academy/outcomes", "outcomes url falls back to bucket.foundation off the web");
(root as Record<string, unknown>).location = { protocol: "http:", origin: "http://localhost:3000" };
check(D._outcomesUrl() === "http://localhost:3000/api/academy/outcomes", "outcomes url uses the page origin when served over http");
(root as Record<string, unknown>).location = { protocol: "capacitor:", origin: "capacitor://localhost" };
check(D._outcomesUrl() === "https://bucket.foundation/api/academy/outcomes", "outcomes url ignores non-web origins");
(root.__BUCKET_SUPABASE as Record<string, string>).apiBase = "https://x.test/";
check(D._outcomesUrl() === "https://x.test/api/academy/outcomes", "outcomes url honors apiBase");

void (async () => {
  fetchOk = false;
  const bad = (await D._loadOutcomes()) as { error?: string; outcomes: unknown[] };
  check(bad.error === "HTTP 503" && bad.outcomes.length === 0, "fetch failure surfaces an error");
  fetchOk = true;
  const good = (await D._loadOutcomes()) as { error?: string; outcomes: unknown[] };
  check(!good.error && good.outcomes.length === 1 && fetched.length === 2, "failed fetch is retried");
  if (failures) {
    console.error(`${failures} failure(s)`);
    process.exit(1);
  }
  console.log("academy duo: ok");
})();
