import { readFileSync } from "node:fs";
import { join } from "node:path";
import { DEGREES, degreesForField, getDegree } from "../src/lib/academy/certgraph/degrees";
import { ESCO_OCCUPATIONS, ESCO_SKILLS, escoForJob } from "../src/lib/academy/certgraph/esco";
import { existsSync, readdirSync, statSync } from "node:fs";
import { execFileSync } from "node:child_process";
import type { UnifiedGraph } from "../src/lib/academy/certgraph/unified";
import { CERT_GRAPH, certsForBranch, certsForLevel, getCert, getField, getJob, jobsForField, outcomesForJob } from "../src/lib/academy/certgraph";

let failures = 0;
function check(cond: boolean, msg: string) {
  if (!cond) {
    failures++;
    console.error("FAIL", msg);
  }
}
const https = (u: string) => /^https:\/\//.test(u);
const g = CERT_GRAPH;
const levelIds = new Set(g.levels.map((l) => l.id));

for (const stage of ["k12", "vocational", "undergrad", "grad", "language"]) {
  check(g.levels.some((l) => l.stage === stage), `level stage ${stage} present`);
}
check(g.jobs.length > 1000, "every O*NET occupation loaded");
check(g.fields.length > 2000, "every CIP 2020 code loaded");

const certIds = g.certs.map((c) => c.id);
check(new Set(certIds).size === certIds.length, "cert ids unique");
for (const c of g.certs) {
  check(c.sources.length > 0 && c.sources.every(https), `${c.id} sourced`);
  const unpublished = (c as { levelProvenance?: string }).levelProvenance === "unpublished";
  check(levelIds.has(c.level) || (unpublished && c.level === "cefr-unpublished" && c.stage === "language"), `${c.id} level resolves`);
  for (const l of c.levels ?? []) check(levelIds.has(l), `${c.id} level ${l} resolves`);
  for (const j of c.jobs) check(!!getJob(j)?.certs.includes(c.id), `${c.id} job ${j} links back`);
  for (const b of c.atomBranches) check((g.decks[b] ?? 0) > 0, `${c.id} branch ${b} has atoms`);
  if (c.socs.length) check(c.jobs.length > 0, `${c.id} socs resolve to jobs`);
}
for (const j of g.jobs) {
  check(https(j.source), `${j.id} sourced`);
  if (j.level) check(levelIds.has(j.level), `${j.id} level resolves`);
  for (const f of j.fields) check(!!jobsForField(f).some((x) => x.id === j.id), `${j.id} field ${f} links back`);
}
for (const f of g.fields) check(f.levels.every((l) => levelIds.has(l)), `${f.id} levels resolve`);

check(getCert("nclex-rn")!.jobs.includes("29-1141.00"), "NCLEX-RN gates registered nurses");
check(getJob("29-1141.00")!.level === "isced-6", "registered nurse typical education maps to bachelor level");
check(jobsForField("51.3801").some((j) => j.soc === "29-1141"), "CIP registered nursing links to RN");
check(certsForBranch("01-mathematics").some((c) => c.id === "ap-calculus-ab"), "math branch reaches AP Calculus");
check(certsForLevel("cefr-b2").some((c) => c.id === "dele"), "CEFR B2 reaches DELE");
check(getCert("dele")!.pack === "polingual-es", "DELE links Spanish word pack");
check(getCert("dele")!.tracks.includes("es-construction-a2"), "DELE links construction track");
check(outcomesForJob("15-2011.00").some((o) => o.id === "soa-exam-p"), "actuary job reaches SOA Exam P outcome");

