import test from "node:test";
import assert from "node:assert/strict";
import fs from "node:fs";
import path from "node:path";

const WATCH = path.resolve(process.cwd(), "polingual", "public", "watch");
const LANGS = "en es fr it pt de nl sv pl fi ru el ar hi ja zh ko he fa tr cs id vi th ta".split(" ");
const CREDIT = "(CC) Blender Foundation | studio.blender.org";

type Cue = { id: string; start: number; end: number; text: string };
type Film = {
  id: string;
  title: Record<string, string>;
  duration: number;
  license: string;
  credit: string;
  source: string;
  licenseUrl: string;
  video: string | null;
  poster: string;
  langs: string[];
  cues: number;
  translation: string;
  updated: string;
  subtitles: Record<string, { license: string; credit: string; url: string }>;
  pending: string[];
};

function seconds(stamp: string): number {
  const m = /^(\d\d):(\d\d):(\d\d)\.(\d\d\d)$/.exec(stamp.trim());
  assert.ok(m, `bad timestamp ${stamp}`);
  return Number(m[1]) * 3600 + Number(m[2]) * 60 + Number(m[3]) + Number(m[4]) / 1000;
}

function parse(file: string): Cue[] {
  const text = fs.readFileSync(file, "utf8");
  assert.ok(text.startsWith("WEBVTT\n"), `${file} lacks the WEBVTT header`);
  return text
    .split("\n\n")
    .slice(1)
    .filter((b) => b.trim())
    .map((block) => {
      const lines = block.split("\n").filter((l) => l !== "");
      assert.ok(lines.length >= 3, `${file}: short cue ${JSON.stringify(block)}`);
      const [a, b] = lines[1].split(" --> ");
      return { id: lines[0], start: seconds(a), end: seconds(b), text: lines.slice(2).join("\n") };
    });
}

const index = JSON.parse(fs.readFileSync(path.join(WATCH, "index.json"), "utf8")) as { version: number; films: Film[] };

test("index lists Tears of Steel and Sintel with every field", () => {
  assert.equal(index.version, 1);
  assert.deepEqual(index.films.map((f) => f.id), ["tears-of-steel", "sintel"]);
  for (const f of index.films) {
    assert.equal(f.credit, CREDIT);
    assert.match(f.license, /^CC BY/);
    assert.ok(f.duration > 600 && f.duration < 1200, `${f.id} duration ${f.duration}`);
    assert.equal(f.licenseUrl, "https://creativecommons.org/licenses/by/3.0/");
    if (f.video !== null) assert.match(f.video, /^https:\/\/download\.blender\.org\//);
    assert.match(f.poster, /^https:\/\/www\.polingual\.com\/watch\//);
    assert.match(f.source, /^https:\/\/studio\.blender\.org\//);
    assert.match(f.updated, /^\d{4}-\d\d-\d\d$/);
    assert.equal(f.translation, "human");
    assert.equal(f.langs[0], "en");
    assert.equal(new Set(f.langs).size, f.langs.length, `${f.id} repeats a language`);
    assert.deepEqual([...f.langs, ...f.pending].sort(), [...LANGS].sort(), `${f.id} langs and pending do not cover the language list`);
    assert.deepEqual(Object.keys(f.subtitles).sort(), [...f.langs].sort(), `${f.id} subtitles do not match langs`);
    for (const l of f.langs) {
      const track = f.subtitles[l];
      assert.match(track.license, /^CC BY/, `${f.id}/${l} licence`);
      assert.ok(track.credit.trim(), `${f.id}/${l} credit`);
      assert.match(track.url, /^https:\/\/(studio\.blender\.org|download\.blender\.org|commons\.wikimedia\.org)\//, `${f.id}/${l} url`);
    }
    for (const l of LANGS) assert.ok(f.title[l]?.trim(), `${f.id} title ${l}`);
    assert.ok(fs.existsSync(path.join(WATCH, f.id, "poster.jpg")), `${f.id} poster`);
  }
});

for (const film of index.films) {
  test(`${film.id}: the folder holds one track per listed language and no machine track`, () => {
    const files = fs.readdirSync(path.join(WATCH, film.id)).filter((n) => n.endsWith(".vtt")).sort();
    assert.deepEqual(files, film.langs.map((l) => `${l}.vtt`).sort());
  });

  test(`${film.id}: the English track matches the indexed cue count`, () => {
    assert.equal(parse(path.join(WATCH, film.id, "en.vtt")).length, film.cues);
  });

  for (const lang of film.langs) {
    test(`${film.id}/${lang}: cues are valid, ordered, inside the film and not left in English`, () => {
      const cues = parse(path.join(WATCH, film.id, `${lang}.vtt`));
      assert.ok(cues.length > 0, "no cues");
      cues.forEach((c, i) => {
        assert.equal(c.id, String(i + 1), `cue id ${i}`);
        assert.ok(c.start < c.end, `cue ${i + 1} ends before it starts`);
        if (i > 0) assert.ok(c.start >= cues[i - 1].start, `cue ${i + 1} out of order`);
        assert.ok(c.text.trim(), `cue ${i + 1} empty`);
        assert.ok(!/[<>]|&(?!amp;|lt;|gt;)/.test(c.text), `cue ${i + 1} unescaped markup`);
        assert.ok(!/-->/.test(c.text), `cue ${i + 1} holds a timing line`);
      });
      assert.ok(cues[cues.length - 1].end <= film.duration, "last cue past the end");
      if (lang !== "en") {
        const en = parse(path.join(WATCH, film.id, "en.vtt"));
        const english = new Set(en.map((c) => c.text.replace(/\n/g, " ")));
        const letters = new RegExp("\\p{L}+", "gu");
        const words = (text: string) => text.match(letters) ?? [];
        const same = cues.filter((c) => words(c.text).length > 1 && english.has(c.text.replace(/\n/g, " "))).length;
        assert.ok(same <= cues.length * 0.2, `${same} cues left in English`);
      }
    });
  }
}

test("Tears of Steel streams from Blender and Sintel waits for its own host", () => {
  const video = Object.fromEntries(index.films.map((f) => [f.id, f.video]));
  assert.equal(video["tears-of-steel"], "https://download.blender.org/demo/movies/ToS/tears_of_steel_720p.mov");
  assert.equal(video["sintel"], null);
});

test("no video files in the watch folder", () => {
  const walk = (dir: string): string[] =>
    fs.readdirSync(dir, { withFileTypes: true }).flatMap((e) => (e.isDirectory() ? walk(path.join(dir, e.name)) : [e.name]));
  const video = walk(WATCH).filter((n) => /\.(mp4|mov|mkv|webm|m4v|ts|m3u8)$/i.test(n));
  assert.deepEqual(video, []);
});
