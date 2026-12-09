import { OUTCOMES, TRACKS, getOutcome } from "../src/lib/academy/outcomes";
import { existsSync, readFileSync } from "node:fs";
import { join } from "node:path";
import { buildCredential, outcomeAlignments, selectEligible } from "../src/lib/academy/credential/build";
import { checkConsistency } from "../src/lib/academy/credential/consistency";
import type { ConceptSignal } from "@bucket-foundation/academy-shared/src/lib/academy/mastery";
import type { PublicProfile } from "@bucket-foundation/academy-shared/src/lib/academy/profile";
import { GET } from "../src/app/api/academy/outcomes/route";
import { goalLadder, goalOptions, payLabel } from "../src/lib/academy/outcomes/goal";

let failures = 0;
function check(cond: boolean, msg: string) {
  if (!cond) {
    failures++;
    console.error("FAIL", msg);
  }
}

const ids = OUTCOMES.map((o) => o.id);
check(new Set(ids).size === ids.length, "outcome ids unique");
check(OUTCOMES.length >= 15, "at least 15 outcomes");
for (const o of OUTCOMES) {
  check(o.sources.length > 0, `${o.id} has a source`);
  check(o.sources.every((u) => /^https:\/\//.test(u)), `${o.id} sources are https urls`);
  if (o.pay) check(/^https:\/\//.test(o.pay.source), `${o.id} pay has a source`);
}
const trackIds = TRACKS.map((t) => t.id);
check(new Set(trackIds).size === trackIds.length, "track ids unique");
for (const t of TRACKS) check(!!getOutcome(t.targetOutcome), `${t.id} target outcome resolves`);

const al = outcomeAlignments(["dele-a2", "missing", "dele-a2", "soa-exam-p"]);
check(al.length === 2, "alignments dedupe and skip unknown ids");
check(al[0].targetFramework === "CEFR" && al[0].targetCode === "A2", "dele alignment framework and code");
check(al[0].targetUrl === getOutcome("dele-a2")?.sources[0], "alignment url is first source");
check(al[1].targetCode === "SOA-P", "soa alignment code");
check(outcomeAlignments(undefined).length === 0, "no outcomes yields no alignment");

const opts = goalOptions();
check(opts[0].outcomeId === TRACKS[0].targetOutcome, "tracks listed first in goal options");
const outcomeOpts = opts.filter((o) => !o.outcomeId.startsWith("cert:"));
check(new Set(outcomeOpts.map((o) => o.outcomeId)).size === OUTCOMES.length && outcomeOpts.length === OUTCOMES.length, "goal options cover every outcome once");
const ladder = goalLadder("soa-exam-p");
check(ladder.length > 0 && ladder.every((r) => /^https:\/\//.test(r.url)), "ladder rows link to sources");
check(ladder.some((r) => r.url === getOutcome("soa-exam-p")?.pay?.source), "pay row links to pay source");
for (const o of OUTCOMES) for (const u of o.unlocks) check(/^https:\/\//.test(u.source), `${o.id} unlock ${u.id} has a source`);
const g = goalLadder("goethe-b1");
check(g.find((r) => r.label.startsWith("Opens"))?.url === getOutcome("goethe-b1")?.unlocks[0].source, "unlock row links to its own source");
check(g[0].url !== g[1].url, "level and unlock rows cite different sources");

check(goalLadder("missing").length === 0, "unknown goal yields empty ladder");

check(
  (getOutcome("soa-exam-p")?.pay && payLabel(getOutcome("soa-exam-p")!.pay!).includes("SOC 15-2011")) === true,
  "pay label names occupation SOC"
);
for (const o of OUTCOMES) {
  if (o.pay?.basis === "occupation-median") check(!!o.pay.soc, `${o.id} occupation median carries SOC`);
}

const track = TRACKS.find((t) => t.id === "es-construction-a2")!;
check(track.atomIds.length === 42 && new Set(track.atomIds).size === 42, "track lists 42 unique card ids");
const deckPath = join(process.cwd(), "learning/app/corpus/tracks/es-construction/es-construction-a2.json");
if (existsSync(deckPath)) {
  const deck = JSON.parse(readFileSync(deckPath, "utf8")) as { phrases: { id: string; outcomes?: string[] }[] };
  const deckIds = deck.phrases.map((p) => p.id);
  check(JSON.stringify(deckIds) === JSON.stringify(track.atomIds), "track atom ids match deck phrase ids");
  check(deck.phrases.every((p) => (p.outcomes || []).every((id) => !!getOutcome(id))), "deck outcome ids resolve");
}

const signal = {
  id: "x1", title: "Ohm law", shell: "nucleus", leverage: 1, started: true, mastery: 1, mastered: true,
  proficiency: 1, retention: 1, attempts: 5, depth: "derive", depthLabel: "Derive", retrievability: 0.9,
  daysSinceReview: 1, reps: 4,
} as unknown as ConceptSignal;
const profile = {
  handle: "h", displayName: null,
  branches: [{ branch: "physics", title: "Physics", concepts: [signal] }],
  totals: { branchesTouched: 1, conceptsStarted: 1, conceptsMastered: 1, deepestDepthLabel: "Derive", lastActivity: null },
} as unknown as PublicProfile;
const eligible = selectEligible(profile);
const cred = buildCredential({
  credentialId: "c1", handle: "h", displayName: null, profile, eligible,
  atomOutcomes: (b, id) => (b === "physics" && id === "x1" ? ["journeyman-electrician", "epa-608"] : undefined),
});
const ach = cred.credentialSubject.achievement[0];
check(ach.alignment[0].targetFramework === "Bucket Canon" && ach.alignment[0].targetCode === "physics/x1", "canon alignment stays first");
check(ach.alignment.length === 3, "outcome alignments appended");
check(ach.alignment[1].targetCode === "47-2111" && ach.alignment[2].targetCode === "49-9021", "outcome alignment order and codes");
const cons = checkConsistency(cred, profile);
check(cons.perConcept?.[0]?.code === "physics/x1" && cons.stillConsistent === true, "consistency reads canon alignment");
const plain = buildCredential({ credentialId: "c2", handle: "h", displayName: null, profile, eligible, atomOutcomes: () => undefined });
check(plain.credentialSubject.achievement[0].alignment.length === 1, "no outcomes keeps single canon alignment");

void (async () => {
  const res = GET();
  const body = (await res.json()) as { outcomes: unknown[]; tracks: unknown[] };
  check(body.outcomes.length === OUTCOMES.length && body.tracks.length === TRACKS.length, "route returns catalog");
  check(/max-age=\d+/.test(res.headers.get("cache-control") || ""), "route sets cache header");
  finish();
})();

for (const o of OUTCOMES) if (o.pay?.soc && o.pay.soc !== o.code && o.framework === "O*NET-SOC") {
  check(o.pay.socGroup === true && o.pay.soc.slice(0, 6) === o.code.slice(0, 6), `${o.id} pay SOC differs from its code and is marked as the enclosing group`);
  check(payLabel(o.pay).includes(`SOC ${o.pay.soc} group`), `${o.id} pay label names the SOC group`);
}
check(getOutcome("goethe-b2")?.unlocks[0].quote?.includes("level B2") === true, "B2 nurse recognition unlock quotes its source");
check(getOutcome("osha-10-spanish")?.unlocks.every((u) => !/supervis/.test(u.id)) === true, "OSHA 10 claims no supervision unlock");

function finish() {
if (failures) {
  console.error(`${failures} failure(s)`);
  process.exit(1);
}
console.log("academy outcomes: ok");
}
