import type { Provenance } from "./types";

export type UnifiedNodeType = "level" | "deck" | "atom" | "cert" | "job" | "field" | "pack" | "track" | "outcome" | "canonBranch" | "canonFigure" | "canonWork" | "language" | "rootFamily";

export interface UnifiedNode {
  id: string;
  type: UnifiedNodeType;
  label: string;
  stub?: boolean;
  [k: string]: unknown;
}

export interface UnifiedEdge {
  s: string;
  t: string;
  type: string;
  prov: Provenance;
  w?: number;
  url?: string;
}

export interface UnifiedGraph {
  nodes: UnifiedNode[];
  edges: UnifiedEdge[];
}

export async function loadUnifiedGraph(): Promise<UnifiedGraph> {
  return (await import("./unified.json")).default as unknown as UnifiedGraph;
}
