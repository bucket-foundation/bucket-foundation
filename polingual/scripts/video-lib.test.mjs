import { test } from "node:test";
import assert from "node:assert/strict";
import { readdirSync, readFileSync } from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";
import { alignTrack, buildVideo, hasHumanTrack, isCreativeCommons, cuesFrom, indexEntry, parseVtt, toSeconds, validateVideo, VIDEO_LANGS } from "./video-lib.mjs";

const videos = path.join(path.dirname(fileURLToPath(import.meta.url)), "..", "public", "videos");

test("timestamps convert to seconds", () => {
  assert.equal(toSeconds("00:01:02.500"), 62.5);
  assert.equal(toSeconds("01:00:00.000"), 3600);
  assert.throws(() => toSeconds("aa:bb"));
});

test("chunks become cues with human tracks aligned", () => {
  const cues = cuesFrom([{ start: "00:00:01.000", end: "00:00:02.000", text: "Hola" }, { start: "00:00:03.000", end: "00:00:03.000", text: "x" }], "es");
  assert.equal(cues.length, 1);
  const track = parseVtt("WEBVTT\n\n1\n00:00:01.100 --> 00:00:01.500\n<i>Hel</i>\n\n2\n00:00:01,500 --> 00:00:01,900\nlo\n\n3\n00:00:05.000 --> 00:00:06.000\nlater\n");
  assert.equal(track.length, 3);
  const merged = alignTrack(cues, "en", track);
  assert.deepEqual(merged[0].text, { es: "Hola", en: "Hel lo" });
  assert.deepEqual(alignTrack(cues, "fr", [])[0].text, { es: "Hola" });
  const v = buildVideo({ meta: { id: "abc", title: "T", channel: "C", duration: 9.6, license: "Creative Commons Attribution license (reuse allowed)", webpage_url: "https://www.youtube.com/watch?v=abc" }, cues: merged, sourceLang: "es", langs: ["es", "en", "fr"] });
  assert.deepEqual(v.langs, ["es", "en"]);
  assert.equal(v.duration, 10);
  assert.deepEqual(validateVideo(v), []);
  assert.deepEqual(Object.keys(indexEntry(v, "/videos/abc.jpg")), ["id", "title", "channel", "duration", "langs", "thumb", "license", "source_url"]);
});

test("only uploaded caption tracks count as human", () => {
  assert.equal(hasHumanTrack({ subtitles: { "es-419": [] } }, "es"), true);
  assert.equal(hasHumanTrack({ subtitles: {}, automatic_captions: { es: [] } }, "es"), false);
});

test("seeded videos match the shared schema in every required language", () => {
  const index = JSON.parse(readFileSync(path.join(videos, "index.json"), "utf8"));
  assert.ok(index.length >= 3);
  for (const f of readdirSync(videos).filter((n) => n.endsWith(".json") && n !== "index.json")) {
    const v = JSON.parse(readFileSync(path.join(videos, f), "utf8"));
    assert.deepEqual(validateVideo(v), [], f);
    assert.ok(v.langs.includes(v.source_lang), `${f} lacks ${v.source_lang}`);
    for (const l of v.langs) assert.ok(VIDEO_LANGS.includes(l), `${f} has ${l}`);
    assert.ok(index.some((e) => e.id === v.id), `${f} missing from index`);
  }
});

test("only Creative Commons videos pass", () => {
  assert.equal(isCreativeCommons({ license: "Creative Commons Attribution license (reuse allowed)" }), true);
  assert.equal(isCreativeCommons({ license: "Standard YouTube License" }), false);
  assert.equal(isCreativeCommons({}), false);
  assert.ok(validateVideo({ id: "a", title: "t", channel: "c", duration: 1, source_lang: "es", license: "Standard", source_url: "x", langs: [], cues: [{ start: 0, end: 1, text: {} }] }).includes("license is not Creative Commons"));
});
