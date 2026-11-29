import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import test from "node:test";
import { SOURCES, srtToCues } from "./watch-subs.mjs";

const source = (file) => readFileSync(new URL(`../data/watch-sources/sintel/${file}`, import.meta.url), "utf8");

test("a timing line with an extra leading 00 starts its own cue", () => {
  assert.deepEqual(srtToCues(source("commons.fi.srt")).at(-1), { start: "00:12:24.000", end: "00:12:28.000", text: "Käännös: Nathan Letwory" });
});

test("a credit with no duration moves from the cues to the track credit", () => {
  const cues = srtToCues(source("sintel_cz.srt"));
  assert.ok(cues.every((c) => c.start !== c.end));
  assert.equal(cues[0].text, "Tato čepel má temnou minulost.");
  assert.match(SOURCES.sintel.cs.credit, /Michal Breškovec/);
});

test("ordinary timing lines keep their hours", () => {
  assert.equal(srtToCues("1\n01:02:03,500 --> 01:02:04,000\nHi")[0].start, "01:02:03.500");
});
