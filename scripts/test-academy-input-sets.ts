import test from "node:test";
import assert from "node:assert/strict";
import crypto from "node:crypto";
import fs from "node:fs";
import path from "node:path";
import { loadBundle } from "../src/lib/academy/input-selector";

const ROOT = process.env.POLINGUAL_INPUT_SETS;

test("the web parser loads every language in both input sets", { skip: !ROOT }, async () => {
  const out: Record<string, unknown> = {};
  for (const set of ["clean", "rollback"]) {
    const dir = path.join(ROOT!, set);
    const raw = fs.readFileSync(path.join(dir, "manifest.json"));
    const fetcher = (async (url: string) => new Response(fs.readFileSync(path.join(dir, path.basename(url))))) as unknown as typeof fetch;
    const counts: Record<string, number[]> = {};
    for (const [lang, entry] of Object.entries(JSON.parse(raw.toString("utf8")).langs as Record<string, { items: number; units: number }>)) {
      const b = await loadBundle(lang, "/input", fetcher);
      assert.ok(b, `${set} ${lang}`);
      assert.deepEqual([b.lang, b.items.length, b.units.length], [lang, entry.items, entry.units]);
      counts[lang] = [b.items.length, b.units.length];
    }
    out[set] = { manifestSha256: crypto.createHash("sha256").update(raw).digest("hex"), counts };
  }
  fs.mkdirSync(path.join(ROOT!, "parsers"), { recursive: true });
  fs.writeFileSync(path.join(ROOT!, "parsers", "typescript.json"), JSON.stringify(out));
});
