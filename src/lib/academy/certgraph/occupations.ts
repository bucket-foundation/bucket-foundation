import { CERT_GRAPH, getCert, getField, getJob, type Job } from "./index";
import { payForSoc } from "./pages";
import type { OutcomePay } from "../outcomes/types";

export interface LinkRow {
  id: string;
  label: string;
  meta?: string;
}

export interface LadderRung {
  id: string;
  label: string;
  name: string;
  reached: boolean;
}

export const LIST_CAP = 15;

export interface Capped<T> {
  rows: T[];
  total: number;
}

export const FIELD_LIST_CAP = 10;

function cap<T>(rows: T[], n = LIST_CAP): Capped<T> {
  return { rows: rows.slice(0, n), total: rows.length };
}

type Sources = Record<string, { name?: string; attribution?: string; generated?: string; url?: string; licenseUrl?: string }>;

export const DATA_DATE: string = (CERT_GRAPH.sources as Sources).coverage?.generated ?? "2026-11-27";

export function sourceAttribution(key: "onet" | "cip" | "esco"): { name: string; text: string; url?: string; licenseUrl?: string } {
  const s = (CERT_GRAPH.sources as Sources)[key] ?? {};
  return { name: s.name ?? key, text: s.attribution ?? "", url: s.url, licenseUrl: s.licenseUrl };
}

export interface JobPage {
  id: string;
  soc: string;
  title: string;
  source: string;
  jobZone: number | null;
  level: { id: string; label: string; name: string } | null;
  pay: OutcomePay | null;
  certs: Capped<LinkRow>;
  fields: Capped<LinkRow>;
  ladder: LadderRung[];
  esco: { url: string; match: string }[];
  licenseFinder: string;
}

export interface ProgramRow {
  id: string;
  title: string;
  topJobs: LinkRow[];
  jobCount: number;
}

export interface FieldPage {
  id: string;
  title: string;
  source: string;
  family: LinkRow | null;
  levels: { id: string; label: string; name: string }[];
  programs: ProgramRow[];
  jobs: Capped<LinkRow & { pay: OutcomePay | null }>;
  certs: Capped<LinkRow>;
  ladder: LadderRung[];
  indexable: boolean;
}

const ISCED = CERT_GRAPH.levels.filter((l) => l.id.startsWith("isced-"));
const levelName = new Map(CERT_GRAPH.levels.map((l) => [l.id, l.name]));

export const UNPUBLISHED_LEVEL = "cefr-unpublished";

function levelLabel(id: string): string {
  if (id === UNPUBLISHED_LEVEL) return "CEFR level not published";
  const [fw, code] = id.split("-");
  return fw === "cefr" ? `CEFR ${code.toUpperCase()}` : `ISCED ${code}`;
}

function levelView(id: string) {
  return { id, label: levelLabel(id), name: levelName.get(id) ?? id };
}

function titleCase(t: string): string {
  return t === t.toUpperCase() ? t.toLowerCase().replace(/(^|\s|\/)([a-z])/g, (m) => m.toUpperCase()) : t;
}

export function fieldTitle(id: string): string {
  const f = getField(id);
  return f ? titleCase(f.title).replace(/\.$/, "") : id;
}

function certRows(ids: string[]): LinkRow[] {
  const count = new Map<string, number>();
  const first = new Map<string, number>();
  ids.forEach((id, k) => {
    count.set(id, (count.get(id) ?? 0) + 1);
    if (!first.has(id)) first.set(id, k);
  });
  return Array.from(count.keys())
    .filter((id) => !!getCert(id))
    .sort((a, b) => count.get(b)! - count.get(a)! || first.get(a)! - first.get(b)!)
    .map((id) => {
      const c = getCert(id)!;
      return { id, label: c.name, meta: `${c.body} · ${levelLabel(c.level)}` };
    });
}

function ladderTo(levelId: string | null): LadderRung[] {
  const top = levelId && levelId.startsWith("isced-") ? Number(levelId.slice(6)) : -1;
  return ISCED.map((l) => ({ id: l.id, label: levelLabel(l.id), name: l.name, reached: Number(l.id.slice(6)) <= top }));
}

export function jobIds(): string[] {
  return CERT_GRAPH.jobs.map((j) => j.id);
}

export function indexableFieldIds(): string[] {
  return fieldIds().filter((id) => fieldPage(id)!.indexable);
}

const FOUR_DIGIT = /^\d{2}\.\d{2}$/;
const SIX_DIGIT = /^\d{2}\.\d{4}$/;

export function fieldPageId(cip: string): string | null {
  if (FOUR_DIGIT.test(cip)) return cip;
  if (SIX_DIGIT.test(cip)) return cip.slice(0, 5);
  return null;
}

