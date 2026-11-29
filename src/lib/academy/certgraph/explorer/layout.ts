import type { IndexedGraph } from "./adapter";
import { NODE_KINDS, type NodeKind } from "./schema";

export const LEVEL_KIND = 0;
const BRANCH_KIND = NODE_KINDS.indexOf("branch");
export const CELL = 16;
const HEADER = 90;
const LANE_GAP = 46;

export const LANES: { id: string; label: string; kinds: NodeKind[] }[] = [
  { id: "cert", label: "Certifications", kinds: ["cert"] },
  { id: "job", label: "Jobs", kinds: ["job"] },
  { id: "field", label: "Fields", kinds: ["field"] },
  { id: "atom", label: "Atoms", kinds: ["atom", "branch"] },
  { id: "canon", label: "Canon", kinds: ["canon"] },
  { id: "polingual", label: "Polingual", kinds: ["pack", "language", "root", "track"] },
  { id: "outcome", label: "Outcomes", kinds: ["outcome"] },
];

const LANE_OF_KIND = new Map<number, number>();
LANES.forEach((l, i) => l.kinds.forEach((k) => LANE_OF_KIND.set(NODE_KINDS.indexOf(k), i)));

export interface Positions {
  x: Float32Array;
  y: Float32Array;
}

export interface Column {
  key: string;
  label: string;
  sub?: string;
  x: number;
  level: number;
}

export interface Lane {
  id: string;
  label: string;
  y0: number;
  y1: number;
}

export interface Layout extends Positions {
  columns: Column[];
  lanes: Lane[];
  col: Int16Array;
  lane: Int8Array;
  size: Float32Array;
  degree: Uint32Array;
  colW: number;
}

export function laneOfKind(kind: number): number {
  return LANE_OF_KIND.get(kind) ?? LANES.length - 1;
}

function groupKey(g: IndexedGraph, i: number): [string, string] {
  const kind = NODE_KINDS[g.kind[i]];
  const branch = g.branch[i] >= 0 ? g.packed.branches[g.branch[i]] : "";
  if (kind === "atom" || (kind === "branch" && !g.packed.ids[i].startsWith("canon:"))) return [`deck:${branch}`, branch || "Atoms"];
  if (kind === "canon" || kind === "branch") return [`canon:${branch}`, branch || "Canon"];
  if (kind === "pack" || kind === "language" || kind === "root" || kind === "track") return ["polingual", "Polingual"];
  return ["other", "No level"];
}

export function degrees(g: IndexedGraph): Uint32Array {
  const d = new Uint32Array(g.n);
  for (let i = 0; i < g.n; i++) d[i] = g.adjStart[i + 1] - g.adjStart[i];
  return d;
}

