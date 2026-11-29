import { readFileSync } from "node:fs";
import { join } from "node:path";
import { CERT_GRAPH, getCert, getJob, type Cert } from "./index";
import { OUTCOMES } from "../outcomes/catalog";
import type { OutcomePay } from "../outcomes/types";
import type { Stage } from "./types";
import { DIR_TO_SLUG, getBranch } from "../../canon";

const ROOT = process.cwd();

interface BlueprintDomain {
  name: string;
  topics: { name: string }[];
  weightRange?: [number, number];
  weightPct?: number;
}

interface Blueprint {
  certId: string;
  sourceUrl: string | null;
  fetchedAt: string | null;
  domains: BlueprintDomain[] | null;
  provenance: string;
  reason?: string;
}

interface CoverageMatch {
  kind: "atom" | "open-section" | "pack" | "track";
  id: string;
  title?: string;
  url?: string;
  licence?: string;
}

interface CoverageTopic {
  domain: string;
  name: string;
  weight: number | null;
  coveredBy: string[];
  matches: CoverageMatch[];
}

interface CoverageCert {
  status: "outline" | "no outline";
  provenance: string;
  sourceUrl?: string;
  topics?: number;
  topicPct?: { any: number };
  weightPct?: { any: number } | null;
  topicList?: CoverageTopic[];
}

export interface Waiver {
  gate: string;
  measured: number | null;
  floor: number;
  reason: string;
  date: string;
}

interface CoverageFile {
  generated: string;
  status: string;
  precision: { precision: number; holdout?: { precision: number } };
  evidence?: { independentPrecision?: number[] };
  display?: { numbersShown: boolean; knownFailures: Waiver[] };
  certs: Record<string, CoverageCert>;
}

interface OpenSource {
  sourceId: string;
  work: string;
  publisher: string;
  licence: string;
  licenceUrl?: string;
  url: string;
}

interface UnifiedFile {
  nodes: { id: string; type: string; label: string; deck?: string }[];
  edges: { s: string; t: string; type: string }[];
}

export interface StudyStep {
  topic: string;
  domain: string;
  kind: "lesson" | "open-section" | "polingual";
  title: string;
  url: string;
  publisher?: string;
  licence?: string;
  licenceUrl?: string;
  foundation?: FoundationFigure;
}

export interface FoundationFigure {
  name: string;
  url: string;
  work?: string;
  reason?: string;
}

export interface FoundationBranch {
  slug: string;
  name: string;
  url: string;
  figures: FoundationFigure[];
}

export interface DomainView {
  name: string;
  weight: string | null;
  topics: { name: string; covered?: boolean }[];
  coveredCount?: number;
}

export interface JobView {
  id: string;
  title: string;
  soc: string;
  source: string;
  pay: OutcomePay | null;
}

export interface CertPage {
  id: string;
  name: string;
  body: string;
  bodyUrl: string | null;
  kind: Cert["kind"];
  stage: Stage;
  levels: { id: string; label: string; name: string }[];
  levelProvenance: string;
  levelSource: string | null;
  language: string | null;
  jobs: JobView[];
  outline: {
    sourceUrl: string | null;
    fetchedAt: string | null;
    provenance: string;
    domains: DomainView[];
  } | null;
  noOutlineReason: string | null;
  coverage: {
    status: string;
    topicPct: number;
    weightPct: number | null;
    topics: number;
  } | null;
  coverageHidden: boolean;
  studyPath: StudyStep[];
  licences: { licence: string; licenceUrl?: string; publishers: string[] }[];
  usesPolingual: boolean;
  foundations: FoundationBranch[];
}

export interface PrecisionRange {
  low: number;
  high: number;
  generated: string;
}

let cache: {
  coverage: CoverageFile;
  sources: Map<string, OpenSource>;
  atomTitle: Map<string, string>;
  atomDeck: Map<string, string>;
} | null = null;

function readJson<T>(rel: string): T {
  return JSON.parse(readFileSync(join(ROOT, rel), "utf8")) as T;
}

