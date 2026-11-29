import { existsSync, readFileSync } from "node:fs";
import { join } from "node:path";
import { CERT_GRAPH } from "../src/lib/academy/certgraph";
import { certPage, certRungs, type Waiver } from "../src/lib/academy/certgraph/pages";

let failures = 0;
function check(cond: boolean, msg: string) {
  if (!cond) {
    failures++;
    console.error("FAIL", msg);
  }
}

type Match = { kind: string; id: string; score: number | null; provenance: string; licence?: string };
type Topic = { name: string; weight: number | null; coveredBy: string[]; matches: Match[] };
type Rec = { status: string; provenance?: string; topics?: number; weightBasis?: string | null; topicPct?: Record<string, number | null>; weightPct?: Record<string, number | null> | null; topicList?: Topic[] };
type Doc = { certs: Record<string, Rec>; gaps: { topic: string; certCount: number; jobCount: number; certs: string[]; language: boolean }[]; precision: unknown };

const root = process.cwd();
const doc = JSON.parse(readFileSync(join(root, "data/certgraph/coverage.json"), "utf8")) as Doc;
const usable = new Set<string>();
const zlib = require("node:zlib") as typeof import("node:zlib");
for (const f of ["federal", "libretexts", "openstax", "open-textbook-library", "wikimedia"]) {
  const p = join(root, "data/opensources/index", `${f}.jsonl.gz`);
  if (!existsSync(p)) continue;
  for (const line of zlib.gunzipSync(readFileSync(p)).toString("utf8").split("\n")) {
    if (!line) continue;
    const r = JSON.parse(line) as { sourceId: string; usable: boolean };
    if (r.usable) usable.add(r.sourceId);
  }
}

