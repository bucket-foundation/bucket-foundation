import type { CertGraph } from "../index";
import type { UnifiedGraph, UnifiedNodeType } from "./unified-types";
import type { Provenance, Stage } from "../types";
import {
  NODE_KINDS,
  STAGES,
  type ExplorerData,
  type GraphEdge,
  type GraphLevel,
  type GraphNode,
  type NodeKind,
  type PackedGraph,
  type PackedMeta,
} from "./schema";

export const NODE_STRIDE = 6;
export const EDGE_STRIDE = 4;

type WithTyped = CertGraph & { nodes?: GraphNode[]; edges?: GraphEdge[] };

export function fromCertGraph(g: WithTyped): ExplorerData {
  const levels = g.levels.map(({ id, code, name, framework, stage }) => ({ id, code, name, framework, stage }));
  const nodes = new Map<string, GraphNode>();
  const edges: GraphEdge[] = [];
  const add = (n: GraphNode) => {
    if (!nodes.has(n.id)) nodes.set(n.id, n);
  };
  const link = (source: string, target: string, kind: string, provenance: Provenance = "sourced") =>
    edges.push({ source, target, kind, provenance });
  const branchNode = (b: string) => add({ id: `branch:${b}`, kind: "branch", label: b, branch: b });

  levels.forEach((l, i) => {
    add({ id: `level:${l.id}`, kind: "level", label: `${l.framework.split(" ")[0]} ${l.code}`, level: l.id, stage: l.stage, body: l.name });
    const prev = levels[i - 1];
    if (prev && prev.framework === l.framework) link(`level:${prev.id}`, `level:${l.id}`, "ladder");
  });

  for (const c of g.certs) {
    const id = `cert:${c.id}`;
    const langBranch = c.branches.find((b) => b.startsWith("lang-"));
    add({
      id,
      kind: "cert",
      label: c.name,
      level: c.level,
      stage: c.stage,
      branch: c.branches[0],
      language: c.language,
      body: c.body,
      sources: c.sources,
    });
    for (const l of c.levels ?? [c.level]) link(id, `level:${l}`, "at-level");
    for (const b of c.branches) {
      branchNode(b);
      link(id, `branch:${b}`, "branch", c.branchProvenance);
    }
    for (const j of c.jobs) link(id, `job:${j}`, "qualifies", c.socProvenance);
    if (c.pack) link(id, `pack:${c.pack}`, "pack");
    for (const a of c.cefrAtoms) {
      const branch = langBranch ?? c.branches[0];
      add({ id: `atom:${a}`, kind: "atom", label: a, level: c.level, branch, url: `/research-os/learn/${branch}/${a}` });
      link(id, `atom:${a}`, "atom");
    }
  }

  for (const j of g.jobs) {
    add({
      id: `job:${j.id}`,
      kind: "job",
      label: j.title,
      level: j.level ?? undefined,
      branch: j.branches[0],
      body: `SOC ${j.soc}`,
      sources: [j.source],
    });
    if (j.level) link(`job:${j.id}`, `level:${j.level}`, "at-level");
    for (const f of j.fields) link(`field:${f}`, `job:${j.id}`, "field");
  }

  for (const f of g.fields) {
    add({ id: `field:${f.id}`, kind: "field", label: f.title, level: f.levels[0], body: `CIP ${f.id}`, sources: [f.source] });
  }

  for (const p of g.packs) {
    add({ id: `pack:${p.id}`, kind: "pack", label: p.name ?? p.id, language: p.language, sources: [p.source], stage: "language" });
  }

  for (const n of g.nodes ?? []) nodes.set(n.id, n);
  edges.push(...(g.edges ?? []));

  const kept = edges.filter((e) => nodes.has(e.source) && nodes.has(e.target));
  return { levels, nodes: Array.from(nodes.values()), edges: kept };
}

const UNIFIED_KIND: Record<UnifiedNodeType, NodeKind> = {
  level: "level",
  deck: "branch",
  canonBranch: "branch",
  atom: "atom",
  cert: "cert",
  job: "job",
  field: "field",
  pack: "pack",
  track: "track",
  outcome: "outcome",
  canonFigure: "canon",
  canonWork: "canon",
  language: "language",
  rootFamily: "root",
};

