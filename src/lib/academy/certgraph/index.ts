import raw from "./graph.json";
import { OUTCOMES } from "../outcomes/catalog";
import type { Outcome } from "../outcomes/types";

import type { Provenance, Stage } from "./types";

export type { Provenance, Stage } from "./types";

export interface Level {
  id: string;
  framework: string;
  code: string;
  name: string;
  stage: Stage;
}

export interface Cert {
  id: string;
  kind: "exam" | "license" | "certification";
  stage: Stage;
  level: string;
  levels?: string[];
  language?: string;
  name: string;
  body: string;
  branches: string[];
  atomBranches: string[];
  socs: string[];
  jobs: string[];
  pack?: string;
  tracks: string[];
  cefrAtoms: string[];
  atoms: { atom: string; score: number; topic: string }[];
  syllabus: { url: string | null; method: "syllabus" | "name"; topics: number } | null;
  socProvenance: Provenance;
  branchProvenance: Provenance;
  sources: string[];
}

export interface Job {
  id: string;
  soc: string;
  title: string;
  jobZone: number | null;
  level: string | null;
  onetEducationCategory?: number;
  branches: string[];
  fields: string[];
  certs: string[];
  relatedCerts: string[];
  certificateFields: string[];
  esco: [string, string][];
  licenseFinder: string;
  source: string;
}

export interface Field {
  id: string;
  family: string;
  title: string;
  jobs: string[];
  degrees: string[];
  jobProvenance: Provenance | null;
  levels: string[];
  source: string;
}

export interface Pack {
  id: string;
  language: string;
  name: string | null;
  cards: number | null;
  source: string;
}

export interface CertGraph {
  version: number;
  sources: Record<string, unknown>;
  mappings: Record<string, unknown>;
  levels: Level[];
  certs: Cert[];
  jobs: Job[];
  fields: Field[];
  packs: Pack[];
  tracks: { id: string; language: string; level: string; atoms: string[]; outcomes: string[] }[];
  decks: Record<string, number>;
  canon: { source: string; branches: { id: string; url: string; deck: string | null }[]; figures: { id: string; name: string; branches: string[]; works: { id: string; title: string; year?: string }[] }[] };
  polingual: { languages: { lang: string; photons: number; words: number; roots: number }[]; rootFamilies: { rootLang: string; roots: number; words: number; byLang: Record<string, number> }[]; etymology: { lang: string; ancLang: string; rel: string; words: number }[] };
  unified: { nodeTypes: string[]; edgeTypes: string[]; file: string };
}

export const CERT_GRAPH = raw as unknown as CertGraph;

const jobIndex = new Map(CERT_GRAPH.jobs.map((j) => [j.id, j]));
const certIndex = new Map(CERT_GRAPH.certs.map((c) => [c.id, c]));
const fieldIndex = new Map(CERT_GRAPH.fields.map((f) => [f.id, f]));

export function getJob(id: string): Job | undefined {
  return jobIndex.get(id);
}

export function getCert(id: string): Cert | undefined {
  return certIndex.get(id);
}

export function getField(id: string): Field | undefined {
  return fieldIndex.get(id);
}

export function certsForBranch(branch: string): Cert[] {
  return CERT_GRAPH.certs.filter((c) => c.branches.includes(branch));
}

export function jobsForField(fieldId: string): Job[] {
  return (fieldIndex.get(fieldId)?.jobs ?? []).map((id) => jobIndex.get(id)).filter((j): j is Job => !!j);
}

export function certsForLevel(levelId: string): Cert[] {
  return CERT_GRAPH.certs.filter((c) => c.level === levelId || c.levels?.includes(levelId));
}

export function outcomesForJob(jobId: string): Outcome[] {
  const j = jobIndex.get(jobId);
  return j ? OUTCOMES.filter((o) => o.pay?.soc === j.soc) : [];
}
