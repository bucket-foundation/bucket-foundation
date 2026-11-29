import raw from "./esco-data.json";

export interface EscoOccupation {
  uri: string;
  title: string;
  onet: [string, string][];
  essential: string[];
  optional: string[];
  regulated: boolean;
  skillsFetched: boolean;
}

const data = raw as unknown as { skillUriPrefix: string; occupations: EscoOccupation[]; skills: Record<string, string> };

export const ESCO_OCCUPATIONS = data.occupations;
export const ESCO_SKILLS = data.skills;
export const ESCO_SKILL_URI_PREFIX = data.skillUriPrefix;

export function escoSkillUri(id: string): string {
  return ESCO_SKILL_URI_PREFIX + id;
}

export function escoForJob(onetId: string): EscoOccupation[] {
  return ESCO_OCCUPATIONS.filter((o) => o.onet.some(([id]) => id === onetId));
}