function load() {
  if (cache) return cache;
  const coverage = readJson<CoverageFile>("data/certgraph/coverage.json");
  const sources = new Map(readJson<OpenSource[]>("data/opensources/sources.json").map((s) => [s.sourceId, s]));
  const unified = readJson<UnifiedFile>("src/lib/academy/certgraph/unified.json");
  const atomTitle = new Map<string, string>();
  const atomDeck = new Map<string, string>();
  for (const n of unified.nodes) {
    if (n.type !== "atom") continue;
    const id = n.id.slice(5);
    atomTitle.set(id, n.label);
    if (n.deck) atomDeck.set(id, n.deck);
  }
  for (const e of unified.edges) {
    if (e.type === "atom-deck" && !atomDeck.has(e.s.slice(5))) atomDeck.set(e.s.slice(5), e.t.slice(5));
  }
  cache = { coverage, sources, atomTitle, atomDeck };
  return cache;
}

function readBlueprint(id: string): Blueprint | null {
  try {
    return readJson<Blueprint>(`data/certgraph/blueprints/${id}.json`);
  } catch {
    return null;
  }
}

export function coverageNumbersShown(): boolean {
  return load().coverage.display?.numbersShown === true;
}

export function precisionRange(): PrecisionRange {
  const { coverage } = load();
  const independent = coverage.evidence?.independentPrecision ?? [];
  const values = independent.length ? independent : [coverage.precision.precision];
  return { low: Math.min(...values), high: Math.max(...values), generated: coverage.generated };
}

export function payForSoc(soc: string): OutcomePay | null {
  for (const o of OUTCOMES) {
    const p = o.pay;
    if (!p?.soc) continue;
    if (p.soc === soc) return p;
    if (p.socGroup && soc.startsWith(p.soc.slice(0, 6))) return p;
  }
  return null;
}

function weightLabel(d: BlueprintDomain): string | null {
  if (d.weightRange) {
    const [a, b] = d.weightRange;
    return a === b ? `${a}%` : `${a} to ${b}%`;
  }
  if (typeof d.weightPct === "number") return `${d.weightPct}%`;
  return null;
}

export const UNPUBLISHED_LEVEL = "cefr-unpublished";

function levelLabel(id: string): string {
  if (id === UNPUBLISHED_LEVEL) return "CEFR level not published";
  const [fw, code] = id.split("-");
  return fw === "cefr" ? `CEFR ${code.toUpperCase()}` : `ISCED ${code}`;
}

interface CanonLinkRow {
  topic: string;
  exclude?: string;
  figure: string;
  work?: string;
  reason: string;
}

let canonLinks: { re: RegExp; exclude: RegExp | null; branch: string; figure: string; work?: string; reason: string }[] | null = null;

function links() {
  if (canonLinks) return canonLinks;
  const rows = readJson<{ rows: CanonLinkRow[] }>("data/certgraph/canon-links.json").rows;
  canonLinks = rows.map((r) => {
    const [branch, figure] = r.figure.split("/");
    return { re: new RegExp(r.topic, "i"), exclude: r.exclude ? new RegExp(r.exclude, "i") : null, branch, figure, work: r.work, reason: r.reason };
  });
  return canonLinks;
}

export function canonLinkRows(): CanonLinkRow[] {
  return readJson<{ rows: CanonLinkRow[] }>("data/certgraph/canon-links.json").rows;
}

export function foundationsForTopic(topic: string, stepTitle = ""): FoundationFigure[] {
  const out: FoundationFigure[] = [];
  for (const l of links()) {
    if (!l.re.test(topic)) continue;
    if (l.exclude && (l.exclude.test(topic) || l.exclude.test(stepTitle))) continue;
    const f = getBranch(l.branch)?.figures.find((x) => x.slug === l.figure);
    if (!f || out.some((o) => o.url.endsWith(`/${l.figure}`))) continue;
    out.push({ name: f.name, url: `/canon/${l.branch}/figures/${f.slug}`, work: l.work ?? f.primary_works?.[0]?.title, reason: l.reason });
  }
  return out;
}

