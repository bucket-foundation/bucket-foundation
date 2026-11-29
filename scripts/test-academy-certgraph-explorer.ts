import { createHash } from "node:crypto";
import { existsSync, readFileSync } from "node:fs";
import { join } from "node:path";
import { CERT_GRAPH } from "../src/lib/academy/certgraph";
import {
  EDGE_STRIDE,
  NODE_STRIDE,
  fromCertGraph,
  fromUnified,
  ladderToGoal,
  neighbors,
  packGraph,
  pathFromK12,
  search,
  unpackGraph,
} from "../src/lib/academy/certgraph/explorer/adapter";
import { levelLayout } from "../src/lib/academy/certgraph/explorer/layout";
import { syntheticGraph } from "../src/lib/academy/certgraph/explorer/synthetic";
import manifest from "../src/lib/academy/certgraph/explorer/manifest.json";

let failures = 0;
function check(cond: boolean, msg: string) {
  if (!cond) {
    failures++;
    console.error("FAIL", msg);
  }
}

const data = fromCertGraph(CERT_GRAPH);
const ids = new Set(data.nodes.map((n) => n.id));
check(ids.size === data.nodes.length, "node ids unique");
check(data.edges.every((e) => ids.has(e.source) && ids.has(e.target)), "every edge endpoint exists");
check(data.nodes.filter((n) => n.kind === "level").length === CERT_GRAPH.levels.length, "one level node per level");
check(data.nodes.filter((n) => n.kind === "cert").length === CERT_GRAPH.certs.length, "one cert node per cert");
check(data.nodes.filter((n) => n.kind === "atom").every((n) => n.url?.startsWith("/research-os/learn/")), "atoms link to lessons");

const withTyped = fromCertGraph({
  ...CERT_GRAPH,
  nodes: [{ id: "canon:noether", kind: "canon", label: "Noether theorem", level: "isced-7", sources: ["https://example.org/n"] }],
  edges: [
    { source: "canon:noether", target: "level:isced-7", kind: "at-level", provenance: "sourced" },
    { source: "canon:noether", target: "missing:x", kind: "bad", provenance: "editorial" },
  ],
} as never);
check(withTyped.nodes.some((n) => n.id === "canon:noether"), "typed nodes pass through");
check(!withTyped.edges.some((e) => e.target === "missing:x"), "dangling typed edges dropped");

const packed = packGraph(data);
check(packed.cols.length === packed.ids.length * NODE_STRIDE, "node columns stride");
check(packed.edges.length === data.edges.length * EDGE_STRIDE, "edge columns stride");
const round = JSON.parse(JSON.stringify(packed));
const g = unpackGraph(round);
check(g.n === data.nodes.length && g.m === data.edges.length, "unpack keeps counts");
const ged = g.byId.get("cert:ged")!;
check(ged !== undefined, "ged present");
check(neighbors(g, ged).includes(g.byId.get("level:isced-3")!), "ged links to isced-3");
check(search(g, "ged")[0] === ged, "search finds ged first");
check(search(g, "chief", 5, "job").every((i) => g.packed.kinds[g.kind[i]] === "job"), "search kind filter");
const path = pathFromK12(g, ged);
check(!!path && path[path.length - 1] === ged && g.packed.ids[path[0]].startsWith("level:isced-"), "path from K-12 ends at target");
const island = unpackGraph(packGraph({ levels: data.levels, nodes: [{ id: "cert:alone", kind: "cert", label: "Alone" }], edges: [] }));
check(pathFromK12(island, 0) === null, "no path returns null");
let degreeSum = 0;
for (let i = 0; i < g.n; i++) degreeSum += g.adjStart[i + 1] - g.adjStart[i];
check(degreeSum === 2 * g.m, "CSR adjacency covers both directions");
const unlevelled = Array.from(g.level).filter((l) => l < 0).length;
check(unlevelled < g.n * 0.5, `level inference leaves ${unlevelled} of ${g.n} unplaced`);

const jobs = Array.from({ length: g.n }, (_, i) => i).filter((i) => g.packed.kinds[g.kind[i]] === "job" && g.level[i] >= 0 && g.adjStart[i + 1] - g.adjStart[i] > 2);
check(jobs.length > 0, "a levelled job exists for the ladder test");
for (const job of jobs.slice(0, 50)) {
  const ladder = ladderToGoal(g, job);
  check(ladder.has(job) && ladder.size > 1, "ladder to goal includes job and predecessors");
  ladder.forEach((v) => check(g.level[v] <= g.level[job], `ladder node ${g.packed.ids[v]} at level ${g.level[v]} sits above goal ${g.packed.ids[job]} at ${g.level[job]}`));
}

