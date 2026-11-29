import type { Provenance, Stage } from "../types";

export const NODE_KINDS = ["level", "cert", "job", "field", "branch", "atom", "canon", "pack", "outcome", "track", "language", "root"] as const;
export type NodeKind = (typeof NODE_KINDS)[number];

export const STAGES: Stage[] = ["k12", "vocational", "undergrad", "grad", "professional", "language"];

export interface GraphNode {
  id: string;
  kind: NodeKind;
  label: string;
  level?: string;
  stage?: Stage;
  branch?: string;
  language?: string;
  body?: string;
  sources?: string[];
  url?: string;
}

export interface GraphEdge {
  source: string;
  target: string;
  kind: string;
  provenance: Provenance;
}

export interface GraphLevel {
  id: string;
  code: string;
  name: string;
  framework: string;
  stage: Stage;
}

export interface ExplorerData {
  levels: GraphLevel[];
  nodes: GraphNode[];
  edges: GraphEdge[];
}

export interface PackedGraph {
  v: 1;
  levels: GraphLevel[];
  kinds: string[];
  edgeKinds: string[];
  branches: string[];
  languages: string[];
  ids: string[];
  labels: string[];
  cols: number[];
  meta: (PackedMeta | 0)[];
  edges: number[];
}

export interface PackedMeta {
  b?: string;
  s?: string[];
  u?: string;
  st?: number;
}
