#!/usr/bin/env node
import { spawn } from "node:child_process";
import fs from "node:fs";
import os from "node:os";
import path from "node:path";
import readline from "node:readline";
import { fileURLToPath } from "node:url";

const __dir = path.dirname(fileURLToPath(import.meta.url));
const REPO = path.join(__dir, "..", "..");
const OUTS = [path.join(__dir, "corpus", "lang-phrases.json"), path.join(REPO, "apple", "Shared", "Corpus", "lang-phrases.json")];
const TATOEBA = process.env.TATOEBA_DIR ?? path.join(os.homedir(), "agfarms", ".cache", "polingual-src", "tatoeba");

const LANGS = { es: "spa", fr: "fra", it: "ita", pt: "por", de: "deu", nl: "nld", sv: "swe", ru: "rus", ja: "jpn", zh: "cmn", el: "ell", fi: "fin", pl: "pol", ko: "kor", hi: "hin", ar: "ara" };

const SPEC = [
  ["hello", "hello", "greeting"],
  ["good-morning", "good morning", "greeting"],
  ["good-afternoon", "good afternoon", "greeting"],
  ["good-evening", "good evening", "greeting"],
  ["good-night", "good night", "greeting"],
  ["goodbye", "goodbye", "greeting"],
  ["see-you-later", "see you later", "greeting"],
  ["welcome", "welcome", "greeting"],
  ["long-time-no-see", "long time no see", "greeting"],
  ["thank-you", "thank you", "courtesy"],
  ["thank-you-very-much", "thank you very much", "courtesy"],
  ["you-are-welcome", "you're welcome", "courtesy"],
  ["please", "please", "courtesy"],
  ["excuse-me", "excuse me", "courtesy"],
  ["sorry", "I'm sorry", "courtesy"],
  ["yes", "yes", "courtesy"],
  ["no", "no", "courtesy"],
  ["maybe", "maybe", "courtesy"],
  ["of-course", "of course", "courtesy"],
  ["no-problem", "no problem", "courtesy"],
  ["how-are-you", "how are you?", "intro"],
  ["i-am-fine", "I'm fine", "intro"],
  ["and-you", "and you?", "intro"],
  ["my-name-is", "my name is...", "intro"],
  ["nice-to-meet-you", "nice to meet you", "intro"],
  ["what-is-your-name", "what is your name?", "intro"],
  ["where-are-you-from", "where are you from?", "intro"],
  ["i-am-from", "I'm from...", "intro"],
  ["how-old-are-you", "how old are you?", "smalltalk"],
  ["nice-day", "have a nice day", "smalltalk"],
  ["take-care", "take care", "smalltalk"],
  ["do-you-speak-english", "do you speak English?", "survival"],
  ["i-dont-understand", "I don't understand", "survival"],
  ["i-dont-know", "I don't know", "survival"],
  ["can-you-help-me", "can you help me?", "survival"],
  ["can-you-repeat", "can you repeat that?", "survival"],
  ["speak-slowly", "please speak slowly", "survival"],
  ["where-is", "where is...?", "survival", ["where is it"]],
  ["where-is-the-bathroom", "where is the bathroom?", "survival"],
  ["i-want", "I want...", "survival"],
  ["i-need", "I need...", "survival"],
  ["help", "help!", "survival"],
  ["i-am-lost", "I am lost", "survival"],
  ["call-the-police", "call the police", "survival"],
  ["i-am-sick", "I am sick", "survival"],
  ["the-check-please", "the check, please", "dining"],
  ["water-please", "water, please", "dining"],
  ["menu-please", "the menu, please", "dining", ["menu, please", "may i have the menu, please", "can i see the menu, please", "may i see the menu, please", "could i see the menu, please", "could i have the menu, please"]],
  ["i-am-hungry", "I am hungry", "dining"],
  ["i-am-thirsty", "I am thirsty", "dining"],
  ["cheers", "cheers!", "dining"],
  ["delicious", "delicious", "dining"],
  ["i-would-like", "I would like...", "dining"],
  ["how-much", "how much?", "shopping"],
  ["too-expensive", "too expensive", "shopping"],
  ["i-am-just-looking", "I'm just looking", "shopping"],
  ["i-will-take-it", "I'll take it", "shopping"],
  ["do-you-accept-cards", "do you accept cards?", "shopping", ["do you accept credit cards", "can i pay by credit card", "can i pay with a credit card"]],
  ["left", "left", "direction", ["turn left"]],
  ["right", "right", "direction"],
  ["straight-ahead", "straight ahead", "direction", ["go straight ahead", "go straight", "straight ahead"]],
  ["how-do-i-get-to", "how do I get to...?", "direction"],
  ["stop-here", "stop here, please", "direction", ["stop here", "please stop here"]],
  ["what-time-is-it", "what time is it?", "time"],
  ["today", "today", "time", ["today", "what day is today"]],
  ["tomorrow", "tomorrow", "time"],
  ["yesterday", "yesterday", "time"],
  ["now", "now", "time"],
  ["good", "good", "basics"],
  ["bad", "bad", "basics", ["that's bad", "it's bad"]],
  ["i-love-you", "I love you", "basics"],
  ["i-agree", "I agree", "basics"],
  ["i-like-it", "I like it", "basics"],
  ["congratulations", "congratulations", "basics"],
  ["i-am-american", "I am American", "smalltalk", ["i'm american", "i am an american"]],
  ["i-dont-speak", "I don't speak...", "survival", ["i don't speak english"]],
  ["what-does-this-mean", "what does this mean?", "survival"],
  ["one-moment", "one moment, please", "courtesy", ["just a moment", "one moment please", "one moment", "wait a moment"]],
  ["where-is-the-station", "where is the station?", "direction"],
  ["i-have-a-reservation", "I have a reservation", "dining"],
  ["open", "open", "shopping"],
  ["closed", "closed", "shopping"],
];