export function fieldHref(cip: string): string | null {
  const page = fieldPageId(cip);
  if (!page) return null;
  return page === cip ? `/academy/fields/${page}` : `/academy/fields/${page}#cip-${cip}`;
}

function programsOf(id: string) {
  return CERT_GRAPH.fields.filter((f) => SIX_DIGIT.test(f.id) && f.id.startsWith(`${id}`) && f.id.slice(0, 5) === id);
}

function jobsOfField(id: string): Job[] {
  const ids = new Set<string>(getField(id)?.jobs ?? []);
  for (const p of programsOf(id)) p.jobs.forEach((j) => ids.add(j));
  return Array.from(ids)
    .map((j) => getJob(j))
    .filter((j): j is Job => !!j);
}

export function fieldIds(): string[] {
  return CERT_GRAPH.fields.filter((f) => FOUR_DIGIT.test(f.id) && jobsOfField(f.id).length > 0).map((f) => f.id);
}

export function jobPage(id: string): JobPage | null {
  const j = getJob(id) as Job | undefined;
  if (!j) return null;
  return {
    id: j.id,
    soc: j.soc,
    title: j.title,
    source: j.source,
    jobZone: j.jobZone,
    level: j.level ? levelView(j.level) : null,
    pay: payForSoc(j.soc),
    certs: cap(certRows([...j.certs, ...j.certs, ...(j.relatedCerts ?? [])])),
    fields: cap(
      Array.from(new Set(j.fields))
        .filter((f) => !!getField(f) && fieldPageId(f) !== null)
        .sort((a, b) => b.length - a.length || a.localeCompare(b))
        .map((f) => ({ id: f, label: fieldTitle(f), meta: `CIP ${f}` })),
    ),
    ladder: ladderTo(j.level),
    esco: j.esco.filter(([, match]) => match === "exactMatch" || match === "closeMatch").slice(0, 3).map(([url, match]) => ({ url, match })),
    licenseFinder: j.licenseFinder,
  };
}

function jobRow(x: Job): LinkRow {
  return { id: x.id, label: x.title, meta: `SOC ${x.soc}${x.level ? ` · ${levelLabel(x.level)}` : ""}` };
}

function stems(text: string): Set<string> {
  return new Set(text.toLowerCase().split(/[^a-z]+/).filter((w) => w.length > 3).map((w) => w.slice(0, 6)));
}

function bySpecificity(fieldIds: string[], title = "") {
  const want = stems(title);
  const overlap = (j: Job) => {
    let n = 0;
    stems(j.title).forEach((w) => want.has(w) && n++);
    return n;
  };
  return (a: Job, b: Job) => {
    const da = a.fields.some((f) => fieldIds.includes(f)) ? 0 : 1;
    const db = b.fields.some((f) => fieldIds.includes(f)) ? 0 : 1;
    return da - db || overlap(b) - overlap(a) || a.fields.length - b.fields.length || a.title.localeCompare(b.title);
  };
}

export function fieldPage(id: string): FieldPage | null {
  if (!FOUR_DIGIT.test(id)) return null;
  const f = getField(id);
  if (!f) return null;
  const jobs = jobsOfField(id);
  if (!jobs.length) return null;
  const programs = programsOf(id);
  const own = [id, ...programs.map((p) => p.id)];
  const familyId = id.slice(0, 2);
  const levels = Array.from(new Set([...f.levels, ...programs.flatMap((p) => p.levels)])).sort();
  return {
    id,
    title: fieldTitle(id),
    source: f.source,
    family: getField(familyId) ? { id: familyId, label: fieldTitle(familyId), meta: `CIP ${familyId}` } : null,
    levels: levels.map(levelView),
    programs: programs.map((p) => {
      const pj = p.jobs.map((x) => getJob(x)).filter((x): x is Job => !!x).sort(bySpecificity([p.id], p.title));
      return { id: p.id, title: fieldTitle(p.id), topJobs: pj.slice(0, 2).map(jobRow), jobCount: pj.length };
    }),
    jobs: cap([...jobs].sort(bySpecificity(own, fieldTitle(id))).map((x) => ({ ...jobRow(x), pay: payForSoc(x.soc) })), FIELD_LIST_CAP),
    certs: cap(certRows(jobs.flatMap((x) => [...x.certs, ...(x.relatedCerts ?? [])])), FIELD_LIST_CAP),
    indexable: jobs.length >= 2,
    ladder: ladderTo(levels.filter((l) => l.startsWith("isced-")).pop() ?? null),
  };
}
