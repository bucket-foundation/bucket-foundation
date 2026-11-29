import { mkdtempSync, readFileSync, rmSync, writeFileSync } from "node:fs";
import { join } from "node:path";
import { execFileSync } from "node:child_process";
import { createHash } from "node:crypto";
import { creditLine, lessonText } from "../src/lib/academy/teach/pack";

let failures = 0;
function check(cond: boolean, msg: string) {
  if (!cond) {
    failures++;
    console.error("FAIL", msg);
  }
}

type Item = { id: string; status: string; reviewedBy: string | null; reviewedAt: string | null; reviewedHash: string | null; excerpt: { excerptSha256: string; range: number[] }; tasl: { author: unknown; licence: string | null; licenceVersion: string | null; contentHash: string }; kind: string };
const root = process.cwd();
const queuePath = join(root, "data/teach/review-queue.json");
const queue = JSON.parse(readFileSync(queuePath, "utf8")) as { items: Item[] };

check(queue.items.length >= 150, "queue holds the slice");
check(queue.items.every((i) => i.status === "pending" && !i.reviewedBy), "every built item starts pending");
for (const i of queue.items) {
  check(!!i.tasl.author && !!i.tasl.licence && /^[0-9a-f]{64}$/.test(i.tasl.contentHash), `${i.id} has credit, licence and hash`);
  check(i.excerpt.range.length === 2 && /^[0-9a-f]{64}$/.test(i.excerpt.excerptSha256), `${i.id} excerpt is offsets plus hash`);
  check(!("text" in (i.excerpt as object)), `${i.id} stores no section text`);
}

const base = queue.items[0];
const bytesDir = mkdtempSync(join(root, ".teach-bytes-"));
try {
  const url = "https://example.org/books/test/pages/1-1";
  const rawName = createHash("sha1").update(url).digest("hex");
  const page = "<main><p>Section one teaches the integral as accumulated change over an interval, with worked steps and a check.</p><p>Figure 1.2 A curve. (credit: someone)</p></main>";
  writeFileSync(join(bytesDir, rawName), page);
  const probe = JSON.parse(execFileSync("python3", ["-c", `import sys,json,hashlib;sys.path.insert(0,'scripts');import teach_common as tc;from pathlib import Path;t,_=tc.plain(Path(sys.argv[1]));print(json.dumps({'n':len(t),'h':hashlib.sha256(t.encode()).hexdigest()}))`, join(bytesDir, rawName)], { cwd: root, encoding: "utf8" })) as { n: number; h: string };
  const item = { ...base, id: "lesson:test", section: { ...((base as unknown as { section: object }).section), url }, excerpt: { ...base.excerpt, range: [0, probe.n], excerptSha256: probe.h }, figureExclusions: [], status: "approved", reviewedBy: "reviewer-1", reviewedAt: "2026-11-28", reviewedHash: probe.h };
  const qp = join(bytesDir, "queue.json");
  const op = join(bytesDir, "pack.json");
  writeFileSync(qp, JSON.stringify({ items: [item, ...queue.items.slice(0, 5)] }));
  const run = () => {
    execFileSync("python3", ["scripts/teach-build-pack.py", "--queue", qp, "--raw", bytesDir, "--out", op], { cwd: root, encoding: "utf8" });
    return JSON.parse(readFileSync(op, "utf8")) as { items: { id: string; text: string; figureExclusions: [number, number][]; tasl: unknown }[]; skipped: { id: string; reason: string }[] };
  };
  writeFileSync(qp, JSON.stringify({ items: queue.items }));
  check(run().items.length === 0, "the real pending queue builds an empty pack");
  for (const [k, v] of [["reviewedHash", "0".repeat(64)], ["reviewedBy", null], ["reviewedAt", null], ["status", "pending"]] as const) {
    writeFileSync(qp, JSON.stringify({ items: [{ ...item, [k]: v }] }));
    check(run().items.length === 0, `${k} = ${String(v).slice(0, 8)} blocks the item`);
  }
  writeFileSync(qp, JSON.stringify({ items: [item, ...queue.items.slice(0, 5)] }));
  const good = run();
  check(good.items.length === 1 && good.items[0].id === "lesson:test" && good.items[0].text.includes("accumulated change"), "build cuts excerpt text from verified source bytes");
  check(good.items.every((i) => i.id === "lesson:test"), "pending items never reach the built pack");
  const rendered = lessonText({ ...(good.items[0] as object), figureExclusions: [[0, 0]] } as never);
  check(rendered.includes("integral"), "lesson renders from the pack text");
  check(creditLine(good.items[0] as never).length > 0, "credit line renders from TASL");
  writeFileSync(join(bytesDir, rawName), page.replace("integral", "derivative"));
  const bad = run();
  check(bad.items.length === 0 && bad.skipped.some((x) => x.id === "lesson:test" && /no longer match/.test(x.reason)), "tampered source bytes block the item");
  execFileSync("python3", ["scripts/teach-takedown.py", "--queue", qp, "--raw", bytesDir], { cwd: root, encoding: "utf8" });
  const after = JSON.parse(readFileSync(qp, "utf8")) as { items: { id: string; status: string; reviewedBy: string | null; takedown?: { reason: string } }[] };
  const moved = after.items.find((x) => x.id === "lesson:test");
  check(moved?.status === "pending" && moved.reviewedBy === null && /changed since review/.test(moved.takedown?.reason ?? ""), "takedown moves a changed source back to pending with the reason");
} finally {
  rmSync(bytesDir, { recursive: true, force: true });
}
check(queue.items.every((i) => typeof i.tasl.author === "string" ? !/^[a-z0-9_.-]+$/.test(i.tasl.author) : true), "no login handle stands in for a credit");

if (failures) {
  console.error(`${failures} teach gate checks failed`);
  process.exit(1);
}
console.log("teach gate ok");
