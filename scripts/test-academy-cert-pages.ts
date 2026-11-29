import "./lib/css-stub";
import { existsSync, readFileSync } from "node:fs";
import { join } from "node:path";
import { CERT_GRAPH } from "../src/lib/academy/certgraph";
import { certIds, certPage, certRungs, certSummaries, canonLinkRows, foundationsForTopic, payForSoc, precisionRange } from "../src/lib/academy/certgraph/pages";
import { getBranch } from "../src/lib/canon";
import * as React from "react";
import { renderToStaticMarkup } from "react-dom/server";
import CertView from "../src/app/academy/certifications/[id]/page";
import TopicList from "../src/app/academy/certifications/TopicList";
import { CertPathView } from "../src/app/research-os/(app)/learn/CertGoalPath";
import { GET as pathJson } from "../src/app/academy/certifications/[id]/path.json/route";
import { certFromGoal, certGoalId, goalLadder, goalOptions, isGoal } from "../src/lib/academy/outcomes/goal";
import { shareAlike } from "../src/app/academy/certifications/Credits";

let failures = 0;
function check(cond: boolean, msg: string) {
  if (!cond) {
    failures++;
    console.error("FAIL", msg);
  }
}

const ids = certIds();
check(ids.length === CERT_GRAPH.certs.length, "one page per cert");
check(ids.every((id) => certPage(id) !== null), "every cert id builds a page");
check(certPage("no-such-cert") === null, "unknown id returns null");

const ap = certPage("ap-physics-1")!;
check(!!ap.outline && ap.outline.domains.length > 0, "AP Physics 1 has an outline");
check(ap.outline!.domains.some((d) => d.weight !== null), "AP Physics 1 domains carry weights");
check(!!ap.outline!.sourceUrl && !!ap.outline!.fetchedAt, "outline carries source and fetch date");
check(ap.coverageHidden ? ap.coverage === null : !!ap.coverage && ap.coverage.status === "estimate", "coverage is an estimate or hidden behind the floors");
check(ap.studyPath.length > 0, "AP Physics 1 has a study path");
check(ap.studyPath.every((s) => s.url.startsWith("https://") || s.url.startsWith("/research-os/learn")), "study path links resolve to lessons or open sections");
check(ap.studyPath.filter((s) => s.kind === "open-section").every((s) => !!s.licence), "open sections carry a licence");
check(ap.licences.length > 0, "AP Physics 1 lists open-section licences");

const fe = certPage("ncees-fe-mechanical")!;
check(fe.outline === null && fe.coverage === null, "FE Mechanical has no published outline");
check(fe.jobs.length > 0 && fe.jobs.every((j) => /^\d{2}-\d{4}$/.test(j.soc)), "FE Mechanical jobs carry SOC codes");

const dele = certPage("dele")!;
check(dele.stage === "language" && dele.levels.some((l) => l.label === "CEFR B2"), "DELE lists CEFR B2");
check(dele.levelProvenance === "sourced" && !!dele.levelSource, "DELE level provenance is sourced");
check(dele.usesPolingual, "DELE credits Polingual data");

const outlined = ids.filter((id) => certPage(id)!.outline).length;
const cov = JSON.parse(readFileSync(join(__dirname, "../data/certgraph/coverage.json"), "utf8"));
check(outlined <= cov.totals.outline, `outlined pages ${outlined} within coverage total ${cov.totals.outline}`);

const p = precisionRange();
check(p.low > 0 && p.low <= p.high && p.high <= 1, "precision range is a valid interval");

const group = payForSoc("45-2091");
check(group !== null && !!group.socGroup, "group pay applies to member SOC codes");
check(payForSoc("99-9999") === null, "no pay for unknown SOC");

