import raw from "./degrees-data.json";
import type { Stage } from "./types";

export interface DegreeRow {
  id: string;
  kind: "degree" | "certificate";
  stage: Stage;
  level: string;
  award: number;
  name: string;
  cip: string;
  completions: number;
  institutions: number;
  jobs: string[];
  levelProvenance: "editorial";
  source: string;
}

export const DEGREES = (raw as unknown as { degrees: DegreeRow[] }).degrees;

const byId = new Map(DEGREES.map((d) => [d.id, d]));

export function getDegree(id: string): DegreeRow | undefined {
  return byId.get(id);
}

export function degreesForField(cip: string): DegreeRow[] {
  return DEGREES.filter((d) => d.cip === cip);
}