export function levelLayout(g: IndexedGraph, visible?: Uint8Array, aspect = 0.5): Layout {
  const vis = visible ?? new Uint8Array(g.n).fill(1);
  const degree = degrees(g);
  const levels = g.packed.levels;
  const BRANCH = NODE_KINDS.indexOf("branch");
  const columns: Column[] = levels.map((l, i) => ({
    key: `level:${l.id}`,
    label: `${l.framework.split(" ")[0]} ${l.code}`,
    sub: l.name,
    x: 0,
    level: i,
  }));
  const colIndex = new Map(columns.map((c, i) => [c.key, i]));
  const col = new Int16Array(g.n).fill(-1);
  const lane = new Int8Array(g.n).fill(-1);
  const place = (i: number, key: string, label: string) => {
    let c = colIndex.get(key);
    if (c === undefined) {
      c = columns.length;
      columns.push({ key, label, x: 0, level: -1 });
      colIndex.set(key, c);
    }
    col[i] = c;
  };
  for (let i = 0; i < g.n; i++) {
    if (g.kind[i] === LEVEL_KIND) {
      col[i] = Math.max(0, g.level[i]);
      continue;
    }
    lane[i] = laneOfKind(g.kind[i]);
    if (g.kind[i] === BRANCH) continue;
    if (g.level[i] >= 0) {
      col[i] = g.level[i];
      continue;
    }
    if (vis[i]) place(i, ...groupKey(g, i));
  }
  for (let i = 0; i < g.n; i++) {
    if (g.kind[i] !== BRANCH || !vis[i]) continue;
    const [key, label] = groupKey(g, i);
    if (colIndex.has(key)) col[i] = colIndex.get(key)!;
    else place(i, "branches", "Branches");
  }
  const extra = columns.slice(levels.length).sort((a, b) => a.key.localeCompare(b.key));
  const remap = new Map<number, number>();
  extra.forEach((c, k) => remap.set(colIndex.get(c.key)!, levels.length + k));
  columns.splice(levels.length, extra.length, ...extra);
  for (let i = 0; i < g.n; i++) if (remap.has(col[i])) col[i] = remap.get(col[i])!;

  const cells: number[][][] = LANES.map(() => columns.map(() => []));
  for (let i = 0; i < g.n; i++) if (vis[i] && lane[i] >= 0 && col[i] >= 0) cells[lane[i]][col[i]].push(i);
  const nCols = columns.length;
  const perLane = cells.map((lc) => {
    const max = Math.max(0, ...lc.map((c) => c.length));
    return max ? Math.min(24, Math.max(3, Math.ceil(Math.sqrt(max / (aspect * nCols))))) : 0;
  });
  const colW = Math.max(...perLane, 3) * CELL + 44;
  columns.forEach((c, k) => (c.x = (k + (k >= levels.length ? 0.4 : 0)) * colW));

  const x = new Float32Array(g.n);
  const y = new Float32Array(g.n);
  const size = new Float32Array(g.n);
  const lanes: Lane[] = [];
  let top = HEADER;
  LANES.forEach((l, li) => {
    const per = perLane[li];
    if (!per) return;
    const rows = Math.max(...cells[li].map((c) => Math.ceil(c.length / per)));
    const y0 = top;
    cells[li].forEach((list, c) => {
      list.sort((a, b) => degree[b] - degree[a] || a - b);
      const cols = Math.min(per, list.length);
      const left = columns[c].x - ((cols - 1) * CELL) / 2;
      list.forEach((i, k) => {
        x[i] = left + (k % per) * CELL;
        y[i] = y0 + CELL / 2 + Math.floor(k / per) * CELL;
      });
    });
    top = y0 + rows * CELL + LANE_GAP;
    lanes.push({ id: l.id, label: l.label, y0: y0 - 14, y1: y0 + rows * CELL + 6 });
  });
  for (let i = 0; i < g.n; i++) {
    size[i] = Math.min(CELL * 0.46, 2.6 + Math.log2(1 + degree[i]) * 0.9);
    if (g.kind[i] === LEVEL_KIND) {
      x[i] = columns[col[i]].x;
      y[i] = 30;
      size[i] = 11;
    }
  }
  return { x, y, columns, lanes, col, lane, size, degree, colW };
}

export interface Bundle {
  ax: number;
  ay: number;
  bx: number;
  by: number;
  count: number;
}

export function laneBundles(g: IndexedGraph, L: Layout, visible: Uint8Array, sourcedOnly: boolean): Bundle[] {
  const cy = new Map<number, number>();
  L.lanes.forEach((l) => cy.set(LANES.findIndex((x) => x.id === l.id), (l.y0 + l.y1) / 2));
  const acc = new Map<string, Bundle>();
  for (let e = 0; e < g.m; e++) {
    const a = g.esrc[e];
    const b = g.edst[e];
    if (!visible[a] || !visible[b] || L.lane[a] < 0 || L.lane[b] < 0) continue;
    if (g.kind[a] === BRANCH_KIND || g.kind[b] === BRANCH_KIND) continue;
    if (sourcedOnly && !g.eprov[e]) continue;
    const ka = L.col[a] * 16 + L.lane[a];
    const kb = L.col[b] * 16 + L.lane[b];
    if (ka === kb) continue;
    const [p, q] = ka < kb ? [a, b] : [b, a];
    const key = `${Math.min(ka, kb)}-${Math.max(ka, kb)}`;
    const hit = acc.get(key);
    if (hit) hit.count++;
    else
      acc.set(key, {
        ax: L.columns[L.col[p]].x,
        ay: cy.get(L.lane[p]) ?? 0,
        bx: L.columns[L.col[q]].x,
        by: cy.get(L.lane[q]) ?? 0,
        count: 1,
      });
  }
  return Array.from(acc.values()).sort((a, b) => a.count - b.count);
}