export function norm(s) {
  return String(s)
    .toLowerCase()
    .replace(/[’‘]/g, "'")
    .replace(/[.!?,¿¡。！？、…"«»]/g, " ")
    .replace(/\s+/g, " ")
    .trim();
}

async function* rows(file) {
  const child = spawn("bzcat", [file], { stdio: ["ignore", "pipe", "inherit"] });
  for await (const line of readline.createInterface({ input: child.stdout, crlfDelay: Infinity })) yield line.split("\t");
}

const GREEK_HOMOGLYPHS = { "á": "ά", "é": "έ", "í": "ί", "ó": "ό", "ú": "ύ" };

export function clean(lang, text) {
  return lang === "el" ? text.replace(/[áéíóú]/g, (c) => GREEK_HOMOGLYPHS[c]) : text;
}

export function display(lang, text) {
  let t = clean(lang, text).trim().replace(/^[¿¡]+/, "").replace(/[\s.!?。！？।]+$/u, "").replace(/[؟]$/u, "");
  if (!/^I\b/.test(t) && !/^\p{Lu}{2}/u.test(t)) t = t.charAt(0).toLocaleLowerCase(lang) + t.slice(1);
  return t;
}

export function pick(cands) {
  const count = new Map();
  for (const c of cands) count.set(c.text, (count.get(c.text) ?? 0) + 1);
  return [...cands].sort((a, b) => count.get(b.text) - count.get(a.text) || a.id - b.id)[0];
}

async function main() {
  const want = new Map(SPEC.flatMap(([id, en, , aliases = []]) => [en, ...aliases].map((t) => [norm(t), id])));
  const eng = new Map();
  for await (const [id, , text, user] of rows(path.join(TATOEBA, "eng_sentences_detailed.tsv.bz2"))) {
    const pid = want.get(norm(text));
    if (pid) eng.set(Number(id), { pid, id: Number(id), text, user });
  }
  const forms = new Map(SPEC.map(([id]) => [id, {}]));
  for (const [lang, code] of Object.entries(LANGS)) {
    const links = new Map();
    for await (const [a, b] of rows(path.join(TATOEBA, `eng-${code}_links.tsv.bz2`))) {
      const e = eng.get(Number(a));
      if (e) links.set(Number(b), e);
    }
    const cands = new Map();
    for await (const [id, , text, user] of rows(path.join(TATOEBA, `${code}_sentences_detailed.tsv.bz2`))) {
      const e = links.get(Number(id));
      if (!e) continue;
      if (!cands.has(e.pid)) cands.set(e.pid, []);
      cands.get(e.pid).push({ id: Number(id), text, user, eng: e });
    }
    for (const [pid, list] of cands) forms.get(pid)[lang] = list;
  }
  const phrases = [];
  const missing = [];
  for (const [id, , category] of SPEC) {
    const f = forms.get(id);
    const langs = Object.keys(f);
    if (!langs.length) {
      missing.push(id);
      continue;
    }
    const src = pick(langs.flatMap((l) => [...new Set(f[l].map((c) => c.eng))]).map((e) => ({ ...e, text: String(e.id) })));
    src.text = eng.get(src.id).text;
    const chosen = Object.fromEntries(langs.map((l) => {
      const direct = f[l].filter((c) => c.eng.id === src.id);
      const pool = direct.length ? direct : f[l];
      const voweled = l === "ar" ? f[l].filter((c) => /[\u064B-\u0652]/.test(c.text)) : [];
      return [l, pick(voweled.length ? voweled : pool)];
    }));
    const all = { en: src, ...chosen };
    phrases.push({
      id,
      en: src.text,
      category,
      forms: Object.fromEntries(Object.entries(all).map(([l, s]) => [l, display(l, s.text)])),
      tatoeba: Object.fromEntries(Object.entries(all).map(([l, s]) => [l, { id: s.id, by: s.user, text: s.text }])),
    });
  }
  const langs = [...new Set(phrases.flatMap((p) => Object.keys(p.forms)))].sort();
  const coverage = Object.fromEntries(langs.map((l) => [l, phrases.filter((p) => p.forms[l]).length]));
  const out = {
    meta: {
      builder: "build-phrases.mjs",
      bead: "bkt-h9zu9",
      built: new Date().toISOString().slice(0, 10),
      title: "Polyglot Phrases: beginner phrases from Tatoeba",
      note: "Every form is a human-written Tatoeba sentence linked to the English sentence by Tatoeba contributors. Forms drop sentence-final punctuation and start lowercase; phrases[].tatoeba keeps the sentence as written. A language is absent on a phrase when Tatoeba has no linked translation of the same meaning.",
      license: "Sentences from Tatoeba (tatoeba.org), CC BY 2.0 FR. Each form credits its Tatoeba sentence id and contributor under phrases[].tatoeba.",
      attribution: "Phrases from Tatoeba (tatoeba.org) contributors, CC BY 2.0 FR.",
      languages: langs,
      phraseCount: phrases.length,
      coverage,
      categories: [...new Set(phrases.map((p) => p.category))],
      missing,
    },
    phrases,
  };
  for (const o of OUTS) fs.writeFileSync(o, JSON.stringify(out) + "\n");
  console.log(`lang-phrases.json: ${out.meta.phraseCount}/${SPEC.length} phrases across ${langs.length} languages`);
  console.log("  coverage:", langs.map((l) => `${l}:${coverage[l]}`).join(" "));
  console.log("  missing:", out.meta.missing.join(" "));
}

if (process.argv[1] === fileURLToPath(import.meta.url)) await main();