check(Object.keys(doc.certs).length === CERT_GRAPH.certs.length, "every cert has a coverage record");
for (const c of CERT_GRAPH.certs) {
  const r = doc.certs[c.id];
  const bp = JSON.parse(readFileSync(join(root, "data/certgraph/blueprints", `${c.id}.json`), "utf8")) as { provenance: string; domains: unknown[] };
  const outlined = (bp.provenance === "fetched" || bp.provenance === "framework-mapped") && bp.domains.length > 0;
  const summary = (c as unknown as { coverage?: { status: string; topicPct?: number } }).coverage;
  if (!outlined) {
    check(r.status === "no outline" && r.topicPct === undefined, `${c.id} without outline carries no coverage number`);
    check(summary?.status === "no outline" && summary.topicPct === undefined, `${c.id} graph summary says no outline`);
    continue;
  }
  check(r.status === "outline" && (r.topics ?? 0) > 0, `${c.id} outline has topics`);
  const hiddenNumbers = (doc as unknown as { display?: { numbersShown: boolean } }).display?.numbersShown === false;
  check(summary?.status === "outline" && (hiddenNumbers ? summary.topicPct === undefined && (summary as { numbers?: string }).numbers === "hidden" : summary.topicPct === r.topicPct?.any), `${c.id} graph summary matches coverage`);
  const tp = r.topicPct!;
  check(Math.abs((tp.any ?? 0) + (tp.none ?? 0) - 100) < 0.2, `${c.id} covered and uncovered topic shares sum to 100`);
  if (r.weightPct) {
    check(r.weightBasis === "weightPct" || r.weightBasis === "weightRange-midpoint", `${c.id} weight basis flagged`);
    check(Math.abs((r.weightPct.any ?? 0) + (r.weightPct.none ?? 0) - 100) < 0.5, `${c.id} weight shares sum to 100`);
  }
  for (const t of r.topicList ?? []) {
    check(t.coveredBy.length === new Set(t.matches.map((m) => m.kind)).size, `${c.id} ${t.name} coveredBy matches kinds`);
    for (const m of t.matches) {
      check(["atom", "open-section", "pack", "track"].includes(m.kind) && m.provenance === "editorial", `${c.id} match kind and provenance valid`);
      if (m.kind === "open-section") check(usable.has(m.id), `${c.id} open section ${m.id} is licence-usable`);
      if (bp.provenance === "fetched") check(m.kind === "atom" || m.kind === "open-section", `${c.id} non-language outline uses atoms or sections`);
    }
  }
}
for (const g of doc.gaps) check(g.certCount === g.certs.length && !/last updated/i.test(g.topic), `gap ${g.topic} counts its certs and is no boilerplate`);
for (let i = 1; i < doc.gaps.length; i++) {
  const a = doc.gaps[i - 1];
  const b = doc.gaps[i];
  check(a.certCount > b.certCount || (a.certCount === b.certCount && a.jobCount >= b.jobCount), "gaps ranked by certs then jobs");
}
const { execFileSync } = require("node:child_process") as typeof import("node:child_process");
const gold = JSON.parse(execFileSync("python3", ["scripts/certgraph-coverage.py", "--gold"], { cwd: root, encoding: "utf8", maxBuffer: 1 << 24 })) as { precision: number; recall: number; precisionItemsProduced: number; recallItems: number; holdout: { precision: number | null; recall: number | null; matchesStillProduced: number; recallItems: number } };
const goldDoc = JSON.parse(readFileSync(join(root, "data/certgraph/coverage-gold.json"), "utf8")) as { precision: unknown[]; recall: unknown[] };
check(goldDoc.precision.length >= 60 && goldDoc.recall.length >= 20, "gold file holds 60+ precision labels and 20+ recall cases");
check(gold.precisionItemsProduced >= 30 && gold.precision >= 0.85, `matcher precision on gold ${gold.precision} at least 0.85`);
const display = (doc as unknown as { display: { numbersShown: boolean; knownFailures: Waiver[] } }).display;
for (const w of display.knownFailures) {
  check(typeof w.gate === "string" && /^(gold|holdoutV2)\.(precision|recall)$/.test(w.gate), `waiver gate ${w.gate} named`);
  check(typeof w.floor === "number" && (w.measured === null || (typeof w.measured === "number" && w.measured < w.floor)), `waiver ${w.gate} measured below its floor`);
  check(w.reason.length > 10 && /^\d{4}-\d{2}-\d{2}$/.test(w.date), `waiver ${w.gate} has a reason and a date`);
}
check(display.numbersShown === (display.knownFailures.length === 0), "numbers show only with no waiver");
const goldRecallKnownFailure = display.knownFailures.some((f) => f.gate === "gold.recall");
if (goldRecallKnownFailure) check(!display.numbersShown && gold.recall < 0.6, `gold recall ${gold.recall} below 0.6 is a known failure and hides the numbers`);
else check(gold.recall >= 0.6, `matcher recall on gold ${gold.recall} at least 0.6`);
const v2 = (gold as unknown as { holdoutV2: { floors: { precision: number; recall: number; setBeforeLabelling: boolean }; precision: number | null; recall: number | null; floorsMet: boolean; labelledMatchesStillProduced: number } }).holdoutV2;
const v2doc = JSON.parse(readFileSync(join(root, "data/certgraph/coverage-holdout-v2.json"), "utf8")) as { matches: { correct: boolean | null }[]; uncovered: { sectionExists: boolean | null }[]; floors: { setBeforeLabelling: boolean } };
check(JSON.stringify(v2doc.floors) === JSON.stringify({ precision: 0.85, recall: 0.5, setBeforeLabelling: true }), "holdout v2 floors are the preregistered ones");
check(display.numbersShown === (v2.floorsMet && gold.precision >= 0.85 && gold.recall >= 0.6), "numbers show only when every floor is met");
if (!display.numbersShown) {
  for (const c of CERT_GRAPH.certs) {
    const p = certPage(c.id);
    if (!p) continue;
    check(p.coverage === null, `${c.id} page shows no coverage percentage`);
    const props = JSON.stringify(p);
    check(!/"(topicPct|weightPct|coveredCount|covered)"/.test(props), `${c.id} page props carry no coverage numbers`);
    if (p.outline) check(p.coverageHidden, `${c.id} page lists sources under the hidden-numbers heading`);
    const g = (c as unknown as { coverage?: Record<string, unknown> }).coverage ?? {};
    check(!("topicPct" in g) && !("weightPct" in g), `${c.id} explorer summary carries no numbers`);
  }
  const r = certRungs();
  check(!r.numbersShown && [...r.L1, ...r.L2].every((x) => x.topicPct === null), "ladder rungs carry no percentages");
  const rungsFile = JSON.parse(readFileSync(join(root, "src/lib/academy/certgraph/cert-rungs.json"), "utf8")) as { numbersShown: boolean; L1: { topicPct: number | null }[]; L2: { topicPct: number | null }[] };
  check(!rungsFile.numbersShown && [...rungsFile.L1, ...rungsFile.L2].every((x) => x.topicPct === null), "built rungs file carries no percentages");
}
check(v2doc.matches.length === 40 && v2doc.uncovered.length === 25 && v2doc.floors.setBeforeLabelling, "holdout v2 holds 40 matches, 25 uncovered topics and preregistered floors");
check(v2doc.matches.every((m) => typeof m.correct === "boolean") && v2doc.uncovered.every((u) => typeof u.sectionExists === "boolean"), "holdout v2 fully labelled");
check(!!v2 && v2.floorsMet === ((v2.precision ?? 0) >= v2.floors.precision && (v2.recall ?? 0) >= v2.floors.recall), "holdout v2 floor result reported as measured");
const hold = JSON.parse(readFileSync(join(root, "data/certgraph/coverage-holdout.json"), "utf8")) as { matches: unknown[]; uncovered: unknown[] };
check(hold.matches.length >= 40 && hold.uncovered.length >= 25, "holdout holds 40 matches and 25 uncovered topics");
check(gold.holdout.matchesStillProduced >= 10 && (gold.holdout.precision ?? 0) >= 0.85, `holdout precision ${gold.holdout.precision} at least 0.85`);
check((gold.holdout.recall ?? 0) >= 0.3, `holdout recall ${gold.holdout.recall} at least 0.3`);
const meta = doc as unknown as { status?: string; evidence?: { goldTunedOnOwnLabels?: boolean } };
check(meta.status === "estimate" && meta.evidence?.goldTunedOnOwnLabels === true, "coverage is labelled an estimate with its evidence");
const lang = Object.entries(doc.certs).filter(([, r]) => r.provenance === "framework-mapped");
check(lang.length > 0 && lang.some(([, r]) => (r.topicPct?.pack ?? 0) > 0), "CEFR descriptors reach Polingual packs");

if (failures) {
  console.error(`${failures} coverage checks failed`);
  process.exit(1);
}
console.log("certgraph coverage ok");
