import { test } from "node:test";
import assert from "node:assert/strict";
import { execFileSync } from "node:child_process";
import { readFileSync } from "node:fs";

const queue = JSON.parse(readFileSync("data/teach/review-queue.json", "utf8"));
const map = JSON.parse(readFileSync("data/teach/es-map.json", "utf8"));

test("every queue item has one es-map row", () => {
  assert.equal(map.items.length, queue.items.length);
  assert.deepEqual(new Set(map.items.map((i) => i.id)), new Set(queue.items.map((i) => i.id)));
});

test("FAA items are safety-scope or human, never machine-needed", () => {
  for (const i of map.items.filter((x) => x.family === "faa")) assert.notEqual(i.status, "machine-needed");
});

test("human pairs carry a usable Spanish source and evidence", () => {
  for (const i of map.items.filter((x) => x.status === "human")) {
    assert.ok(i.es && i.es.usable && /^https:\/\//.test(i.es.url));
    assert.match(i.evidence, /section \d+\.\d+/);
  }
  for (const i of map.items) assert.ok(i.evidence.length > 0);
});

test("totals add up to the item count", () => {
  const n = Object.values(map.totals).reduce((a, c) => a + Object.values(c).reduce((x, y) => x + y, 0), 0);
  assert.equal(n, map.items.length);
});

test("matcher pairs a section by number and cognates and rejects a renumbered one", () => {
  const out = execFileSync("python3", ["-c", `
import importlib.util, json
s = importlib.util.spec_from_file_location("m", "scripts/teach-es-map.py"); m = importlib.util.module_from_spec(s); s.loader.exec_module(m)
row = {"sourceId": "openstax:introducción-estadística", "sectionTitle": "7.1 El teorema central del límite para medias muestrales", "url": "https://openstax.org/x", "licence": "CC-BY", "usable": True}
other = dict(row, sectionTitle="7.1 Diagramas de cajas")
item = {"section": {"sourceId": "openstax:introductory-statistics", "title": "7.1 The Central Limit Theorem for Sample Means"}, "tasl": {"author": "OpenStax"}}
books = m.load_es()[2]
good, _ = m.match(item, {"introducción-estadística": {"7.1": row}}, {}, books)
bad, _ = m.match(item, {"introducción-estadística": {"7.1": other}}, {}, books)
print(json.dumps([bool(good), bool(bad)]))
`], { encoding: "utf8" });
  assert.deepEqual(JSON.parse(out), [true, false]);
});

test("every Spanish book id the script uses exists in the index", () => {
  const ids = new Set();
  const gz = execFileSync("python3", ["-c", "import gzip,json\nfor l in gzip.open('data/opensources/index/openstax.jsonl.gz','rt'):\n r=json.loads(l)\n print(r['sourceId'])"], { encoding: "utf8", maxBuffer: 1 << 26 });
  for (const line of gz.split("\n")) if (line) ids.add(line);
  assert.ok(Object.keys(map.esBooks).length >= 11);
  for (const id of Object.values(map.esBooks)) assert.ok(ids.has(`openstax:${id}`), id);
});
