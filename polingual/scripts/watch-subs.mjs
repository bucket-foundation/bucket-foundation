#!/usr/bin/env node
import { readFileSync, writeFileSync, readdirSync, unlinkSync } from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";

const here = path.dirname(fileURLToPath(import.meta.url));
const SRC = path.join(here, "..", "data", "watch-sources");
const OUT = path.join(here, "..", "public", "watch");

const BLENDER_SINTEL = "https://download.blender.org/durian/subs/";
const BLENDER_TOS = "https://download.blender.org/demo/movies/ToS/subtitles/";
const COMMONS = "https://commons.wikimedia.org/wiki/TimedText:";
export const WATCH_LANGS = ["en", "es", "fr", "it", "pt", "de", "nl", "sv", "pl", "fi", "ru", "el", "ar", "hi", "ja", "zh", "ko", "he", "fa", "tr", "cs", "id", "vi", "th", "ta"];
const blender = { license: "CC BY 3.0", credit: "Blender Foundation community translators" };
const commons = { license: "CC BY-SA 4.0", credit: "Wikimedia Commons contributors" };

export const SOURCES = {
  sintel: {
    ar: { file: "sintel_ar.srt", encoding: "windows-1256", url: `${BLENDER_SINTEL}sintel_ar.srt`, ...blender },
    cs: { file: "sintel_cz.srt", url: `${BLENDER_SINTEL}sintel_cz.srt`, ...blender, credit: "Michal Breškovec, Blender Foundation community translators" },
    de: { file: "commons.de.srt", url: `${COMMONS}Sintel_movie_4K.webm.de.srt`, ...commons },
    el: { file: "sintel_gr.srt", url: `${BLENDER_SINTEL}sintel_gr.srt`, ...blender },
    es: { file: "commons.es.srt", url: `${COMMONS}Sintel_movie_4K.webm.es.srt`, ...commons },
    fa: { file: "sintel_fa.srt", url: `${BLENDER_SINTEL}sintel_fa.srt`, ...blender },
    fi: { file: "commons.fi.srt", url: `${COMMONS}Sintel_movie_4K.webm.fi.srt`, ...commons },
    fr: { file: "sintel_fr.srt", url: `${BLENDER_SINTEL}sintel_fr.srt`, ...blender },
    he: { file: "sintel_he.srt", encoding: "windows-1255", url: `${BLENDER_SINTEL}sintel_he.srt`, ...blender },
    hi: { file: "commons.hi.srt", url: `${COMMONS}Sintel_movie_4K.webm.hi.srt`, ...commons },
    id: { file: "sintel_id.srt", url: `${BLENDER_SINTEL}sintel_id.srt`, ...blender },
    it: { file: "commons.it.srt", url: `${COMMONS}Sintel_movie_4K.webm.it.srt`, ...commons },
    ja: { file: "sintel_jp.srt", url: `${BLENDER_SINTEL}sintel_jp.srt`, ...blender },
    ko: { file: "sintel_ko.srt", url: `${BLENDER_SINTEL}sintel_ko.srt`, ...blender },
    nl: { file: "sintel_nl.srt", url: `${BLENDER_SINTEL}sintel_nl.srt`, ...blender },
    pl: { file: "sintel_pl.srt", encoding: "windows-1250", url: `${BLENDER_SINTEL}sintel_pl.srt`, ...blender },
    pt: { file: "commons.pt.srt", url: `${COMMONS}Sintel_movie_4K.webm.pt.srt`, ...commons },
    ru: { file: "sintel_ru.srt", url: `${BLENDER_SINTEL}sintel_ru.srt`, ...blender },
    sv: { file: "sintel_swe.srt", encoding: "windows-1252", url: `${BLENDER_SINTEL}sintel_swe.srt`, ...blender },
    th: { file: "sintel_th.srt", encoding: "windows-874", url: `${BLENDER_SINTEL}sintel_th.srt`, ...blender },
    tr: { file: "sintel_tr.srt", url: `${BLENDER_SINTEL}sintel_tr.srt`, ...blender },
    vi: { file: "sintel_vi.srt", url: `${BLENDER_SINTEL}sintel_vi.srt`, ...blender },
    zh: { file: "sintel_chs.srt", encoding: "gbk", url: `${BLENDER_SINTEL}sintel_chs.srt`, ...blender },
  },
  "tears-of-steel": {
    ar: { file: "commons.ar.srt", url: `${COMMONS}Tears_of_Steel_in_4k_-_Official_Blender_Foundation_release.webm.ar.srt`, ...commons },
    cs: { file: "TOS-CZ.srt", url: `${BLENDER_TOS}TOS-CZ.srt`, ...blender },
    de: { file: "TOS-de.srt", url: `${BLENDER_TOS}TOS-de.srt`, ...blender },
    el: { file: "TOS-GK.srt", url: `${BLENDER_TOS}TOS-GK.srt`, ...blender },
    es: { file: "TOS-es.srt", url: `${BLENDER_TOS}TOS-es.srt`, ...blender },
    fa: { file: "TOS-Persian.srt", url: `${BLENDER_TOS}TOS-Persian.srt`, ...blender },
    fr: { file: "TOS-fr-orig.srt", url: `${BLENDER_TOS}TOS-fr-orig.srt`, ...blender },
    he: { file: "TOS-HE.srt", url: `${BLENDER_TOS}TOS-HE.srt`, ...blender },
    id: { file: "TOS-Indonesian.srt", url: `${BLENDER_TOS}TOS-Indonesian.srt`, ...blender },
    it: { file: "TOS-it.srt", url: `${BLENDER_TOS}TOS-it.srt`, ...blender },
    ja: { file: "TOS-JP.srt", url: `${BLENDER_TOS}TOS-JP.srt`, ...blender },
    nl: { file: "TOS-nl.srt", url: `${BLENDER_TOS}TOS-nl.srt`, ...blender },
    pl: { file: "TOS-PL-please-review.srt", url: `${BLENDER_TOS}TOS-PL-please-review.srt`, ...blender },
    pt: { file: "TOS-PT-BR.srt", url: `${BLENDER_TOS}TOS-PT-BR.srt`, ...blender },
    ru: { file: "TOS-ru.srt", url: `${BLENDER_TOS}TOS-ru.srt`, ...blender },
    zh: { file: "TOS-CH.srt", url: `${BLENDER_TOS}TOS-CH.srt`, ...blender },
  },
};

