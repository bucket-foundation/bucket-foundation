export type OutcomeKind = "exam" | "license" | "job" | "visa";

export interface OutcomePay {
  basis: "occupation-median" | "published-rate";
  occupation: string;
  soc?: string;
  socGroup?: boolean;
  amount: string;
  source: string;
}

export interface OutcomeUnlock {
  id: string;
  source: string;
  quote?: string;
}

export interface Outcome {
  id: string;
  kind: OutcomeKind;
  name: string;
  framework: string;
  code: string;
  levels: string[];
  unlocks: OutcomeUnlock[];
  pay?: OutcomePay;
  sources: string[];
}

export interface Track {
  id: string;
  domain: string;
  language?: string;
  targetOutcome: string;
  level: string;
  atomIds: string[];
}