check(certFromGoal(certGoalId("dele")) === "dele" && isGoal(certGoalId("dele")), "cert goal round trip");
check(certFromGoal("cert:Bad Id") === null && !isGoal("cert:Bad Id"), "malformed cert goal rejected");
check(ids.every((id) => certFromGoal(certGoalId(id)) === id), "every cert id is a valid goal");
check(goalLadder(certGoalId("dele"), "DELE")[0]?.url === "/academy/certifications/dele" && goalLadder(certGoalId("dele"), "DELE")[0]?.label.includes("DELE"), "cert goal ladder links the cert page");
check(goalOptions({ id: certGoalId("ap-physics-1"), label: "AP Physics 1" }).some((o) => o.outcomeId === certGoalId("ap-physics-1")), "current cert goal offered as an option");
check(!goalOptions().some((o) => o.outcomeId.startsWith("cert:")), "cert list stays out of the default options");

const clientFiles = ["src/app/academy/certifications/StartPath.tsx", "src/lib/academy/outcomes/goal.ts", "src/app/research-os/(app)/learn/GoalPick.tsx"];
for (const f of clientFiles) {
  const src = readFileSync(join(__dirname, "..", f), "utf8");
  check(!/from\s+["'][^"']*(certgraph|\.json)["']/.test(src), `${f} imports no cert graph data`);
}
check(!existsSync(join(__dirname, "../src/lib/academy/certgraph/cert-goals.json")), "cert-goals.json removed");
check(certPage("ap-physics-1") !== null, "server pages still resolve cert names");

const ev = cov.evidence.independentPrecision as number[];
check(p.low === Math.min(...ev) && p.high === Math.max(...ev), "shown precision range is the independent reviewer range");
check(p.high < cov.precision.holdout.precision, "holdout precision is excluded from the shown range");
check(shareAlike("CC-BY-SA") && !shareAlike("CC-BY") && !shareAlike("PD-USGov"), "share-alike licences detected");

check(certSummaries().length === ids.length, "index lists every cert");

const readme = readFileSync(join(__dirname, "../data/certgraph/README.md"), "utf8");
const jobsAll = CERT_GRAPH.jobs;
const linked = jobsAll.filter((j) => j.certs.length || j.relatedCerts?.length).length;
const viaCip = jobsAll.filter((j) => j.certificateFields?.length).length;
const reached = jobsAll.filter((j) => j.certs.length || j.relatedCerts?.length || j.certificateFields?.length).length;
const atomCerts = CERT_GRAPH.certs.filter((c) => (c as unknown as { atoms?: unknown[] }).atoms?.length).length;
check(readme.includes(`Certifications: ${ids.length}.`), "README states the cert count");
check(readme.includes(`Exam outlines: ${cov.totals.outline} `) && readme.includes(`${cov.totals.noOutline} with no outline`), "README states the outline counts");
check(readme.includes(`${atomCerts} of ${ids.length} certs link at least one atom`), "README states the atom-linked cert count");
check(readme.includes(`${reached} of ${jobsAll.length.toLocaleString("en-US")}`) && readme.includes(`${linked} jobs link a cert`) && readme.includes(`${viaCip} jobs reach a certificate-level CIP field`), "README states job coverage and its routes");
check(cov.display.numbersShown === false && /hide coverage percentages/.test(readme), "README says coverage is hidden while the floors fail");
check((cov.evidence.independentPrecision as number[]).every((x) => readme.includes(x.toFixed(2))), "README quotes the independent precision figures");