const maps = g.mappings as Record<string, { provenance?: string; editorialNote?: string }>;
for (const k of ["onetEducationToIsced", "knowledgeToBranch", "ipedsAwardToIsced", "certLinks"]) {
  check(maps[k]?.provenance === "editorial" && !!maps[k]?.editorialNote, `${k} labelled editorial with a note`);
}
for (const c of g.certs) {
  check(c.socProvenance === "editorial" && c.branchProvenance === "editorial", `${c.id} link provenance labelled`);
  if (c.stage === "language") check(c.socs.length === 0, `${c.id} carries no single interpreter SOC`);
}
const src = g.sources as Record<string, { license?: string; attribution?: string; modified?: boolean; licenseUrl?: string; licenseRetrieved?: string; counts?: string }>;
for (const k of ["esco", "kelly"]) {
  check(/^https:\/\//.test(src[k]?.licenseUrl ?? "") && /^\d{4}-\d{2}-\d{2}$/.test(src[k]?.licenseRetrieved ?? ""), `${k} licence page URL and retrieval date recorded`);
}
check(/second majors/.test(src.ipeds?.counts ?? ""), "IPEDS counts labelled as including second majors");
for (const k of ["onet", "cip", "cipSoc", "ipeds", "esco", "kelly", "packs"]) {
  check(!!src[k]?.license && !!src[k]?.attribution && src[k]?.modified === true, `${k} has license, attribution and modification notice`);
}
check(/has modified/.test(src.onet.attribution ?? "") && /CC BY 4\.0/.test(src.onet.attribution ?? ""), "O*NET attribution text names CC BY 4.0 and modification");
check(/4\.0/.test(src.packs.license ?? ""), "pack license matches Wiktionary 4.0");

for (const stage of ["undergrad", "grad", "vocational"]) check(DEGREES.some((d) => d.stage === stage), `IPEDS rows at stage ${stage}`);
for (const d of DEGREES.slice(0, 500)) {
  check(levelIds.has(d.level) && d.completions > 0 && https(d.source), `${d.id} valid`);
  check(!!getField(d.cip)?.degrees.includes(d.id), `${d.id} field links back`);
}
check(degreesForField("51.3801").some((d) => d.award === 5), "nursing field has bachelor's completions");
check(getDegree("ipeds-51.3801-5")?.jobs.includes("29-1141.00") === true, "nursing bachelor's reaches registered nurse");

const lc = JSON.parse(readFileSync(join(process.cwd(), "learning/app/corpus/lang-core.json"), "utf8")) as { meta: { license: string }; atoms: { id: string; cefr?: Record<string, string> }[] };
check(/SA 4\.0/.test(lc.meta.license) && !/SA 3\.0/.test(lc.meta.license), "lang-core license names Wiktionary 4.0");
const cefrAtoms = new Map(lc.atoms.map((a) => [a.id, a.cefr ?? {}]));
for (const c of g.certs) {
  for (const a of c.cefrAtoms) {
    const lvl = cefrAtoms.get(a)?.[c.language ?? ""];
    check(!!lvl && (c.levels ?? []).includes(`cefr-${lvl.toLowerCase()}`), `${c.id} atom ${a} carries a matching CEFR level`);
  }
}
check(getCert("swedex")!.cefrAtoms.length > 0, "Swedish CEFR cert links to atoms");
check(getCert("cambridge-english")!.cefrAtoms.length === 0, "non-commercial Kelly lists link no atoms");
check(lc.atoms.every((a) => Object.keys(a.cefr ?? {}).every((l) => l === "sv")), "only Swedish CEFR levels ship");
check(/4\.0/.test(src.kelly.license ?? "") && !/NC/.test(src.kelly.license ?? ""), "shipped CEFR source is CC BY");
check(getCert("hsk")!.cefrAtoms.length === 0, "cert without stated CEFR levels links no atoms");

check(ESCO_OCCUPATIONS.length > 2500, "ESCO crosswalk occupations loaded");
check(escoForJob("29-1141.00").length > 0, "registered nurse maps to ESCO");
const withSkills = ESCO_OCCUPATIONS.filter((o) => o.skillsFetched);
check(withSkills.length > 2500 && withSkills.every((o) => o.essential.every((s) => !!ESCO_SKILLS[s])), "ESCO skills resolve");
for (const j of g.jobs) for (const [uri] of j.esco) check(ESCO_OCCUPATIONS.some((o) => o.uri === uri), `${j.id} ESCO link resolves`);

check(/Link only/.test(src.careerOneStop?.license ?? "") && !!src.careerOneStop?.attribution, "CareerOneStop recorded as link only");
check(!existsSync(join(process.cwd(), "src/lib/academy/certgraph/licenses-data.json")), "no CareerOneStop rows ship");
check(g.jobs.every((j) => https(j.licenseFinder)), "jobs link out to the License Finder");

const idx = JSON.parse(readFileSync(join(process.cwd(), "learning/app/corpus/index.json"), "utf8")) as { decks: { id: string }[] };
for (const b of Object.keys(g.decks)) check(idx.decks.some((d) => d.id === b), `deck ${b} is in the corpus index`);

const dir = join(process.cwd(), "src/lib/academy/certgraph");
check(statSync(join(dir, "graph.json")).size < 8_000_000, "graph.json under 8 MB");
check(statSync(join(dir, "unified.json")).size < 8_000_000, "unified.json under 8 MB");
const corpusAtoms = new Set<string>();
for (const d of idx.decks as { id: string; file?: string }[]) {
  const p = join(process.cwd(), "learning/app", d.file ?? "");
  if (d.file && existsSync(p)) for (const a of (JSON.parse(readFileSync(p, "utf8")).atoms ?? []) as { id: string }[]) corpusAtoms.add(a.id);
}
for (const c of g.certs) {
  for (const a of c.atoms) {
    check(corpusAtoms.has(a.atom), `${c.id} atom ${a.atom} exists`);
    check(a.score > 0 && a.score <= 1 && !!a.topic, `${c.id} atom ${a.atom} scored`);
  }
  if (c.atoms.length) check(!!c.syllabus && https(c.syllabus.url ?? ""), `${c.id} atom links name a syllabus URL`);
}
check(getCert("ap-calculus-ab")!.atoms.some((a) => a.atom === "derivative"), "AP Calculus AB syllabus reaches the derivative atom");
for (const [c, a] of [["nclex-rn", "redox-potential"], ["nclex-pn", "redox-potential"], ["naplex", "work-energy"], ["ged", "regular-expressions"], ["ap-psychology", "drift-diffusion"], ["ap-biology", "sensory-transduction"], ["ap-physics-1", "transition-state-theory"]]) {
  check(!getCert(c)!.atoms.some((x) => x.atom === a), `${c} does not link to ${a}`);
}
const prec = (g.sources as Record<string, { precision?: { labelled: number; precision: number } }>).certAtomLinks?.precision;
check(!!prec && prec.labelled >= 60 && prec.precision >= 0.85, "cert-atom precision measured on 60+ labels and at least 0.85");
const fill = (g.mappings as Record<string, { provenance?: string; rules?: string[]; fields?: number; edges?: number; editorialNote?: string }>).fieldJobFill;
check(fill?.provenance === "editorial" && !!fill.editorialNote && (fill.rules ?? []).includes("sibling-series"), "field fill documented as editorial");
const editorialFields = g.fields.filter((f) => f.jobProvenance === "editorial");
check(editorialFields.length === fill?.fields, "field fill count matches editorial fields");
check(editorialFields.filter((f) => f.id.length === 7).reduce((n, f) => n + f.jobs.length, 0) === fill?.edges, "field fill edge count matches");
for (const f of editorialFields) {
  check(f.id.length === 7 && f.title !== "Reserved", `${f.id} filled field is a 6-digit code`);
  const sibs = g.fields.filter((x) => x.id.length === 7 && x.id !== f.id && x.jobProvenance === "sourced" && (x.id.slice(0, 5) === f.id.slice(0, 5) || (f.id.endsWith("99") && x.id.slice(0, 2) === f.id.slice(0, 2))));
  const pool = new Set(sibs.flatMap((x) => x.jobs));
  check(f.jobs.every((j) => pool.has(j)), `${f.id} filled jobs come from sourced siblings`);
}
for (const s of Object.values(JSON.parse(readFileSync(join(process.cwd(), "data/certgraph/syllabi.json"), "utf8")).syllabi as Record<string, { fetch?: { date: string } }>)) {
  check(/^\d{4}-\d{2}-\d{2}$/.test(s.fetch?.date ?? ""), "syllabus fetch date recorded");
}
check(getCert("ap-statistics")!.atoms.some((a) => a.atom === "central-limit-theorem"), "AP Statistics reaches the CLT atom");
check(g.jobs.filter((j) => j.certs.length || j.relatedCerts.length || j.certificateFields.length).length > 700, "most jobs reach a credential");
check(g.fields.filter((f) => f.jobs.length).length > 2400, "most fields reach a job");
for (const f of g.fields) if (f.jobs.length) check(f.jobProvenance === "sourced" || f.jobProvenance === "editorial", `${f.id} job provenance labelled`);
for (const j of g.jobs) for (const c of j.relatedCerts) check(!!getCert(c) && !j.certs.includes(c), `${j.id} related cert ${c} resolves`);
check(g.canon.figures.length > 50 && g.canon.branches.some((b) => b.deck === "01-mathematics"), "canon figures and branches present");
check(g.polingual.languages.length >= 30 && g.polingual.rootFamilies.length > 0, "Polingual summary present");
check(g.polingual.languages.every((l) => Object.keys(l).sort().join() === "lang,photons,roots,words"), "Polingual ships counts only");
const u = JSON.parse(readFileSync(join(dir, "unified.json"), "utf8")) as UnifiedGraph;
const nodeIds = new Set(u.nodes.map((n) => n.id));
check(nodeIds.size === u.nodes.length, "unified node ids unique");
for (const e of u.edges) {
  if (!nodeIds.has(e.s) || !nodeIds.has(e.t)) check(false, `edge ${e.s} -> ${e.t} resolves`);
  if (e.prov !== "sourced" && e.prov !== "editorial") check(false, `edge ${e.type} provenance labelled`);
}
for (const t of ["cert-atom", "atom-prereq", "job-related", "field-job", "work-figure", "language-rootFamily", "outcome-job", "canon-deck"]) {
  check(u.edges.some((e) => e.type === t), `unified edge type ${t} present`);
}
for (const t of ["canonBranch", "canonWork", "outcome", "rootFamily", "pack", "atom"]) check(u.nodes.some((n) => n.type === t), `unified node type ${t} present`);
check(u.edges.filter((e) => e.type === "cert-atom").every((e) => e.prov === "editorial" && !!e.url), "cert-atom edges carry provenance and syllabus URL");
check(g.certs.length >= 530, `catalog holds at least 530 certs, has ${g.certs.length}`);
for (const c of g.certs) {
  check(!!c.body && c.body.trim().length > 1, `${c.id} names its awarding body`);
  check(["exam", "license", "certification"].includes(c.kind), `${c.id} kind valid`);
  for (const p of [c.socProvenance, c.branchProvenance]) check(p === "sourced" || p === "editorial", `${c.id} provenance valid`);
}
for (const l of g.levels) check(g.certs.some((c) => c.level === l.id || (c.levels ?? []).includes(l.id)), `level ${l.id} has certs`);
const noExam = (g.mappings as Record<string, { languages?: string[]; provenance?: string }>).languagesWithoutExam;
check(noExam?.provenance === "editorial", "languages without an exam labelled editorial");
const polingual = "akk ang ar cop cs de egy el en es fa fi fr got grc he hi id it ja ko la nl non pl pt ru sa sux sv ta th tr vi zh".split(" ");
for (const lang of polingual) check(g.certs.some((c) => c.language === lang) || !!noExam?.languages?.includes(lang), `Polingual language ${lang} has an exam or an editorial no-exam mark`);
for (const lang of noExam?.languages ?? []) check(!g.certs.some((c) => c.language === lang), `${lang} marked without exam has none`);

const nameBody = g.certs.map((c) => `${c.name}|${c.body}`);
check(new Set(nameBody).size === nameBody.length, "no duplicate name and body pairs");
const stageLevels: Record<string, RegExp> = { k12: /^isced-[0-3]$/, vocational: /^isced-[2-5]$/, undergrad: /^isced-[56]$/, grad: /^isced-[78]$/, professional: /^isced-[4-8]$/, language: /^cefr-/ };
for (const c of g.certs) check(stageLevels[c.stage]?.test(c.level) === true, `${c.id} level ${c.level} fits stage ${c.stage}`);
const langCerts = g.certs.filter((c) => c.stage === "language");
check(new Set(langCerts.map((c) => c.level)).size >= 4, "language certs spread over at least four CEFR levels");
for (const c of langCerts as (typeof langCerts[number] & { levelProvenance?: string; levelSource?: string | null })[]) {
  check(c.levelProvenance === "sourced" || c.levelProvenance === "editorial" || c.levelProvenance === "unpublished", `${c.id} CEFR level provenance labelled`);
  check(!(c.levelProvenance === "editorial" && c.level === "cefr-a1" && !(c.levels ?? []).length), `${c.id} carries no default A1`);
  if (c.levelProvenance === "unpublished") check(c.level === "cefr-unpublished" && !(c.levels ?? []).length, `${c.id} unpublished level stays off the ladder`);
  if (c.levelProvenance === "sourced") check(https(c.levelSource ?? "") && (c.levels ?? []).includes(c.level), `${c.id} sourced CEFR level has a mapping URL`);
}
for (const id of ["gre", "gmat", "lsat", "mcat", "dat", "oat"]) check(getCert(id)?.stage === "grad", `${id} sits at the grad stage`);
check(getCert("ancc-agpcnp")!.sources[0].endsWith("/adult-gerontology-primary-care-nurse-practitioner/") && getCert("ancc-medsurg")!.sources[0].endsWith("/medical-surgical-nurse/"), "ANCC certs link their own certification pages");
check(getCert("asprs-cp")!.sources[0] === "https://www.asprs.org/certification", "ASPRS links its certification page");

type Blueprint = { certId: string; sourceUrl: string; fetchedAt: string; format: string | null; provenance: string; reason: string | null; domains: { name: string; weightPct?: number; weightRange?: [number, number]; topics: { name: string; subtopics?: string[] }[] }[] };
const bpDir = join(process.cwd(), "data/certgraph/blueprints");
const bpIndex = JSON.parse(readFileSync(join(bpDir, "index.json"), "utf8")) as { certs: number; counts: Record<string, number>; files: Record<string, string> };
check(bpIndex.certs === Object.keys(bpIndex.files).length, "blueprint index counts match its file list");
for (const c of g.certs) {
  const path = join(bpDir, `${c.id}.json`);
  check(existsSync(path), `${c.id} has a blueprint file`);
  if (!existsSync(path)) continue;
  const b = JSON.parse(readFileSync(path, "utf8")) as Blueprint;
  check(b.certId === c.id && https(b.sourceUrl) && /^\d{4}-\d{2}-\d{2}$/.test(b.fetchedAt), `${c.id} blueprint names cert, https source and fetch date`);
  check(["fetched", "framework-mapped", "unverified", "none-published", "blocked"].includes(b.provenance), `${c.id} blueprint provenance valid`);
  if (b.provenance === "framework-mapped") check(c.stage === "language" && b.domains.length > 0, `${c.id} framework mapping only for language exams`);
  check(bpIndex.files[c.id] === b.provenance, `${c.id} blueprint indexed`);
  if (b.provenance === "fetched" || b.provenance === "framework-mapped") {
    check(b.domains.length > 0 && b.domains.every((d) => d.name.length > 0 && d.name.length <= 120 && d.topics.every((t) => t.name.length > 0 && t.name.length <= 120)), `${c.id} fetched blueprint has short domain and topic names`);
    check(b.domains.every((d) => d.weightPct === undefined || (d.weightPct >= 0 && d.weightPct <= 100)), `${c.id} blueprint weights are percentages`);
  } else {
    check(b.domains.length === 0 && !!b.reason, `${c.id} blueprint without outline states a reason`);
  }
}
const fixtureDir = join(process.cwd(), "scripts/fixtures/blueprints");
const fixtures = readdirSync(fixtureDir).filter((f) => f.endsWith(".json")).map((f) => join(fixtureDir, f));
const verdicts = JSON.parse(execFileSync("python3", ["-I", "scripts/certgraph-blueprints.py", "--check", ...fixtures], { encoding: "utf8" })) as Record<string, string | null>;
for (const [name, why] of Object.entries(verdicts)) {
  if (name.startsWith("bad-")) check(typeof why === "string" && why.length > 0, `validator rejects ${name}`);
  else check(why === null, `validator accepts ${name}: ${why}`);
}
const bp = (id: string) => JSON.parse(readFileSync(join(bpDir, `${id}.json`), "utf8")) as Blueprint;
const devops = bp("gcp-cloud-devops-engineer");
check(devops.domains.length === 5 && devops.domains.every((d) => typeof d.weightPct === "number"), "gcp devops keeps all five section weights");
check(devops.domains.every((d) => !/~|of the exam|%/.test(d.name)), "gcp devops domain names carry no weight text");
const s57 = bp("finra-series-57");
check(s57.domains.length === 2 && s57.domains.every((d) => !/^Section|Prohibited Transactions/.test(d.name)), "series 57 keeps two functions and no promoted subsection");
check(s57.domains.map((d) => d.weightPct).join(",") === "82,18", "series 57 functions carry the printed 82 and 18 percent");
check(bp("finra-series-82").domains.map((d) => d.weightPct).join(",") === "50,18,26,6", "series 82 functions carry the printed weights");
const p107 = bp("faa-part-107");
check(p107.domains.length === 5 && p107.domains.some((d) => /^Airspace/.test(d.name)) && p107.domains.some((d) => /^Loading/.test(d.name)), "part 107 keeps all five ACS areas");
check(p107.domains.every((d) => Array.isArray(d.weightRange)), "part 107 areas carry knowledge test weight ranges");
const apBio = bp("ap-biology");
check(apBio.domains.length >= 8 && apBio.domains.every((d) => Array.isArray(d.weightRange) && d.weightRange[0] < d.weightRange[1] && d.weightPct === undefined), "AP biology units carry weight ranges");
for (const id of Object.keys(bpIndex.files)) {
  for (const d of bp(id).domains) check(d.weightRange === undefined || (d.weightRange.length === 2 && d.weightRange[0] <= d.weightRange[1]), `${id} weight range ordered`);
}
check(Object.keys(verdicts).filter((k) => k.startsWith("bad-")).length >= 9, "nine rejected examples covered");
check(["good-ms-sc-200", "good-ncees-pe-chemical"].every((k) => k in verdicts), "accepted examples covered");
for (const id of Object.keys(bpIndex.files)) {
  const b = JSON.parse(readFileSync(join(bpDir, `${id}.json`), "utf8")) as Blueprint & { evidence?: unknown };
  if (b.provenance === "fetched") check(!!b.evidence, `${id} fetched blueprint carries validation evidence`);
}

if (failures) {
  console.error(`${failures} certgraph checks failed`);
  process.exit(1);
}
console.log("certgraph ok");
