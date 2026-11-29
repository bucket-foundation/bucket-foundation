"use client";

import { useCallback, useEffect, useMemo, useRef, useState } from "react";
import {
  ladderToGoal,
  nodeKind,
  nodeStage,
  pathFromK12,
  search,
  unpackGraph,
  type IndexedGraph,
} from "@/lib/academy/certgraph/explorer/adapter";
import {
  bounds,
  forceStep,
  laneBundles,
  levelLayout,
  type Bundle,
  type Layout,
} from "@/lib/academy/certgraph/explorer/layout";
import { NODE_KINDS, STAGES, type NodeKind, type PackedGraph, type PackedMeta } from "@/lib/academy/certgraph/explorer/schema";
import type { Stage } from "@/lib/academy/certgraph/types";
import css from "./explorer.module.css";

const STAGE_COLOR: Record<Stage, string> = {
  k12: "#3f7cc4",
  vocational: "#d08a2e",
  undergrad: "#3a9a62",
  grad: "#8a5bb5",
  professional: "#c4553a",
  language: "#1f9e9a",
};

const NEUTRAL = "#9a917c";
const HIGHLIGHT = "#e0a526";

const STAGE_LABEL: Record<Stage, string> = {
  k12: "K-12",
  vocational: "Vocational",
  undergrad: "Undergrad",
  grad: "Graduate",
  professional: "Professional",
  language: "Language",
};

const KIND_LABEL: Record<NodeKind, string> = {
  level: "Levels",
  cert: "Certifications",
  job: "Jobs",
  field: "Fields",
  branch: "Decks and branches",
  atom: "Atoms",
  canon: "Canon",
  pack: "Polingual packs",
  outcome: "Outcomes",
  track: "Tracks",
  language: "Languages",
  root: "Root families",
};

const POLINGUAL_KINDS: NodeKind[] = ["pack", "language", "root", "track"];

function Credits({ polingual }: { polingual: boolean }) {
  return (
    <div className={css.credits}>
      Sources: <a href="https://www.onetcenter.org/database.html">O*NET</a> under{" "}
      <a href="https://creativecommons.org/licenses/by/4.0/">CC BY 4.0</a>,{" "}
      <a href="https://esco.ec.europa.eu/">ESCO</a>, <a href="https://nces.ed.gov/ipeds/cipcode/">CIP and IPEDS</a>,{" "}
      <a href="https://uis.unesco.org/en/topic/international-standard-classification-education-isced">ISCED</a>
      {polingual && (
        <>
          . Polingual data: <a href="https://www.wiktionary.org/">Wiktionary</a> via <a href="https://kaikki.org/">Kaikki</a>, under{" "}
          <a href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA</a>. Bucket derives word lists and links from these entries; the derived data is shared under the same CC BY-SA licence.
        </>
      )}
    </div>
  );
}

const DEFAULT_ON: NodeKind[] = ["level", "cert", "branch"];
const SHAPE: Record<NodeKind, "circle" | "square" | "diamond"> = {
  level: "circle",
  cert: "circle",
  job: "square",
  field: "square",
  branch: "diamond",
  atom: "diamond",
  canon: "circle",
  pack: "square",
  outcome: "circle",
  track: "square",
  language: "square",
  root: "diamond",
};

interface View {
  tx: number;
  ty: number;
  s: number;
}

interface Filters {
  stages: Set<number>;
  kinds: Set<number>;
  branches: Set<number>;
  language: number;
  sourcedOnly: boolean;
}

declare global {
  interface Window {
    __cgBench?: (frames: number) => Promise<{ fps: number; nodes: number; edges: number }>;
  }
}

function stageIndex(g: IndexedGraph, i: number): number {
  if (g.stage[i] >= 0) return g.stage[i];
  return g.level[i] >= 0 ? STAGES.indexOf(g.packed.levels[g.level[i]].stage) : -1;
}