check(ap.foundations.length > 0 && ap.foundations.every((b) => b.url.startsWith("/canon/") && b.figures.every((f) => f.url.startsWith(`/canon/${b.slug}/figures/`))), "foundations link canon branches and figures");
check(ap.studyPath.some((s) => s.foundation), "some study steps name a foundation figure");
const badPairs: [RegExp, string][] = [
  [/revolution/i, "chomsky"],
  [/cold war/i, "marr"],
  [/acid rain/i, "watson-crick"],
  [/excel|spreadsheet/i, "von-neumann"],
  [/simple harmonic/i, "einstein"],
];
for (const id of ids) {
  for (const s of certPage(id)!.studyPath) {
    if (!s.foundation) continue;
    for (const [re, fig] of badPairs) check(!(re.test(s.topic) && s.foundation.url.endsWith(`/${fig}`)), `${id}: ${s.topic} must not link ${fig}`);
  }
}
for (const [topic, fig] of [["American Revolution", "chomsky"], ["The Cold War", "marr"], ["Acid Rain", "watson-crick"], ["Excel formulas", "von-neumann"], ["Defining Simple Harmonic Motion (SHM)", "einstein"]] as const) {
  check(!foundationsForTopic(topic).some((f) => f.url.endsWith(`/${fig}`)), `${topic} links no ${fig}`);
}
check(foundationsForTopic("Rotational Equilibrium and Newton’s First Law in Rotational Form")[0]?.url === "/canon/physics/figures/newton", "Newton's first law links Newton");
check(foundationsForTopic("Mendelian Genetics")[0]?.url === "/canon/biophysics/figures/mendel", "Mendelian genetics links Mendel");
check(foundationsForTopic("Periodic Trends")[0]?.url === "/canon/chemistry/figures/mendeleev", "periodic trends link Mendeleev");
check(foundationsForTopic("Properties of Photons")[0]?.url === "/canon/physics/figures/einstein", "photons link Einstein's light quantum");
check(foundationsForTopic("Accounting principles").length === 0, "an unmapped topic links no figure");
check(foundationsForTopic("Types of Chemical Bonds", "3.2: Alkane Nomenclature").length === 0, "Pauling stays off an alkane nomenclature step");
check(foundationsForTopic("Types of Chemical Bonds", "Ionic and covalent bonds")[0]?.url === "/canon/chemistry/figures/pauling", "Pauling stays on a bonding step");
check(canonLinkRows().filter((r) => /fundamental theorem of calculus/.test(r.topic)).every((r) => /Newton and Leibniz/.test(r.reason)), "calculus rows credit Newton and Leibniz");
check(canonLinkRows().every((r) => r.reason.length > 20), "every canon link row carries a reason");
check(canonLinkRows().every((r) => { const [b, f] = r.figure.split("/"); return !!getBranch(b)?.figures.some((x) => x.slug === f); }), "every canon link row resolves to a real figure");
check(ap.foundations.find((b) => b.slug === "physics")!.figures[0]?.url === "/canon/physics/figures/newton", "AP Physics 1 ranks Newton first");
check(certPage("dele")!.foundations.length === 0, "a cert outside the canon branches lists no foundations");

const rungs = certRungs();
const stored = JSON.parse(readFileSync(join(__dirname, "../src/lib/academy/certgraph/cert-rungs.json"), "utf8"));
check(JSON.stringify(stored) === JSON.stringify(rungs), "cert-rungs.json in sync: run npm run certgraph:rungs");
check(rungs.L1.length > 0 && rungs.L2.length > 0, "both certification rungs list certs");
check(rungs.L1.every((r) => /^ISCED [0-4]$/.test(r.level)) && rungs.L2.every((r) => /^ISCED [5-8]$/.test(r.level)), "rungs split at ISCED 5");
check([...rungs.L1, ...rungs.L2].every((r) => ids.includes(r.id) && (r.topicPct === null ? !rungs.numbersShown : r.topicPct >= 0 && r.topicPct <= 100)), "rung rows link real certs");

const credits = readFileSync(join(__dirname, "../src/app/academy/certifications/Credits.tsx"), "utf8");
check(credits.includes("not affiliated"), "credits carry the no-affiliation line");
check(/CC BY-SA<\/a>\. [^<]*same CC BY-SA licence/.test(credits), "Wiktionary credit carries the share-alike clause");
let redirectedTo = "";
try {
  CertView({ params: { id: "removed-cert" } });
} catch (e) {
  redirectedTo = String((e as { digest?: string }).digest ?? e);
}
check(redirectedTo.includes("/academy/certifications") && redirectedTo.startsWith("NEXT_REDIRECT"), "a stale cert id falls back to the certification index");
const detail = readFileSync(join(__dirname, "../src/app/academy/certifications/[id]/page.tsx"), "utf8");
check(/<Credits body=\{c\.body\}/.test(detail), "cert page passes the exam body to the disclaimer");