function decode(buf, encoding) {
  if (encoding) return new TextDecoder(encoding).decode(buf);
  if (buf[0] === 0xff && buf[1] === 0xfe) return new TextDecoder("utf-16le").decode(buf);
  return new TextDecoder("utf-8").decode(buf);
}

function stamp(s) {
  const [h, m, rest] = s.trim().replace(",", ".").replace(/^00:(?=\d+:\d+:\d)/, "").split(":");
  const [sec, ms = "0"] = rest.split(".");
  return `${h.padStart(2, "0")}:${m.padStart(2, "0")}:${sec.padStart(2, "0")}.${ms.padEnd(3, "0").slice(0, 3)}`;
}

export function srtToCues(text) {
  const lines = text.replace(/^\uFEFF/, "").replace(/\r/g, "").split("\n").map((l) => l.trim());
  const isTime = (l) => /^(?:00:)?\d+:\d+:\d+(?:[.,]\d+)?\s*-{1,2}>/.test(l);
  const nextTime = (i) => {
    for (let j = i + 1; j < lines.length; j++) if (lines[j]) return isTime(lines[j]);
    return true;
  };
  const cues = [];
  let cur = null;
  lines.forEach((l, i) => {
    if (isTime(l)) {
      const [a, b] = l.split(/-{1,2}>/);
      cur = { start: stamp(a), end: stamp(b.trim().split(/\s+/)[0]), lines: [] };
      cues.push(cur);
    } else if (cur && l && !(/^\d+$/.test(l) && nextTime(i))) cur.lines.push(l.replace(/<[^>]+>/g, ""));
  });
  return cues.map(({ start, end, lines: body }) => ({ start, end, text: body.join("\n").trim() })).filter((c) => c.text && c.start !== c.end);
}

export function toVtt(cues) {
  return "WEBVTT\n\n" + cues.map((c, i) => `${i + 1}\n${c.start} --> ${c.end}\n${c.text}`).join("\n\n") + "\n";
}

function main() {
  const indexPath = path.join(OUT, "index.json");
  const index = JSON.parse(readFileSync(indexPath, "utf8"));
  for (const film of index.films) {
    const sources = SOURCES[film.id] ?? {};
    const subtitles = { en: { license: film.license, credit: "Blender Foundation", url: film.source } };
    for (const [lang, s] of Object.entries(sources)) {
      const cues = srtToCues(decode(readFileSync(path.join(SRC, film.id, s.file)), s.encoding));
      if (cues.length < 10) throw new Error(`${film.id} ${lang}: only ${cues.length} cues`);
      writeFileSync(path.join(OUT, film.id, `${lang}.vtt`), toVtt(cues));
      subtitles[lang] = { license: s.license, credit: s.credit, url: s.url };
    }
    for (const f of readdirSync(path.join(OUT, film.id))) {
      if (f.endsWith(".vtt") && !subtitles[f.replace(/\.vtt$/, "")]) unlinkSync(path.join(OUT, film.id, f));
    }
    film.langs = WATCH_LANGS.filter((l) => subtitles[l]);
    film.pending = WATCH_LANGS.filter((l) => !subtitles[l]);
    film.translation = "human";
    film.subtitles = subtitles;
    console.log(`${film.id}: ${film.langs.length} human tracks (${film.langs.join(" ")})`);
  }
  writeFileSync(indexPath, JSON.stringify(index, null, 1) + "\n");
}

if (process.argv[1] === fileURLToPath(import.meta.url)) main();