export default function Explorer({ realUrl }: { realUrl: string }) {
  const canvasRef = useRef<HTMLCanvasElement>(null);
  const rootRef = useRef<HTMLDivElement>(null);
  const [g, setG] = useState<IndexedGraph | null>(null);
  const [error, setError] = useState<string | null>(null);
  const lay = useRef<Layout | null>(null);
  const vel = useRef<{ x: Float32Array; y: Float32Array } | null>(null);
  const bundles = useRef<Bundle[]>([]);
  const byDegree = useRef<Uint32Array>(new Uint32Array(0));
  const view = useRef<View>({ tx: 0, ty: 0, s: 1 });
  const visible = useRef<Uint8Array>(new Uint8Array(0));
  const hover = useRef(-1);
  const frame = useRef(0);
  const forceAlpha = useRef(0);
  const [layout, setLayout] = useState<"level" | "force">("level");
  const [filters, setFilters] = useState<Filters>({
    stages: new Set(),
    kinds: new Set(NODE_KINDS.map((_, k) => k).filter((k) => !DEFAULT_ON.includes(NODE_KINDS[k]))),
    branches: new Set(),
    language: -1,
    sourcedOnly: false,
  });
  const [showFilters, setShowFilters] = useState(false);
  const [showLegend, setShowLegend] = useState(true);
  const legendOpen = useRef(true);
  legendOpen.current = showLegend;
  const panelOpen = useRef(false);
  const [selected, setSelected] = useState(-1);
  const [goal, setGoal] = useState(-1);
  panelOpen.current = selected >= 0;
  const goalSet = useRef<Set<number> | null>(null);
  const pending = useRef<{ node?: number; set?: Set<number> } | null>(null);
  const pathSet = useRef<number[]>([]);
  const [goalMode, setGoalMode] = useState(false);
  const [query, setQuery] = useState("");
  const [active, setActive] = useState(0);
  const [tip, setTip] = useState<{ x: number; y: number; i: number } | null>(null);
  const [visibleCount, setVisibleCount] = useState(0);
  const [visVersion, setVisVersion] = useState(0);
  const revealed = useRef<Set<number> | null>(null);
  const [revealTick, setRevealTick] = useState(0);

  useEffect(() => {
        if (window.matchMedia("(max-width: 640px)").matches) setShowLegend(false);
  }, []);

  useEffect(() => {
    let dead = false;
    setG(null);
    fetch(realUrl)
      .then((r) => {
        if (!r.ok) throw new Error(`graph data ${r.status}`);
        return r.json() as Promise<PackedGraph>;
      })
      .then((packed) => {
        if (dead) return;
        const graph = unpackGraph(packed);
        visible.current = new Uint8Array(graph.n);
        const deg = new Uint32Array(graph.n);
        for (let i = 0; i < graph.n; i++) deg[i] = graph.adjStart[i + 1] - graph.adjStart[i];
        byDegree.current = Uint32Array.from(Array.from({ length: graph.n }, (_, i) => i).sort((a, b) => deg[b] - deg[a]));
        const wanted = new URLSearchParams(window.location.search).get("node");
        setSelected(wanted && graph.byId.has(wanted) ? graph.byId.get(wanted)! : -1);
        setGoal(-1);
        setG(graph);
      })
      .catch((e: Error) => !dead && setError(e.message));
    return () => {
      dead = true;
    };
  }, [realUrl]);

  const counts = useMemo(() => {
    const c = new Array(NODE_KINDS.length).fill(0);
    if (g) for (let i = 0; i < g.n; i++) c[g.kind[i]]++;
    return c as number[];
  }, [g]);

  const draw = useCallback(() => {
    frame.current = 0;
    const c = canvasRef.current;
    const graph = g;
    const L = lay.current;
    if (!c || !graph || !L) return;
    const ctx = c.getContext("2d");
    if (!ctx) return;
    const dpr = window.devicePixelRatio || 1;
    const w = c.clientWidth;
    const h = c.clientHeight;
    if (c.width !== Math.round(w * dpr) || c.height !== Math.round(h * dpr)) {
      c.width = Math.round(w * dpr);
      c.height = Math.round(h * dpr);
    }
    const style = getComputedStyle(rootRef.current ?? c);
    const bg = style.getPropertyValue("--cg-bg").trim() || "#f6f1e3";
    const ink = style.getPropertyValue("--cg-ink").trim() || "#1f1c16";
    const muted = style.getPropertyValue("--cg-muted").trim() || "#6f6a5e";
    const line = style.getPropertyValue("--cg-line").trim() || "#d3c9ab";
    const { tx, ty, s } = view.current;
    ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
    ctx.fillStyle = bg;
    ctx.fillRect(0, 0, w, h);
    const vis = visible.current;
    const hv = hover.current;
    const focus = hv >= 0 ? hv : selected;
    const goalNodes = goalSet.current;
    const path = selected >= 0 && !goalNodes ? pathSet.current.filter((i) => vis[i]) : [];
    let hi: Set<number> | null = goalNodes ? new Set(goalNodes) : null;
    if (focus >= 0) {
      hi = hi ?? new Set();
      hi.add(focus);
      for (let k = graph.adjStart[focus]; k < graph.adjStart[focus + 1]; k++) hi.add(graph.adjNode[k]);
    }
    path.forEach((i) => (hi = (hi ?? new Set()).add(i)));
    const X = (i: number) => L.x[i] * s + tx;
    const Y = (i: number) => L.y[i] * s + ty;
    const pad = 40;
    const off = (sx: number, sy: number) => sx < -pad || sy < -pad || sx > w + pad || sy > h + pad;

    if (layout === "level") {
      ctx.globalAlpha = 1;
      ctx.fillStyle = line;
      ctx.globalAlpha = 0.25;
      for (const lane of L.lanes) {
        const y0 = lane.y0 * s + ty;
        const y1 = lane.y1 * s + ty;
        if (y1 < 0 || y0 > h) continue;
        ctx.fillRect(0, y0, w, Math.max(1, y1 - y0));
      }
      ctx.globalAlpha = 1;
    }

    if (layout === "level" && !hi && s < 1.4) {
      ctx.strokeStyle = muted;
      for (const b of bundles.current) {
        const ax = b.ax * s + tx;
        const ay = b.ay * s + ty;
        const bx = b.bx * s + tx;
        const by = b.by * s + ty;
        if ((ax < 0 && bx < 0) || (ax > w && bx > w)) continue;
        ctx.globalAlpha = Math.min(0.35, 0.06 + Math.log10(b.count) * 0.08) * Math.min(1, (1.4 - s) * 2);
        ctx.lineWidth = Math.min(14, 0.6 + Math.log2(b.count) * 1.1);
        ctx.beginPath();
        ctx.moveTo(ax, ay);
        const mx = (ax + bx) / 2;
        const lift = Math.min(60, Math.abs(bx - ax) * 0.12 + 10);
        ctx.quadraticCurveTo(mx, (ay + by) / 2 - lift, bx, by);
        ctx.stroke();
      }
      ctx.globalAlpha = 1;
    }

    if (hi) {
      ctx.lineWidth = goalNodes ? 1.8 : 1.2;
      ctx.strokeStyle = goalNodes ? HIGHLIGHT : ink;
      ctx.globalAlpha = goalNodes ? 0.8 : 0.35;
      ctx.beginPath();
      const ladder = goalNodes;
      for (let e = 0; e < graph.m; e++) {
        const a = graph.esrc[e];
        const b = graph.edst[e];
        if (!vis[a] || !vis[b]) continue;
        if (filters.sourcedOnly && !graph.eprov[e]) continue;
        const touches = focus >= 0 && (a === focus || b === focus);
        const inLadder = ladder && ladder.has(a) && ladder.has(b);
        if (!touches && !inLadder) continue;
        ctx.moveTo(X(a), Y(a));
        ctx.lineTo(X(b), Y(b));
      }
      ctx.stroke();
      if (path.length > 1) {
        ctx.globalAlpha = 1;
        ctx.lineWidth = 3;
        ctx.strokeStyle = HIGHLIGHT;
        ctx.beginPath();
        ctx.moveTo(X(path[0]), Y(path[0]));
        for (const i of path.slice(1)) ctx.lineTo(X(i), Y(i));
        ctx.stroke();
      }
      ctx.globalAlpha = 1;
    }

    const zoomR = Math.min(2.2, Math.max(0.35, Math.sqrt(s)));
    const drawNode = (i: number, alpha: number) => {
      const sx = X(i);
      const sy = Y(i);
      if (off(sx, sy)) return;
      const kind = NODE_KINDS[graph.kind[i]];
      const st = stageIndex(graph, i);
      const r = Math.max(1.4, L.size[i] * s * (kind === "level" ? 1 : 1) * (s < 1 ? 1 : zoomR / Math.sqrt(s)));
      ctx.globalAlpha = alpha;
      ctx.fillStyle = st >= 0 ? STAGE_COLOR[STAGES[st]] : NEUTRAL;
      ctx.beginPath();
      if (SHAPE[kind] === "circle" || r < 2) ctx.arc(sx, sy, r, 0, Math.PI * 2);
      else if (SHAPE[kind] === "square") ctx.rect(sx - r * 0.88, sy - r * 0.88, r * 1.76, r * 1.76);
      else {
        ctx.moveTo(sx, sy - r * 1.15);
        ctx.lineTo(sx + r * 1.15, sy);
        ctx.lineTo(sx, sy + r * 1.15);
        ctx.lineTo(sx - r * 1.15, sy);
        ctx.closePath();
      }
      ctx.fill();
      if (hi?.has(i) && (i === focus || path.includes(i) || i === goal)) {
        ctx.globalAlpha = 1;
        ctx.lineWidth = 2;
        ctx.strokeStyle = HIGHLIGHT;
        ctx.stroke();
      }
    };
    for (let i = 0; i < graph.n; i++) if (vis[i] && graph.kind[i] !== 0 && !hi?.has(i)) drawNode(i, hi ? 0.14 : 0.92);
    if (hi) hi.forEach((i) => vis[i] && graph.kind[i] !== 0 && drawNode(i, 1));
    ctx.globalAlpha = 1;

    ctx.textBaseline = "middle";
    if (layout === "level") {
      L.columns.forEach((col, k) => {
        const sx = col.x * s + tx;
        if (sx < -200 || sx > w + 200) return;
        const sy = Math.max(14, 30 * s + ty - 26);
        const colPx = L.colW * s;
        ctx.textAlign = "center";
        ctx.fillStyle = ink;
        ctx.font = "600 13px system-ui, sans-serif";
        const label = colPx < 60 ? (col.level >= 0 ? col.label.split(" ")[1] : "") : col.label;
        if (colPx < 28 && k % 2 === 1) return;
        ctx.fillText(label, sx, sy);
        if (col.sub && colPx > 170) {
          ctx.font = "11px system-ui, sans-serif";
          ctx.fillStyle = muted;
          ctx.fillText(col.sub.length > 34 ? `${col.sub.slice(0, 33)}…` : col.sub, sx, sy + 15);
        }
      });
      for (let i = 0; i < graph.n; i++) {
        if (graph.kind[i] !== 0 || !vis[i]) continue;
        drawNode(i, hi && !hi.has(i) ? 0.3 : 1);
      }
      ctx.globalAlpha = 1;
      ctx.textAlign = "left";
      ctx.font = "600 11px system-ui, sans-serif";
      for (const lane of L.lanes) {
        const sy = lane.y0 * s + ty + 12;
        if (sy < 40 || sy > h) continue;
        const t = lane.label.toUpperCase();
        const tw = ctx.measureText(t).width;
        ctx.fillStyle = bg;
        ctx.globalAlpha = 0.85;
        const underLegend = legendOpen.current && w > 900 && sy > h - 400;
        const lx = Math.max(underLegend ? 248 : 12, Math.min(L.columns[0].x * s + tx - tw - 30, w - tw - 20));
        ctx.fillRect(lx - 6, sy - 9, tw + 12, 18);
        ctx.globalAlpha = 1;
        ctx.fillStyle = muted;
        ctx.fillText(t, lx, sy);
      }
    }

    ctx.textAlign = "left";
    ctx.font = "11px system-ui, sans-serif";
    const labelled: number[] = [];
    const seen = new Set<number>();
    const push = (i: number) => {
      if (!seen.has(i) && vis[i] && graph.kind[i] !== 0) {
        seen.add(i);
        labelled.push(i);
      }
    };
    if (focus >= 0) push(focus);
    if (goal >= 0) push(goal);
    path.forEach(push);
    if (hi && hi.size < 40) hi.forEach(push);
    const order = byDegree.current;
    for (let k = 0; k < order.length && labelled.length < 260; k++) {
      const i = order[k];
      if (!vis[i] || graph.kind[i] === 0 || (hi && !hi.has(i))) continue;
      const deg = L.degree[i];
      const px = L.size[i] * 2 * s * (1 + Math.log2(1 + deg) / 4);
      if (px < 14) continue;
      const sx = X(i);
      const sy = Y(i);
      if (sx < 0 || sy < 0 || sx > w || sy > h) continue;
      push(i);
    }
    const boxes: [number, number, number, number][] = [];
    for (const i of labelled) {
      const label = graph.packed.labels[i];
      const t = label.length > 36 ? `${label.slice(0, 35)}…` : label;
      const sx = X(i) + Math.max(5, L.size[i] * s) + 3;
      const sy = Y(i);
      const tw = ctx.measureText(t).width;
      const box: [number, number, number, number] = [sx - 2, sy - 7, sx + tw + 2, sy + 7];
      const important = i === focus || i === goal || path.includes(i);
      if (!important && boxes.some((b) => box[0] < b[2] && box[2] > b[0] && box[1] < b[3] && box[3] > b[1])) continue;
      boxes.push(box);
      ctx.fillStyle = bg;
      ctx.globalAlpha = 0.85;
      ctx.fillRect(box[0], box[1], tw + 4, 14);
      ctx.globalAlpha = 1;
      ctx.fillStyle = ink;
      ctx.font = important ? "600 12px system-ui, sans-serif" : "11px system-ui, sans-serif";
      ctx.fillText(t, sx, sy);
      ctx.font = "11px system-ui, sans-serif";
    }

    if (forceAlpha.current > 0.01 && vel.current) {
      forceStep(graph, L, vel.current, vis, forceAlpha.current);
      forceAlpha.current *= 0.985;
      frame.current = requestAnimationFrame(draw);
    }
  }, [g, layout, selected, goal, filters.sourcedOnly]);

  const request = useCallback(() => {
    if (frame.current) return;
    const id = requestAnimationFrame(draw);
    frame.current = id;
    setTimeout(() => {
      if (frame.current === id) {
        cancelAnimationFrame(id);
        draw();
      }
    }, 80);
  }, [draw]);

  const fit = useCallback(
    (only?: Set<number>) => {
      const c = canvasRef.current;
      const L = lay.current;
      if (!c || !L || !g) return;
      let mask = visible.current;
      if (only && only.size) {
        mask = new Uint8Array(g.n);
        only.forEach((i) => (mask[i] = 1));
      }
      const [bx0, y0, bx1, y1] = bounds(L, mask);
      const x0 = bx0 - 40;
      const x1 = bx1 + 150;
      const inset = legendOpen.current && c.clientWidth > 900 ? 236 : 0;
      const right = panelOpen.current && c.clientWidth > 900 ? 370 : 0;
      const w = c.clientWidth - inset - right;
      const h = c.clientHeight;
      const top = c.clientWidth < 640 ? 190 : 110;
      const s = Math.min(3, (w - 24) / (x1 - x0), (h - top - 30) / (y1 - y0 + 60));
      view.current = { s, tx: inset + w / 2 - ((x0 + x1) / 2) * s, ty: top + 10 - (y0 - 40) * s };
      request();
    },
    [g, request],
  );

  useEffect(() => {
    if (!g) return;
    const vis = visible.current;
    for (let i = 0; i < g.n; i++) {
      const st = stageIndex(g, i);
      vis[i] =
        !filters.kinds.has(g.kind[i]) &&
        !(st >= 0 && filters.stages.has(st)) &&
        !(g.branch[i] >= 0 && filters.branches.has(g.branch[i])) &&
        (filters.language < 0 || g.language[i] === filters.language || g.kind[i] === 0) &&
        (!filters.sourcedOnly || g.sourced[i] === 1)
          ? 1
          : 0;
    }
    goalSet.current = goal >= 0 ? ladderToGoal(g, goal) : null;
    goalSet.current?.forEach((i) => (vis[i] = 1));
    revealed.current?.forEach((i) => (vis[i] = 1));
    setVisibleCount(vis.reduce((a, b) => a + b, 0));
    setVisVersion((v) => v + 1);
    const cv = canvasRef.current;
    const L = levelLayout(g, vis, cv && cv.clientWidth ? Math.max(0.25, Math.min(2, (cv.clientHeight - 150) / (cv.clientWidth - (legendOpen.current && cv.clientWidth > 900 ? 236 : 0)))) : 0.5);
    if (layout === "force" && lay.current) {
      L.x.set(lay.current.x);
      L.y.set(lay.current.y);
    }
    lay.current = L;
    bundles.current = laneBundles(g, L, vis, filters.sourcedOnly);
    const want = pending.current;
    pending.current = null;
    if (want?.node !== undefined) {
      const c = canvasRef.current;
      const sc = Math.max(view.current.s, 1.6);
      if (c) view.current = { s: sc, tx: c.clientWidth / 2 - L.x[want.node] * sc, ty: c.clientHeight / 2 - L.y[want.node] * sc };
      request();
    } else if (want?.set) fit(want.set);
    else if (goalSet.current) fit(goalSet.current);
    else if (layout === "level") fit();
    else request();
  }, [g, filters, layout, goal, revealTick, fit, request]);

  useEffect(() => {
    if (!g || !lay.current) return;
    if (layout === "force") {
      vel.current = { x: new Float32Array(g.n), y: new Float32Array(g.n) };
      forceAlpha.current = 1;
      request();
      const t = setTimeout(() => fit(), 2500);
      return () => clearTimeout(t);
    }
    forceAlpha.current = 0;
  }, [layout, g, fit, request]);


  useEffect(() => {
    pathSet.current = g && selected >= 0 && g.kind[selected] !== 0 ? (pathFromK12(g, selected) ?? []) : [];
    request();
  }, [selected, g, request]);

  useEffect(() => {
    request();
    const c = canvasRef.current;
    const ro = c ? new ResizeObserver(() => request()) : null;
    if (c && ro) ro.observe(c);
    return () => ro?.disconnect();
  }, [request]);

  useEffect(() => {
    const onResize = () => request();
    window.addEventListener("resize", onResize);
    const mq = window.matchMedia("(prefers-color-scheme: dark)");
    mq.addEventListener("change", onResize);
    const mo = new MutationObserver(onResize);
    mo.observe(document.documentElement, { attributes: true, attributeFilter: ["data-theme", "class"] });
    return () => {
      window.removeEventListener("resize", onResize);
      mq.removeEventListener("change", onResize);
      mo.disconnect();
    };
  }, [request]);

  useEffect(() => {
    window.__cgBench = (frames: number) =>
      new Promise((resolve) => {
        let n = 0;
        const start = performance.now();
        const step = () => {
          view.current.tx += 3;
          view.current.s *= n % 2 ? 1.01 : 0.99;
          draw();
          if (++n < frames) requestAnimationFrame(step);
          else resolve({ fps: (frames * 1000) / (performance.now() - start), nodes: g?.n ?? 0, edges: g?.m ?? 0 });
        };
        requestAnimationFrame(step);
      });
    return () => {
      delete window.__cgBench;
    };
  }, [draw, g]);

  const pick = useCallback(
    (cx: number, cy: number) => {
      const L = lay.current;
      if (!g || !L) return -1;
      const { tx, ty, s } = view.current;
      let best = -1;
      let bd = Infinity;
      const vis = visible.current;
      for (let i = 0; i < g.n; i++) {
        if (!vis[i]) continue;
        const dx = L.x[i] * s + tx - cx;
        const dy = L.y[i] * s + ty - cy;
        const d = dx * dx + dy * dy;
        const r = Math.max(7, L.size[i] * s + 3);
        if (d < r * r && d < bd) {
          bd = d;
          best = i;
        }
      }
      return best;
    },
    [g],
  );

  const pointers = useRef(new Map<number, { x: number; y: number }>());
  const drag = useRef<{ moved: boolean } | null>(null);

  const zoomAt = (cx: number, cy: number, factor: number) => {
    const v = view.current;
    const s = Math.max(0.02, Math.min(12, v.s * factor));
    const f = s / v.s;
    view.current = { s, tx: cx - (cx - v.tx) * f, ty: cy - (cy - v.ty) * f };
    request();
  };

  const onPointerDown = (e: React.PointerEvent<HTMLCanvasElement>) => {
    e.currentTarget.setPointerCapture(e.pointerId);
    pointers.current.set(e.pointerId, { x: e.clientX, y: e.clientY });
    drag.current = { moved: false };
  };

  const onPointerMove = (e: React.PointerEvent<HTMLCanvasElement>) => {
    const rect = e.currentTarget.getBoundingClientRect();
    const prev = pointers.current.get(e.pointerId);
    if (prev && drag.current) {
      const pts = Array.from(pointers.current.values());
      if (pts.length === 2) {
        const other = pts.find((q) => q !== prev)!;
        const before = Math.hypot(prev.x - other.x, prev.y - other.y);
        const after = Math.hypot(e.clientX - other.x, e.clientY - other.y);
        drag.current.moved = true;
        if (before > 0) zoomAt((e.clientX + other.x) / 2 - rect.left, (e.clientY + other.y) / 2 - rect.top, after / before);
      } else {
        const dx = e.clientX - prev.x;
        const dy = e.clientY - prev.y;
        if (Math.abs(dx) + Math.abs(dy) > 2) drag.current.moved = true;
        view.current.tx += dx;
        view.current.ty += dy;
        request();
      }
      pointers.current.set(e.pointerId, { x: e.clientX, y: e.clientY });
      return;
    }
    if (e.pointerType !== "mouse") return;
    const i = pick(e.clientX - rect.left, e.clientY - rect.top);
    if (i !== hover.current) {
      hover.current = i;
      setTip(i >= 0 ? { x: e.clientX - rect.left, y: e.clientY - rect.top, i } : null);
      request();
    }
  };

  const onPointerUp = (e: React.PointerEvent<HTMLCanvasElement>) => {
    pointers.current.delete(e.pointerId);
    if (drag.current && !drag.current.moved && pointers.current.size === 0) {
      const rect = e.currentTarget.getBoundingClientRect();
      const i = pick(e.clientX - rect.left, e.clientY - rect.top);
      setSelected(i);
      if (i < 0) setGoal(-1);
    }
    if (pointers.current.size === 0) drag.current = null;
  };

  useEffect(() => {
    const c = canvasRef.current;
    if (!c) return;
    const onWheel = (e: WheelEvent) => {
      e.preventDefault();
      const rect = c.getBoundingClientRect();
      zoomAt(e.clientX - rect.left, e.clientY - rect.top, Math.exp(-e.deltaY * 0.0015));
    };
    c.addEventListener("wheel", onWheel, { passive: false });
    return () => c.removeEventListener("wheel", onWheel);
  });

  const suggestions = useMemo(() => (g ? search(g, query, 8, goalMode ? "job" : undefined) : []), [g, query, goalMode]);

  const focusOn = (i: number) => {
    const L = lay.current;
    const c = canvasRef.current;
    if (!L || !c) return;
    const s = Math.max(view.current.s, 1.6);
    view.current = { s, tx: c.clientWidth / 2 - L.x[i] * s, ty: c.clientHeight / 2 - L.y[i] * s };
    request();
  };

  const choose = (i: number) => {
    hover.current = -1;
    setTip(null);
    setQuery("");
    setActive(0);
    const hidden = g && !visible.current[i];
    if (hidden && !goalMode) {
      const show = new Set<number>([i]);
      for (let k = g!.adjStart[i]; k < g!.adjStart[i + 1]; k++) show.add(g!.adjNode[k]);
      revealed.current = show;
      pending.current = { set: show };
      setRevealTick((t) => t + 1);
    }
    if (goalMode) {
      setGoal(i);
      setSelected(i);
      return;
    }
    setGoal(-1);
    setSelected(i);
    if (!hidden) focusOn(i);
  };

  const closePanel = () => {
    setSelected(-1);
    setGoal(-1);
    if (revealed.current) {
      revealed.current = null;
      setRevealTick((t) => t + 1);
    }
  };

  const onKey = (e: React.KeyboardEvent<HTMLCanvasElement>) => {
    const L = lay.current;
    if (!g || !L) return;
    const vis = visible.current;
    if (e.key === "Escape") {
      hover.current = -1;
      setTip(null);
      closePanel();
      return;
    }
    let cur = hover.current >= 0 ? hover.current : selected;
    if (cur < 0 || !vis[cur]) cur = Array.from(byDegree.current).find((i) => vis[i] && g.kind[i] !== 0) ?? -1;
    if (cur < 0) return;
    if (e.key === "Enter" || e.key === " ") {
      e.preventDefault();
      setSelected(cur);
      return;
    }
    const dir = { ArrowRight: [1, 0], ArrowLeft: [-1, 0], ArrowDown: [0, 1], ArrowUp: [0, -1] }[e.key];
    if (!dir) return;
    e.preventDefault();
    let best = -1;
    let bd = Infinity;
    for (let i = 0; i < g.n; i++) {
      if (!vis[i] || i === cur) continue;
      const dx = L.x[i] - L.x[cur];
      const dy = L.y[i] - L.y[cur];
      const along = dx * dir[0] + dy * dir[1];
      if (along <= 0) continue;
      const across = Math.abs(dx * dir[1] - dy * dir[0]);
      const d = along + across * 3;
      if (d < bd) {
        bd = d;
        best = i;
      }
    }
    if (best < 0) return;
    hover.current = best;
    const c = canvasRef.current;
    const { tx, ty, s } = view.current;
    const sx = L.x[best] * s + tx;
    const sy = L.y[best] * s + ty;
    if (c) setTip({ x: Math.min(sx, c.clientWidth - 280), y: sy, i: best });
    if (c && (sx < 40 || sy < 140 || sx > c.clientWidth - 40 || sy > c.clientHeight - 40)) focusOn(best);
    else request();
  };

  const textList = useMemo(() => {
    if (!g || !visVersion) return [];
    const vis = visible.current;
    return Array.from(byDegree.current).filter((i) => vis[i]).slice(0, 400);
  }, [g, visVersion]);

  const polingualOn = !!g && POLINGUAL_KINDS.some((k) => !filters.kinds.has(NODE_KINDS.indexOf(k)));

  const toggle = (key: "stages" | "kinds" | "branches", v: number) =>
    setFilters((f) => {
      const next = new Set(f[key]);
      if (next.has(v)) next.delete(v);
      else next.add(v);
      return { ...f, [key]: next };
    });

  return (
    <div className={css.root} ref={rootRef}>
      <canvas
        ref={canvasRef}
        className={css.canvas}
        aria-label="Certification graph. Arrow keys move between nodes, Enter opens details, Escape closes them."
        role="application"
        tabIndex={0}
        onKeyDown={onKey}
        onPointerDown={onPointerDown}
        onPointerMove={onPointerMove}
        onPointerUp={onPointerUp}
        onPointerCancel={onPointerUp}
        onPointerLeave={() => {
          hover.current = -1;
          setTip(null);
          request();
        }}
      />
      <div className={css.bar}>
        <div className={css.searchWrap}>
          <input
            className={css.input}
            placeholder={goalMode ? "Pick a job as your goal" : "Search certs, jobs, atoms, levels"}
            value={query}
            aria-label="Search the graph"
            onChange={(e) => {
              setQuery(e.target.value);
              setActive(0);
            }}
            onKeyDown={(e) => {
              if (e.key === "ArrowDown") setActive((a) => Math.min(a + 1, suggestions.length - 1));
              if (e.key === "ArrowUp") setActive((a) => Math.max(a - 1, 0));
              if (e.key === "Enter" && suggestions[active] !== undefined) choose(suggestions[active]);
              if (e.key === "Escape") setQuery("");
            }}
          />
          {g && suggestions.length > 0 && (
            <ul className={css.suggest} role="listbox">
              {suggestions.map((i, k) => (
                <li
                  key={i}
                  role="option"
                  aria-selected={k === active}
                  className={k === active ? css.suggestActive : undefined}
                  onMouseDown={(e) => {
                    e.preventDefault();
                    choose(i);
                  }}
                >
                  <span>{g.packed.labels[i]}</span>
                  <span className={css.kindTag}>{nodeKind(g, i)}</span>
                </li>
              ))}
            </ul>
          )}
        </div>
        <button
          className={`${css.btn} ${goalMode ? css.btnOn : ""}`}
          onClick={() => {
            setGoalMode((m) => !m);
            if (goalMode) setGoal(-1);
          }}
        >
          Path to a goal
        </button>
        <button className={`${css.btn} ${showFilters ? css.btnOn : ""}`} onClick={() => setShowFilters((v) => !v)}>
          Filters
        </button>
        <button className={`${css.btn} ${showLegend ? css.btnOn : ""}`} onClick={() => setShowLegend((v) => !v)}>
          Legend
        </button>
        <button className={css.btn} onClick={() => setLayout((l) => (l === "level" ? "force" : "level"))}>
          {layout === "level" ? "Force layout" : "Level layout"}
        </button>
        <button className={css.btn} onClick={() => fit()}>
          Fit
        </button>
      </div>

      {showFilters && g && (
        <div className={css.filters}>
          <h3>Stage</h3>
          <div className={css.chips}>
            {STAGES.map((st, k) => (
              <button key={st} className={`${css.chip} ${filters.stages.has(k) ? css.chipOff : ""}`} onClick={() => toggle("stages", k)}>
                <span className={css.dot} style={{ background: STAGE_COLOR[st] }} />
                {STAGE_LABEL[st]}
              </button>
            ))}
          </div>
          <h3>Branch</h3>
          <div className={css.chips}>
            {g.packed.branches.map((b, k) => (
              <button key={b} className={`${css.chip} ${filters.branches.has(k) ? css.chipOff : ""}`} onClick={() => toggle("branches", k)}>
                {b}
              </button>
            ))}
          </div>
          <h3>Language</h3>
          <select
            className={css.select}
            value={filters.language}
            aria-label="Language"
            onChange={(e) => setFilters((f) => ({ ...f, language: Number(e.target.value) }))}
          >
            <option value={-1}>All</option>
            {g.packed.languages.map((l, k) => (
              <option key={l} value={k}>
                {l}
              </option>
            ))}
          </select>
          <h3>Provenance</h3>
          <label>
            <input
              type="checkbox"
              checked={filters.sourcedOnly}
              onChange={(e) => setFilters((f) => ({ ...f, sourcedOnly: e.target.checked }))}
            />{" "}
            Sourced only
          </label>
        </div>
      )}

      {showLegend && g && (
        <div className={css.legend} aria-label="Legend">
          <h3>Stage</h3>
          <div className={css.legendGrid}>
            {STAGES.map((st) => (
              <span key={st} className={css.legendItem}>
                <span className={css.dot} style={{ background: STAGE_COLOR[st] }} />
                {STAGE_LABEL[st]}
              </span>
            ))}
          </div>
          <h3>Show</h3>
          <div className={css.kindList}>
            {NODE_KINDS.map((kind, k) =>
              counts[k] ? (
                <label key={kind} className={css.kindRow}>
                  <input type="checkbox" checked={!filters.kinds.has(k)} onChange={() => toggle("kinds", k)} />
                  <span className={`${css.shape} ${css[SHAPE[kind]] ?? ""}`} />
                  <span>{KIND_LABEL[kind]}</span>
                  <span className={css.kindTag}>{counts[k].toLocaleString()}</span>
                </label>
              ) : null,
            )}
          </div>
        </div>
      )}

      {g && selected >= 0 && (
        <Panel
          g={g}
          i={selected}
          onPick={choose}
          onGoal={(i) => {
            setGoalMode(true);
            setGoal(i);
          }}
          onClose={closePanel}
        />
      )}

      {tip && g && (
        <div className={css.tooltip} style={{ left: tip.x + 12, top: tip.y + 12 }}>
          <strong>{g.packed.labels[tip.i]}</strong>
          <div className={css.kindTag}>
            {nodeKind(g, tip.i)}
            {g.level[tip.i] >= 0 ? ` · ${g.packed.levels[g.level[tip.i]].name}` : ""}
          </div>
        </div>
      )}

      <div className="sr-only" aria-live="polite">
        {g && selected >= 0 ? `Selected ${g.packed.labels[selected]}, ${KIND_LABEL[nodeKind(g, selected)]}` : ""}
      </div>

      {g && (
        <nav className="sr-only focus-within:not-sr-only" aria-label="Visible nodes as text">
          <h2>Visible nodes</h2>
          <p>{visibleCount.toLocaleString()} shown on the graph. The 400 with the most links are listed.</p>
          <ul>
            {textList.map((i) => (
              <li key={i}>
                <button onClick={() => choose(i)}>
                  {g.packed.labels[i]}, {KIND_LABEL[nodeKind(g, i)]}
                  {g.level[i] >= 0 ? `, ${g.packed.levels[g.level[i]].name}` : ""}
                </button>
              </li>
            ))}
          </ul>
        </nav>
      )}

      <Credits polingual={polingualOn} />

      <div className={css.status}>
        {error
          ? `Could not load graph: ${error}`
          : g
            ? `${visibleCount.toLocaleString()} of ${g.n.toLocaleString()} nodes · ${g.m.toLocaleString()} links${goal >= 0 ? ` · goal: ${g.packed.labels[goal]}` : ""}`
            : "Loading graph"}
      </div>
    </div>
  );
}