async function routeChecks() {
  (globalThis as { React?: typeof React }).React = React;
  const r = pathJson(new Request("http://x/"), { params: { id: "ap-physics-1" } });
  const body = await r.json();
  check(body.id === "ap-physics-1" && body.steps.length === ap.studyPath.length, "path.json serves the study path");
  check(pathJson(new Request("http://x/"), { params: { id: "nope" } }).status === 404, "path.json 404s an unknown cert");
  const esc = (t: string) => t.replace(/&/g, "&amp;").replace(/'/g, "&#x27;").replace(/"/g, "&quot;");
  const marks = renderToStaticMarkup(React.createElement(TopicList, { topics: [{ name: "Kinematics", covered: true }, { name: "Fluids", covered: false }] }));
  check(marks.includes("Kinematics<span class=\"sr-only\">, covered by Bucket</span>") && marks.includes("Fluids<span class=\"sr-only\">, not yet covered</span>"), "topic marks carry screen-reader text");
  const page = renderToStaticMarkup(CertView({ params: { id: "ap-physics-1" } }) as React.ReactElement);
  const covered = ap.outline!.domains.flatMap((d) => d.topics.slice(0, 8)).filter((t) => t.covered).length;
  check((page.match(/, covered by Bucket</g) ?? []).length === covered, "cert page outline marks covered topics for screen readers");
  check(ap.coverageHidden ? !page.includes("not yet covered") && !page.includes("Bucket covers the topic") : page.includes("not yet covered"), "cert page marks topic coverage only when numbers show");
  const long = ids.map((id) => certPage(id)!).find((c) => c.studyPath.length > 25)!;
  const longHtml = renderToStaticMarkup(CertView({ params: { id: long.id } }) as React.ReactElement);
  check(longHtml.includes(`Show the other ${long.studyPath.length - 25} steps`), "a long study path offers the remaining steps");
  const big = ids.map((id) => certPage(id)!).find((c) => c.outline && c.outline.domains.length > 15)!;
  const bigHtml = renderToStaticMarkup(CertView({ params: { id: big.id } }) as React.ReactElement);
  check(bigHtml.includes("Show the full outline"), "a trimmed outline offers the full outline");
  const full = await pathJson(new Request("http://x/"), { params: { id: big.id } }).json();
  check(full.outline.length === big.outline!.domains.length && full.outline.reduce((n: number, d: { topics: unknown[] }) => n + d.topics.length, 0) === big.outline!.domains.reduce((n, d) => n + d.topics.length, 0), "path.json serves every outline topic");
  check(full.steps.length === big.studyPath.length, "path.json serves every study step");
  const html = renderToStaticMarkup(React.createElement(CertPathView, { path: body }));
  const lessonSteps = ap.studyPath.filter((s) => s.kind === "lesson");
  const openSteps = ap.studyPath.filter((s) => s.kind === "open-section");
  check(html.includes("Path to AP Physics 1") && html.includes(`0 of ${lessonSteps.length} lessons reviewed`), "Learn cert view shows the goal and review count");
  check(lessonSteps.every((s) => html.includes(`${esc(s.title)}, lesson in review`) && !html.includes(`href="${s.url}"`)), "lessons show in review with no link");
  check(openSteps.every((s) => html.includes(`href="${esc(s.url)}"`)), "open sections link their source");
  check(html.includes('href="/academy/certifications/ap-physics-1"'), "Learn cert view links the cert page");
}

routeChecks().then(() => {
  if (failures) {
    console.error(`${failures} cert page check(s) failed`);
    process.exit(1);
  }
  console.log("cert pages: ok");
});