export function forceStep(g: IndexedGraph, p: Positions, v: Positions, visible: Uint8Array, alpha: number): void {
  const cell = 40;
  const grid = new Map<number, number[]>();
  const key = (cx: number, cy: number) => cx * 100003 + cy;
  for (let i = 0; i < g.n; i++) {
    if (!visible[i]) continue;
    const k = key(Math.floor(p.x[i] / cell), Math.floor(p.y[i] / cell));
    const b = grid.get(k);
    if (b) b.push(i);
    else grid.set(k, [i]);
  }
  for (let i = 0; i < g.n; i++) {
    if (!visible[i]) continue;
    const cx = Math.floor(p.x[i] / cell);
    const cy = Math.floor(p.y[i] / cell);
    for (let ox = -1; ox <= 1; ox++)
      for (let oy = -1; oy <= 1; oy++) {
        const b = grid.get(key(cx + ox, cy + oy));
        if (!b) continue;
        for (const j of b) {
          if (j <= i) continue;
          let dx = p.x[i] - p.x[j];
          let dy = p.y[i] - p.y[j];
          let d2 = dx * dx + dy * dy;
          if (d2 > cell * cell) continue;
          if (d2 < 0.01) {
            dx = (i % 7) - 3 || 1;
            dy = (j % 5) - 2 || 1;
            d2 = dx * dx + dy * dy;
          }
          const f = (alpha * 60) / d2;
          v.x[i] += dx * f;
          v.y[i] += dy * f;
          v.x[j] -= dx * f;
          v.y[j] -= dy * f;
        }
      }
  }
  for (let e = 0; e < g.m; e++) {
    const a = g.esrc[e];
    const b = g.edst[e];
    if (!visible[a] || !visible[b]) continue;
    const dx = p.x[b] - p.x[a];
    const dy = p.y[b] - p.y[a];
    const d = Math.sqrt(dx * dx + dy * dy) || 1;
    const f = (alpha * 0.02 * (d - 30)) / d;
    v.x[a] += dx * f;
    v.y[a] += dy * f;
    v.x[b] -= dx * f;
    v.y[b] -= dy * f;
  }
  let mx = 0;
  let my = 0;
  let n = 0;
  for (let i = 0; i < g.n; i++) {
    if (!visible[i]) continue;
    mx += p.x[i];
    my += p.y[i];
    n++;
  }
  mx /= n || 1;
  my /= n || 1;
  for (let i = 0; i < g.n; i++) {
    if (!visible[i]) continue;
    v.x[i] -= (p.x[i] - mx) * 0.0005 * alpha;
    v.y[i] -= (p.y[i] - my) * 0.0005 * alpha;
    v.x[i] *= 0.6;
    v.y[i] *= 0.6;
    p.x[i] += Math.max(-20, Math.min(20, v.x[i]));
    p.y[i] += Math.max(-20, Math.min(20, v.y[i]));
  }
}

export function bounds(p: Positions, visible: Uint8Array): [number, number, number, number] {
  let x0 = Infinity;
  let y0 = Infinity;
  let x1 = -Infinity;
  let y1 = -Infinity;
  for (let i = 0; i < p.x.length; i++) {
    if (!visible[i]) continue;
    x0 = Math.min(x0, p.x[i]);
    y0 = Math.min(y0, p.y[i]);
    x1 = Math.max(x1, p.x[i]);
    y1 = Math.max(y1, p.y[i]);
  }
  return x0 === Infinity ? [0, 0, 1, 1] : [x0, y0, x1, y1];
}
