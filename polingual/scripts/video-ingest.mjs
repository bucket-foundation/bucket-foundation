#!/usr/bin/env node
import { execFileSync } from "node:child_process";
import { copyFileSync, existsSync, mkdirSync, readdirSync, readFileSync, writeFileSync } from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";
import { alignTrack, buildVideo, cuesFrom, hasHumanTrack, indexEntry, isCreativeCommons, parseVtt, validateVideo, VIDEO_LANGS } from "./video-lib.mjs";

const here = path.dirname(fileURLToPath(import.meta.url));
const OUT = path.join(here, "..", "public", "videos");
const BLOCKED = new Set(JSON.parse(readFileSync(path.join(here, "input_provenance.json"), "utf8")).blockedVideos);

function args(argv) {
  const o = { urls: [], source: "en", langs: VIDEO_LANGS, dir: null, indexOnly: false };
  for (let i = 0; i < argv.length; i++) {
    const a = argv[i];
    if (a === "--source") o.source = argv[++i];
    else if (a === "--langs") o.langs = argv[++i].split(",");
    else if (a === "--dir") o.dir = argv[++i];
    else if (a === "--index-only") o.indexOnly = true;
    else o.urls.push(a);
  }
  return o;
}

function pull(url, source) {
  const out = execFileSync("agf-yt", ["pull", url, "--venture", "bucket-foundation", "--lang", source], { encoding: "utf8", stdio: ["ignore", "pipe", "inherit"] });
  return out.trim().split("\n").at(-1);
}

function humanTrack(dir, meta, lang) {
  const file = path.join(dir, `human.${lang}.vtt`);
  if (!existsSync(file)) {
    const url = meta.webpage_url ?? `https://www.youtube.com/watch?v=${meta.id}`;
    execFileSync("yt-dlp", ["--skip-download", "--write-subs", "--no-write-auto-subs", "--sub-langs", lang, "--sub-format", "vtt", "-o", path.join(dir, "human"), url], { stdio: ["ignore", "ignore", "inherit"] });
  }
  return existsSync(file) ? parseVtt(readFileSync(file, "utf8")) : [];
}

function ingest(dir, o) {
  const meta = JSON.parse(readFileSync(path.join(dir, "metadata.json"), "utf8"));
  if (BLOCKED.has(meta.id)) throw new Error(`${meta.id}: human authorship is unproven, refusing`);
  if (!isCreativeCommons(meta)) throw new Error(`${meta.id}: license "${meta.license ?? "unknown"}" is not Creative Commons, refusing`);
  if (!hasHumanTrack(meta, o.source)) throw new Error(`${meta.id}: no human ${o.source} captions, refusing`);
  const chunks = JSON.parse(readFileSync(path.join(dir, "transcript.json"), "utf8"));
  let cues = cuesFrom(chunks, o.source);
  for (const lang of o.langs) {
    if (lang === o.source || !hasHumanTrack(meta, lang)) continue;
    cues = alignTrack(cues, lang, humanTrack(dir, meta, lang));
    process.stderr.write(`  ${meta.id} ${lang} human track\n`);
  }
  const video = buildVideo({ meta, cues, sourceLang: o.source, langs: [o.source, ...o.langs.filter((l) => l !== o.source)] });
  const errors = validateVideo(video);
  if (errors.length) throw new Error(`${meta.id}: ${errors.join("; ")}`);
  mkdirSync(OUT, { recursive: true });
  writeFileSync(path.join(OUT, `${video.id}.json`), JSON.stringify(video));
  const thumb = path.join(dir, "thumbnail.jpg");
  if (existsSync(thumb)) copyFileSync(thumb, path.join(OUT, `${video.id}.jpg`));
  return video.id;
}

function writeIndex() {
  const videos = readdirSync(OUT)
    .filter((f) => f.endsWith(".json") && f !== "index.json")
    .map((f) => JSON.parse(readFileSync(path.join(OUT, f), "utf8")))
    .sort((a, b) => a.title.localeCompare(b.title));
  const index = videos.map((v) => indexEntry(v, existsSync(path.join(OUT, `${v.id}.jpg`)) ? `/videos/${v.id}.jpg` : `https://i.ytimg.com/vi/${v.id}/hqdefault.jpg`));
  writeFileSync(path.join(OUT, "index.json"), JSON.stringify(index, null, 1));
  return index.length;
}

function main() {
  const o = args(process.argv.slice(2));
  if (!o.indexOnly) {
    const dirs = o.dir ? [o.dir] : o.urls.map((u) => pull(u, o.source));
    if (!dirs.length) {
      console.error("usage: video-ingest <youtube-url>... [--source es] [--langs en,es,fr,de,pt,it,ja] | --dir <agf-yt folder> | --index-only");
      process.exit(2);
    }
    for (const d of dirs) console.log(`wrote ${ingest(d, o)}`);
  }
  console.log(`index: ${writeIndex()} videos`);
}

try {
  main();
} catch (e) {
  console.error(e instanceof Error ? e.message : e);
  process.exit(1);
}
