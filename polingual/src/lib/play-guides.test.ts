import assert from "node:assert/strict";
import { existsSync } from "node:fs";
import path from "node:path";
import test from "node:test";
import { PLAY_GUIDES, playGuide, playMeta, playPaths, PLAY_HUB_META } from "./play-guides";
import { sitemapPaths } from "./sitemap-paths";

const PLAY_DIR = path.join(process.cwd(), "src/app/(site)/play");

test("every guide belongs to a game page", () => {
  for (const g of PLAY_GUIDES) assert.ok(existsSync(path.join(PLAY_DIR, g.slug, "page.tsx")), g.slug);
});

test("slugs are unique and steps come in twos or fours", () => {
  assert.equal(new Set(PLAY_GUIDES.map((g) => g.slug)).size, PLAY_GUIDES.length);
  for (const g of PLAY_GUIDES) assert.ok(g.steps.length === 2 || g.steps.length === 4, g.slug);
});

test("each guide carries enough prose for a reader", () => {
  for (const g of PLAY_GUIDES) {
    const words = [g.intro, ...g.steps, g.practice].join(" ").split(/\s+/).length;
    assert.ok(words >= 60, `${g.slug} has ${words} words`);
  }
});

test("game pages and the hub are indexable with their own canonical", () => {
  assert.deepEqual(PLAY_HUB_META.robots, { index: true, follow: true });
  for (const g of PLAY_GUIDES) {
    const meta = playMeta(g.slug);
    assert.deepEqual(meta.robots, { index: true, follow: true });
    assert.equal(meta.alternates?.canonical, `https://www.polingual.com/play/${g.slug}`);
  }
});

test("the sitemap lists the hub and every game", () => {
  const paths = new Set(sitemapPaths());
  for (const p of playPaths()) assert.ok(paths.has(p), p);
});

test("an unknown slug throws", () => {
  assert.throws(() => playGuide("nope"));
});