export function foundationsFor(dirs: string[], topics: string[], perBranch = 4): FoundationBranch[] {
  const hits = new Map<string, { f: FoundationFigure; n: number }>();
  for (const t of topics) for (const f of foundationsForTopic(t)) {
    const h = hits.get(f.url);
    if (h) h.n++;
    else hits.set(f.url, { f, n: 1 });
  }
  const slugs = new Set<string>();
  for (const d of dirs) if (DIR_TO_SLUG[d]) slugs.add(DIR_TO_SLUG[d]);
  hits.forEach((_, url) => slugs.add(url.split("/")[2]));
  const out: FoundationBranch[] = [];
  slugs.forEach((slug) => {
    const b = getBranch(slug);
    if (!b) return;
    const figures = Array.from(hits.values())
      .filter((h) => h.f.url.startsWith(`/canon/${slug}/`))
      .sort((x, y) => y.n - x.n || x.f.name.localeCompare(y.f.name))
      .slice(0, perBranch)
      .map((h) => h.f);
    out.push({ slug: b.slug, name: b.name, url: `/canon/${b.slug}`, figures });
  });
  return out.sort((a, b) => b.figures.length - a.figures.length || a.name.localeCompare(b.name));
}

export function certIds(): string[] {
  return CERT_GRAPH.certs.map((c) => c.id);
}

export function certPage(id: string): CertPage | null {
  const cert = getCert(id) as (Cert & { levelProvenance?: string; levelSource?: string }) | undefined;
  if (!cert) return null;
  const { coverage, sources, atomTitle, atomDeck } = load();
  const levelName = new Map(CERT_GRAPH.levels.map((l) => [l.id, l.name]));
  const cov = coverage.certs[id];
  const bp = readBlueprint(id);

  const jobs: JobView[] = cert.jobs
    .map((j) => getJob(j))
    .filter((j): j is NonNullable<typeof j> => !!j)
    .map((j) => ({ id: j.id, title: j.title, soc: j.soc, source: j.source, pay: payForSoc(j.soc) }));

  const topicList = cov?.topicList ?? [];
  const coveredByName = new Map<string, boolean>();
  for (const t of topicList) coveredByName.set(`${t.domain}|${t.name}`, t.coveredBy.length > 0);

  const outline =
    cov?.status === "outline" && bp?.domains?.length
      ? {
          sourceUrl: bp.sourceUrl ?? cov.sourceUrl ?? null,
          fetchedAt: bp.fetchedAt,
          provenance: bp.provenance,
          domains: bp.domains.map((d) => {
            if (!coverageNumbersShown()) return { name: d.name, weight: weightLabel(d), topics: d.topics.map((t) => ({ name: t.name })) };
            const topics = d.topics.map((t) => ({ name: t.name, covered: coveredByName.get(`${d.name}|${t.name}`) ?? false }));
            return { name: d.name, weight: weightLabel(d), topics, coveredCount: topics.filter((t) => t.covered).length };
          }),
        }
      : null;

  const studyPath: StudyStep[] = [];
  const licenceMap = new Map<string, { licence: string; licenceUrl?: string; publishers: Set<string> }>();
  let usesPolingual = !!cert.pack;
  for (const t of topicList) {
    const seen = new Set<string>();
    for (const m of t.matches) {
      if (m.kind === "atom") {
        const deck = atomDeck.get(m.id);
        if (!deck || seen.has("lesson")) continue;
        seen.add("lesson");
        studyPath.push({ topic: t.name, domain: t.domain, kind: "lesson", title: atomTitle.get(m.id) ?? m.id, url: `/research-os/learn/${deck}/${m.id}` });
      } else if (m.kind === "open-section" && m.url) {
        if (seen.has("open")) continue;
        seen.add("open");
        const src = sources.get(m.id);
        studyPath.push({
          topic: t.name,
          domain: t.domain,
          kind: "open-section",
          title: m.title ?? src?.work ?? m.id,
          url: m.url,
          publisher: src?.publisher,
          licence: src?.licence ?? m.licence,
          licenceUrl: src?.licenceUrl,
        });
        const key = src?.licence ?? m.licence ?? "unknown";
        const row = licenceMap.get(key) ?? { licence: key, licenceUrl: src?.licenceUrl, publishers: new Set<string>() };
        if (src?.publisher) row.publishers.add(src.publisher);
        licenceMap.set(key, row);
      } else if (m.kind === "pack" && !seen.has("pack")) {
        seen.add("pack");
        usesPolingual = true;
        studyPath.push({ topic: t.name, domain: t.domain, kind: "polingual", title: `Polingual ${m.id.replace(/^polingual-/, "")} pack`, url: "/research-os/learn" });
      }
    }
  }

  const canonDirs = [...cert.atomBranches, ...cert.branches].filter((d) => !!DIR_TO_SLUG[d]);
  for (const step of studyPath) step.foundation = foundationsForTopic(step.topic, step.title)[0];

  return {
    id: cert.id,
    name: cert.name,
    body: cert.body,
    bodyUrl: cert.sources[0] ?? null,
    kind: cert.kind,
    stage: cert.stage,
    levels: (cert.levels?.length ? cert.levels : [cert.level]).map((l) => ({ id: l, label: levelLabel(l), name: levelName.get(l) ?? (l === UNPUBLISHED_LEVEL ? "the awarding body gives no CEFR mapping" : l) })),
    levelProvenance: cert.levelProvenance ?? "editorial",
    levelSource: cert.levelSource ?? null,
    language: cert.language ?? null,
    jobs,
    outline,
    noOutlineReason: outline ? null : bp?.reason ?? null,
    coverage:
      outline && cov?.topicPct && coverageNumbersShown()
        ? { status: coverage.status, topicPct: cov.topicPct.any, weightPct: cov.weightPct?.any ?? null, topics: cov.topics ?? topicList.length }
        : null,
    coverageHidden: !!outline && !coverageNumbersShown(),
    studyPath,
    licences: Array.from(licenceMap.values()).map((r) => ({ licence: r.licence, licenceUrl: r.licenceUrl, publishers: Array.from(r.publishers) })),
    usesPolingual,
    foundations: foundationsFor(canonDirs, topicList.map((t) => t.name)),
  };
}

