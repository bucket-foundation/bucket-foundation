import { describe, expect, test } from "bun:test";
import { existsSync, readFileSync } from "node:fs";
import { join } from "node:path";

const ACADEMY = join(import.meta.dir, "../../../src/lib/academy");
const SHARED = join(import.meta.dir, "../../../node_modules/@bucket-foundation/academy-shared/src/lib/academy");
const at = (f: string) => (existsSync(join(ACADEMY, f)) ? join(ACADEMY, f) : join(SHARED, f));
const FILES = ["engine.ts", "fsrs.ts", "mastery.ts"];
const BANNED: [string, RegExp][] = [
  ["next/*", /from\s+["']next(\/|["'])/],
  ["react-dom", /["']react-dom/],
  ["window", /\bwindow\b/],
  ["document", /\bdocument\b/],
  ["localStorage", /\blocalStorage\b/],
  ["use client", /["']use client["']/],
];

describe("academy engine stays runtime neutral", () => {
  for (const f of FILES)
    test(`${f} uses no browser or Next API`, () => {
      const src = readFileSync(at(f), "utf8");
      expect(BANNED.filter(([, re]) => re.test(src)).map(([name]) => name)).toEqual([]);
    });

  test("engine, fsrs and mastery build for bun", async () => {
    const out = await Bun.build({ entrypoints: FILES.map(at), target: "bun", external: [] });
    expect(out.logs.filter((l) => l.level === "error")).toEqual([]);
    expect(out.success).toBe(true);
  });
});
