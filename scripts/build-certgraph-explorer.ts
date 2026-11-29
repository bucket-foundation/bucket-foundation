import { createHash } from "node:crypto";
import { existsSync, mkdirSync, readFileSync, readdirSync, rmSync, writeFileSync } from "node:fs";
import { join } from "node:path";
import { CERT_GRAPH } from "../src/lib/academy/certgraph";
import { fromCertGraph, fromUnified, packGraph } from "../src/lib/academy/certgraph/explorer/adapter";

const ROOT = join(__dirname, "..");
const OUT = join(ROOT, "public/academy/certgraph");
mkdirSync(OUT, { recursive: true });
for (const f of readdirSync(OUT)) rmSync(join(OUT, f));

function emit(name: string, data: unknown): string {
  const body = JSON.stringify(data);
  const hash = createHash("sha256").update(body).digest("hex").slice(0, 12);
  const file = `${name}.${hash}.json`;
  writeFileSync(join(OUT, file), body);
  return `/academy/certgraph/${file}`;
}

const UNIFIED = join(ROOT, "src/lib/academy/certgraph/unified.json");
const real = existsSync(UNIFIED) ? fromUnified(JSON.parse(readFileSync(UNIFIED, "utf8"))) : fromCertGraph(CERT_GRAPH);
const manifest = {
  real: emit("graph", packGraph(real)),
  counts: { nodes: real.nodes.length, edges: real.edges.length },
};
writeFileSync(join(ROOT, "src/lib/academy/certgraph/explorer/manifest.json"), JSON.stringify(manifest, null, 2) + "\n");
console.log(manifest);