const str = (v: unknown) => (typeof v === "string" && v ? v : undefined);

export function levelFromId(id: string): GraphLevel {
  const [fw, code] = id.split("-");
  return {
    id,
    code: fw === "cefr" ? code.toUpperCase() : code,
    framework: fw === "cefr" ? "CEFR" : "ISCED 2011",
    name: id,
    stage: fw === "cefr" ? "language" : "k12",
  };
}

export function fromUnified(u: UnifiedGraph): ExplorerData {
  const levels: GraphLevel[] = u.nodes
    .filter((n) => n.type === "level")
    .map((n) => {
      const l = levelFromId(n.id.replace(/^level:/, ""));
      return { ...l, name: n.label, stage: (str(n.stage) as Stage | undefined) ?? l.stage };
    })
    .sort((a, b) => (a.framework === b.framework ? a.code.localeCompare(b.code) : a.framework === "CEFR" ? 1 : -1));
  const levelOf = new Map<string, string>();
  const branchOf = new Map<string, string>();
  const langOf = new Map<string, string>();
  for (const e of u.edges) {
    if (e.t.startsWith("level:") && !levelOf.has(e.s)) levelOf.set(e.s, e.t.slice(6));
    if (e.t.startsWith("deck:") && !branchOf.has(e.s)) branchOf.set(e.s, e.t.slice(5));
    if (e.t.startsWith("canon:") && !branchOf.has(e.s)) branchOf.set(e.s, e.t.slice(6));
    if (e.t.startsWith("lang:") && !langOf.has(e.s)) langOf.set(e.s, e.t.slice(5));
  }
  const nodes: GraphNode[] = u.nodes.map((n) => {
    const kind = UNIFIED_KIND[n.type] ?? "canon";
    const local = n.id.slice(n.id.indexOf(":") + 1);
    const deck = str(n.deck) ?? branchOf.get(n.id);
    const sources = [str(n.source), str(n.url)].filter((x): x is string => !!x && /^https?:/.test(x));
    const body = str(n.body) ?? str(n.kind) ?? (typeof n.year === "string" ? n.year : undefined);
    return {
      id: n.id,
      kind,
      label: n.label,
      level: n.type === "level" ? local : levelOf.get(n.id),
      stage: str(n.stage) as Stage | undefined,
      branch: n.type === "deck" || n.type === "canonBranch" ? local : deck,
      language: str(n.language) ?? langOf.get(n.id) ?? (n.type === "language" ? local : undefined),
      body,
      sources: sources.length ? sources : undefined,
      url: n.type === "atom" && deck ? `/research-os/learn/${deck}/${local}` : undefined,
    };
  });
  const ids = new Set(nodes.map((n) => n.id));
  const edges: GraphEdge[] = u.edges
    .filter((e) => ids.has(e.s) && ids.has(e.t))
    .map((e) => ({ source: e.s, target: e.t, kind: e.type, provenance: e.prov }));
  return { levels, nodes, edges };
}