const syn = unpackGraph(packGraph(syntheticGraph(data.levels)));
check(syn.n === 10000 && syn.m >= 50000, `synthetic fixture is 10k/50k (${syn.n}/${syn.m})`);
const lay = levelLayout(syn);
check(lay.x.every(Number.isFinite) && lay.y.every(Number.isFinite), "level layout finite");

const unified = fromUnified({
  nodes: [
    { id: "level:isced-3", type: "level", label: "Upper secondary", stage: "k12" },
    { id: "level:isced-6", type: "level", label: "Bachelor", stage: "undergrad" },
    { id: "level:cefr-a1", type: "level", label: "A1", stage: "language" },
    { id: "deck:02-physics", type: "deck", label: "02-physics" },
    { id: "atom:newton-1", type: "atom", label: "Inertia", deck: "02-physics" },
    { id: "cert:ged", type: "cert", label: "GED", stage: "k12" },
    { id: "job:17-2011.00", type: "job", label: "Aerospace Engineers" },
    { id: "lang:es", type: "language", label: "es" },
    { id: "pack:polingual-es", type: "pack", label: "Spanish" },
    { id: "figure:newton", type: "canonFigure", label: "Isaac Newton" },
  ],
  edges: [
    { s: "atom:newton-1", t: "deck:02-physics", type: "atom-deck", prov: "sourced" },
    { s: "cert:ged", t: "level:isced-3", type: "cert-level", prov: "sourced" },
    { s: "cert:ged", t: "atom:newton-1", type: "cert-atom", prov: "editorial" },
    { s: "job:17-2011.00", t: "level:isced-6", type: "job-level", prov: "sourced" },
    { s: "job:17-2011.00", t: "deck:02-physics", type: "job-deck", prov: "editorial" },
    { s: "pack:polingual-es", t: "lang:es", type: "pack-language", prov: "sourced" },
    { s: "figure:newton", t: "missing:x", type: "figure-branch", prov: "sourced" },
  ],
});
check(unified.levels.map((l) => l.id).join() === "isced-3,isced-6,cefr-a1", "unified levels ordered ISCED then CEFR");
check(unified.levels[2].code === "A1" && unified.levels[2].framework === "CEFR", "unified CEFR code");
const uById = new Map(unified.nodes.map((n) => [n.id, n]));
check(uById.get("atom:newton-1")?.url === "/research-os/learn/02-physics/newton-1", "unified atom lesson url");
check(uById.get("cert:ged")?.level === "isced-3", "unified cert level from edge");
check(uById.get("job:17-2011.00")?.level === "isced-6", "unified job level from edge");
check(uById.get("pack:polingual-es")?.language === "es", "unified pack language from edge");
check(uById.get("figure:newton")?.kind === "canon" && uById.get("deck:02-physics")?.kind === "branch", "unified kind mapping");
check(unified.edges.length === 6 && unified.edges[2].provenance === "editorial", "unified edges keep provenance and drop dangling");
const ug = unpackGraph(packGraph(unified));
const uPath = pathFromK12(ug, ug.byId.get("job:17-2011.00")!);
check(!!uPath && uPath[uPath.length - 1] === ug.byId.get("job:17-2011.00"), "unified path ends at the job");

const unifiedFile = join(__dirname, "../src/lib/academy/certgraph/unified.json");
const source = existsSync(unifiedFile) ? fromUnified(JSON.parse(readFileSync(unifiedFile, "utf8"))) : data;
const body = JSON.stringify(packGraph(source));
const hash = createHash("sha256").update(body).digest("hex").slice(0, 12);
check(manifest.real.endsWith(`graph.${hash}.json`), "manifest matches graph.json: run npm run certgraph:explorer");
check(readFileSync(join(__dirname, "../public", manifest.real), "utf8") === body, "hashed graph file matches adapter output");

if (failures) {
  console.error(`${failures} certgraph explorer check(s) failed`);
  process.exit(1);
}
console.log("certgraph explorer: ok");