export interface CertSummary {
  id: string;
  name: string;
  body: string;
  stage: Stage;
  level: string;
  hasOutline: boolean;
}

export function certSummaries(): CertSummary[] {
  const { coverage } = load();
  return CERT_GRAPH.certs
    .map((c) => ({ id: c.id, name: c.name, body: c.body, stage: c.stage, level: levelLabel(c.level), hasOutline: coverage.certs[c.id]?.status === "outline" }))
    .sort((a, b) => a.name.localeCompare(b.name));
}

export interface CertRungRow {
  id: string;
  name: string;
  level: string;
  topicPct: number | null;
}

export function certRungs(): { numbersShown: boolean; L1: CertRungRow[]; L2: CertRungRow[] } {
  const { coverage } = load();
  const shown = coverageNumbersShown();
  const rows = CERT_GRAPH.certs
    .map((c) => ({ c, cov: coverage.certs[c.id] }))
    .filter(({ cov }) => cov?.status === "outline" && cov.topicPct)
    .map(({ c, cov }) => ({ id: c.id, name: c.name, level: c.level, topicPct: Math.round(cov.topicPct!.any), isced: c.level.startsWith("isced-") ? Number(c.level.slice(6)) : -1 }));
  const pick = (r: typeof rows) =>
    r
      .sort((a, b) => (shown ? b.topicPct - a.topicPct : 0) || a.name.localeCompare(b.name))
      .slice(0, 12)
      .map(({ id, name, level, topicPct }) => ({ id, name, level: levelLabel(level), topicPct: shown ? topicPct : null }));
  return {
    numbersShown: shown,
    L1: pick(rows.filter((r) => r.isced >= 0 && r.isced <= 4)),
    L2: pick(rows.filter((r) => r.isced >= 5)),
  };
}