export function packGraph(data: ExplorerData): PackedGraph {
  const idx = <T>(list: T[], map: Map<T, number>, v: T | undefined) => {
    if (v === undefined || v === null) return -1;
    let i = map.get(v);
    if (i === undefined) {
      i = list.length;
      list.push(v);
      map.set(v, i);
    }
    return i;
  };
  const levelIdx = new Map(data.levels.map((l, i) => [l.id, i]));
  const branches: string[] = [];
  const bMap = new Map<string, number>();
  const languages: string[] = [];
  const lMap = new Map<string, number>();
  const edgeKinds: string[] = [];
  const ekMap = new Map<string, number>();
  const nodeIdx = new Map<string, number>();
  const ids: string[] = [];
  const labels: string[] = [];
  const cols: number[] = [];
  const meta: (PackedMeta | 0)[] = [];

  data.nodes.forEach((n, i) => {
    nodeIdx.set(n.id, i);
    ids.push(n.id);
    labels.push(n.label);
    const lv = n.level !== undefined ? levelIdx.get(n.level) ?? -1 : -1;
    const stage = n.stage ?? (lv >= 0 ? data.levels[lv].stage : undefined);
    const sourced = n.kind === "level" || n.kind === "branch" || (n.sources?.length ?? 0) > 0 ? 1 : 0;
    cols.push(
      NODE_KINDS.indexOf(n.kind),
      lv,
      stage ? STAGES.indexOf(stage) : -1,
      idx(branches, bMap, n.branch),
      idx(languages, lMap, n.language),
      sourced,
    );
    const m: PackedMeta = {};
    if (n.body) m.b = n.body;
    if (n.sources?.length) m.s = n.sources;
    if (n.url) m.u = n.url;
    meta.push(Object.keys(m).length ? m : 0);
  });

  const edges: number[] = [];
  for (const e of data.edges) {
    const s = nodeIdx.get(e.source);
    const t = nodeIdx.get(e.target);
    if (s === undefined || t === undefined) continue;
    edges.push(s, t, idx(edgeKinds, ekMap, e.kind), e.provenance === "sourced" ? 1 : 0);
  }

  return { v: 1, levels: data.levels, kinds: [...NODE_KINDS], edgeKinds, branches, languages, ids, labels, cols, meta, edges };
}

export interface IndexedGraph {
  packed: PackedGraph;
  n: number;
  m: number;
  kind: Uint8Array;
  level: Int16Array;
  stage: Int8Array;
  branch: Int16Array;
  language: Int16Array;
  sourced: Uint8Array;
  esrc: Uint32Array;
  edst: Uint32Array;
  ekind: Uint8Array;
  eprov: Uint8Array;
  adjStart: Uint32Array;
  adjNode: Uint32Array;
  adjEdge: Uint32Array;
  byId: Map<string, number>;
  lower: string[];
}

export function unpackGraph(p: PackedGraph): IndexedGraph {
  const n = p.ids.length;
  const m = p.edges.length / EDGE_STRIDE;
  const kind = new Uint8Array(n);
  const level = new Int16Array(n);
  const stage = new Int8Array(n);
  const branch = new Int16Array(n);
  const language = new Int16Array(n);
  const sourced = new Uint8Array(n);
  for (let i = 0; i < n; i++) {
    const o = i * NODE_STRIDE;
    kind[i] = p.cols[o];
    level[i] = p.cols[o + 1];
    stage[i] = p.cols[o + 2];
    branch[i] = p.cols[o + 3];
    language[i] = p.cols[o + 4];
    sourced[i] = p.cols[o + 5];
  }
  const esrc = new Uint32Array(m);
  const edst = new Uint32Array(m);
  const ekind = new Uint8Array(m);
  const eprov = new Uint8Array(m);
  const deg = new Uint32Array(n + 1);
  for (let e = 0; e < m; e++) {
    const o = e * EDGE_STRIDE;
    esrc[e] = p.edges[o];
    edst[e] = p.edges[o + 1];
    ekind[e] = p.edges[o + 2];
    eprov[e] = p.edges[o + 3];
    deg[esrc[e] + 1]++;
    deg[edst[e] + 1]++;
  }
  for (let i = 0; i < n; i++) deg[i + 1] += deg[i];
  const adjStart = deg.slice();
  const fill = deg.slice(0, n);
  const adjNode = new Uint32Array(m * 2);
  const adjEdge = new Uint32Array(m * 2);
  for (let e = 0; e < m; e++) {
    let k = fill[esrc[e]]++;
    adjNode[k] = edst[e];
    adjEdge[k] = e;
    k = fill[edst[e]]++;
    adjNode[k] = esrc[e];
    adjEdge[k] = e;
  }
  const g: IndexedGraph = {
    packed: p,
    n,
    m,
    kind,
    level,
    stage,
    branch,
    language,
    sourced,
    esrc,
    edst,
    ekind,
    eprov,
    adjStart,
    adjNode,
    adjEdge,
    byId: new Map(p.ids.map((id, i) => [id, i])),
    lower: p.labels.map((l) => l.toLowerCase()),
  };
  inferLevels(g);
  return g;
}