function fieldPageHref(cip: string): string | null {
  if (/^\d{2}\.\d{2}$/.test(cip)) return `/academy/fields/${cip}`;
  if (/^\d{2}\.\d{4}$/.test(cip)) return `/academy/fields/${cip.slice(0, 5)}#cip-${cip}`;
  return null;
}

function Panel({
  g,
  i,
  onPick,
  onGoal,
  onClose,
}: {
  g: IndexedGraph;
  i: number;
  onPick: (i: number) => void;
  onGoal: (i: number) => void;
  onClose: () => void;
}) {
  const meta = (g.packed.meta[i] || {}) as PackedMeta;
  const kind = nodeKind(g, i);
  const stage = nodeStage(g, i);
  const level = g.level[i] >= 0 ? g.packed.levels[g.level[i]] : null;
  const groups = new Map<NodeKind, number[]>();
  for (let k = g.adjStart[i]; k < g.adjStart[i + 1]; k++) {
    const v = g.adjNode[k];
    const kv = nodeKind(g, v);
    const list = groups.get(kv) ?? [];
    if (!list.includes(v)) list.push(v);
    groups.set(kv, list);
  }
  const path = kind === "level" ? [] : pathFromK12(g, i);
  const polingual = POLINGUAL_KINDS.includes(kind);
  const order: [NodeKind, string][] = [
    ["atom", "Linked atoms"],
    ["job", "Jobs"],
    ["canon", "Canon"],
    ["cert", "Certifications"],
    ["field", "Fields"],
    ["pack", "Polingual packs"],
    ["outcome", "Outcomes"],
    ["track", "Tracks"],
    ["language", "Languages"],
    ["root", "Root families"],
    ["branch", "Decks and branches"],
    ["level", "Levels"],
  ];
  return (
    <aside className={css.panel} aria-label="Node details">
      <button className={`${css.btn} ${css.close}`} onClick={onClose} aria-label="Close">
        ×
      </button>
      <span className={css.kindTag}>
        <span className={css.dot} style={{ background: stage ? STAGE_COLOR[stage] : NEUTRAL }} /> {kind}
        {stage ? ` · ${STAGE_LABEL[stage]}` : ""}
      </span>
      <h2>{g.packed.labels[i]}</h2>
      {meta.b && <div>{meta.b}</div>}
      {level && (
        <div className={css.kindTag}>
          {level.framework} {level.code}: {level.name}
        </div>
      )}
      {kind === "job" && (
        <p>
          <button className={css.btn} onClick={() => onGoal(i)}>
            Show the ladder to this job
          </button>
        </p>
      )}
      {kind === "cert" && (
        <p>
          <a href={`/academy/certifications/${g.packed.ids[i].slice(5)}`}>Exam outline, jobs and study path</a>
        </p>
      )}
      {kind === "job" && (
        <p>
          <a href={`/academy/jobs/${g.packed.ids[i].slice(4)}`}>Certifications, fields and pay</a>
        </p>
      )}
      {kind === "field" && fieldPageHref(g.packed.ids[i].slice(6)) && (
        <p>
          <a href={fieldPageHref(g.packed.ids[i].slice(6))!}>Programs, jobs and certifications</a>
        </p>
      )}
      {meta.u && (
        <p>
          <a href={meta.u}>Open the Academy lesson</a>
        </p>
      )}
      {path === null && (
        <>
          <h4>Path from K-12</h4>
          <p className={css.kindTag}>No path from K-12 in the mapped data yet.</p>
        </>
      )}
      {path && path.length > 1 && (
        <>
          <h4>Path from K-12</h4>
          <div className={css.path}>
            {path.map((n, k) => (
              <span key={n}>
                {k > 0 && "→ "}
                <button className={css.linkBtn} onClick={() => onPick(n)}>
                  {g.packed.labels[n]}
                </button>
              </span>
            ))}
          </div>
        </>
      )}
      {polingual && (
        <p className={css.kindTag}>
          Data from <a href="https://www.wiktionary.org/">Wiktionary</a> via <a href="https://kaikki.org/">Kaikki</a>, under{" "}
          <a href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA</a>. Bucket derives word lists and links from these entries; the derived data is shared under the same CC BY-SA licence.
        </p>
      )}
      {meta.s && meta.s.length > 0 && (
        <>
          <h4>Sources</h4>
          <ul>
            {meta.s.map((s) => (
              <li key={s}>
                <a href={s} target="_blank" rel="noreferrer">
                  {s.replace(/^https?:\/\//, "").slice(0, 60)}
                </a>
              </li>
            ))}
          </ul>
        </>
      )}
      {order.map(([k, title]) => {
        const list = groups.get(k);
        if (!list?.length) return null;
        return (
          <div key={k}>
            <h4>
              {title} · {list.length}
            </h4>
            <ul>
              {list.slice(0, 40).map((n) => {
                const m = (g.packed.meta[n] || {}) as PackedMeta;
                return (
                  <li key={n}>
                    <button className={css.linkBtn} onClick={() => onPick(n)}>
                      {g.packed.labels[n]}
                    </button>
                    {k === "atom" && m.u && (
                      <>
                        {" "}
                        <a href={m.u}>lesson</a>
                      </>
                    )}
                  </li>
                );
              })}
              {list.length > 40 && <li className={css.kindTag}>and {list.length - 40} more</li>}
            </ul>
          </div>
        );
      })}
    </aside>
  );
}
