import type { ExplorerData, GraphEdge, GraphNode, GraphLevel, NodeKind } from "./schema";

function rng(seed: number) {
  let s = seed >>> 0;
  return () => {
    s = (s + 0x6d2b79f5) >>> 0;
    let t = s;
    t = Math.imul(t ^ (t >>> 15), t | 1);
    t ^= t + Math.imul(t ^ (t >>> 7), t | 61);
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
}

const BRANCHES = ["01-mathematics", "02-physics", "03-chemistry", "04-information", "05-biophysics", "06-cosmology", "07-mind", "lang-en", "lang-es"];

export function syntheticGraph(levels: GraphLevel[], nodeCount = 10000, edgeCount = 50000, seed = 7): ExplorerData {
  const r = rng(seed);
  const pick = <T>(a: T[]) => a[Math.floor(r() * a.length)];
  const nodes: GraphNode[] = [];
  const edges: GraphEdge[] = [];
  for (const l of levels) nodes.push({ id: `level:${l.id}`, kind: "level", label: l.code, level: l.id, stage: l.stage, body: l.name });
  for (const b of BRANCHES) nodes.push({ id: `branch:${b}`, kind: "branch", label: b, branch: b });
  const mix: [NodeKind, number][] = [["atom", 0.45], ["cert", 0.06], ["job", 0.2], ["field", 0.2], ["canon", 0.05], ["pack", 0.02], ["outcome", 0.02]];
  const byLevel: string[][] = levels.map(() => []);
  while (nodes.length < nodeCount) {
    let x = r();
    let kind: NodeKind = "atom";
    for (const [k, p] of mix) if ((x -= p) <= 0) { kind = k; break; }
    const li = Math.floor(r() * levels.length);
    const branch = li >= 9 ? pick(BRANCHES.slice(7)) : pick(BRANCHES);
    const id = `${kind}:syn-${nodes.length}`;
    nodes.push({
      id,
      kind,
      label: `${kind} ${nodes.length} ${branch.replace(/^\d+-/, "")}`,
      level: levels[li].id,
      branch,
      language: branch.startsWith("lang-") ? branch.slice(5) : undefined,
      sources: r() < 0.7 ? [`https://example.org/${nodes.length}`] : undefined,
      url: kind === "atom" ? `/research-os/learn/${branch}/syn-${nodes.length}` : undefined,
    });
    byLevel[li].push(id);
    edges.push({ source: id, target: `level:${levels[li].id}`, kind: "at-level", provenance: "sourced" });
  }
  for (let i = 1; i < levels.length; i++) {
    if (levels[i].framework === levels[i - 1].framework)
      edges.push({ source: `level:${levels[i - 1].id}`, target: `level:${levels[i].id}`, kind: "ladder", provenance: "sourced" });
  }
  while (edges.length < edgeCount) {
    const li = Math.floor(r() * levels.length);
    const lj = Math.max(0, li - Math.floor(r() * 2));
    if (!byLevel[li].length || !byLevel[lj].length) continue;
    const a = pick(byLevel[li]);
    const b = pick(byLevel[lj]);
    if (a === b) continue;
    edges.push({ source: b, target: a, kind: "prereq", provenance: r() < 0.6 ? "sourced" : "editorial" });
  }
  return { levels, nodes, edges };
}