export function inferLevels(g: IndexedGraph): void {
  for (let pass = 0; pass < 3; pass++) {
    for (let i = 0; i < g.n; i++) {
      if (g.level[i] >= 0) continue;
      const counts = new Map<number, number>();
      for (let k = g.adjStart[i]; k < g.adjStart[i + 1]; k++) {
        const lv = g.level[g.adjNode[k]];
        if (lv >= 0) counts.set(lv, (counts.get(lv) ?? 0) + 1);
      }
      let best = -1;
      let bestC = 0;
      for (const [lv, c] of Array.from(counts)) if (c > bestC || (c === bestC && lv < best)) [best, bestC] = [lv, c];
      if (best >= 0) g.level[i] = -2 - best;
    }
    for (let i = 0; i < g.n; i++) if (g.level[i] <= -2) g.level[i] = -2 - g.level[i];
  }
}

export function nodeKind(g: IndexedGraph, i: number): NodeKind {
  return NODE_KINDS[g.kind[i]];
}

export function nodeStage(g: IndexedGraph, i: number): Stage | undefined {
  if (g.stage[i] >= 0) return STAGES[g.stage[i]];
  return g.level[i] >= 0 ? g.packed.levels[g.level[i]].stage : undefined;
}

export function neighbors(g: IndexedGraph, i: number): number[] {
  return Array.from(g.adjNode.subarray(g.adjStart[i], g.adjStart[i + 1]));
}

export function search(g: IndexedGraph, q: string, limit = 8, kind?: NodeKind): number[] {
  const s = q.trim().toLowerCase();
  if (!s) return [];
  const want = kind ? NODE_KINDS.indexOf(kind) : -1;
  const pre: number[] = [];
  const mid: number[] = [];
  for (let i = 0; i < g.n && pre.length < limit; i++) {
    if (want >= 0 && g.kind[i] !== want) continue;
    const at = g.lower[i].indexOf(s);
    if (at === 0) pre.push(i);
    else if (at > 0 && mid.length < limit) mid.push(i);
  }
  return [...pre, ...mid].slice(0, limit);
}

const K12 = STAGES.indexOf("k12");

export function pathFromK12(g: IndexedGraph, target: number): number[] | null {
  const prev = new Int32Array(g.n).fill(-1);
  prev[target] = target;
  const queue = [target];
  for (let h = 0; h < queue.length; h++) {
    const u = queue[h];
    if (g.kind[u] === 0 && g.stage[u] === K12) {
      const path: number[] = [];
      for (let x = u; ; x = prev[x]) {
        path.push(x);
        if (x === target) break;
      }
      return path;
    }
    for (let k = g.adjStart[u]; k < g.adjStart[u + 1]; k++) {
      const v = g.adjNode[k];
      if (prev[v] !== -1) continue;
      if (g.level[v] > g.level[u] && g.level[u] >= 0) continue;
      if (g.level[target] >= 0 && g.level[v] > g.level[target]) continue;
      prev[v] = u;
      queue.push(v);
    }
  }
  return null;
}

export function ladderToGoal(g: IndexedGraph, goal: number, maxNodes = 160): Set<number> {
  const keep = new Set<number>([goal]);
  const kind = (k: NodeKind) => NODE_KINDS.indexOf(k);
  const STEP = new Set([kind("cert"), kind("field"), kind("atom"), kind("branch"), kind("level"), kind("outcome")]);
  const CERT_STEP = new Set([kind("level"), kind("atom"), kind("branch")]);
  const below = (u: number, v: number) => g.level[v] < 0 || (g.level[u] >= 0 && g.level[v] <= g.level[u]);
  const add = (v: number) => keep.size < maxNodes && keep.add(v);
  pathFromK12(g, goal)?.forEach(add);
  for (let k = g.adjStart[goal]; k < g.adjStart[goal + 1]; k++) {
    const v = g.adjNode[k];
    if (!STEP.has(g.kind[v]) || !below(goal, v)) continue;
    add(v);
    if (g.kind[v] !== kind("cert")) continue;
    pathFromK12(g, v)?.forEach(add);
    for (let q = g.adjStart[v]; q < g.adjStart[v + 1]; q++) {
      const w = g.adjNode[q];
      if (CERT_STEP.has(g.kind[w]) && below(v, w)) add(w);
    }
  }
  return keep;
}
