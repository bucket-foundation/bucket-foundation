import { readFileSync } from "node:fs";
const html = readFileSync(new URL("../brand/d8/applications.html", import.meta.url), "utf8");
const js = html.slice(html.lastIndexOf("<script>") + 8, html.lastIndexOf("</script>")).split("const $=")[0];
const normSrc = html.match(/const norm=[^\n]*?;(?=\n|let )/)[0];
const { TRACKS, GL, norm } = new Function(`${js};${normSrc}return {TRACKS,GL,norm}`)();
let fail = 0;
for (const [k, t] of Object.entries(TRACKS)) {
  for (const line of t.story) for (const w of line.split(" ")) {
    const n = norm(w);
    if (!n) continue;
    if (n !== n.replace(/[^\p{L}\p{N}]/gu, "")) { fail++; console.error("FAIL punctuation left", k, w); }
    if (!GL[n] || !GL[n].trim()) { fail++; console.error("FAIL no gloss", k, n); }
  }
  if (t.story.length !== t.meta.length) { fail++; console.error("FAIL meta length", k); }
  if (!t.meta.every((m) => /^https:\/\//.test(m.url))) { fail++; console.error("FAIL source url", k); }
}
console.log(fail ? `${fail} failure(s)` : "glosses ok");
process.exit(fail ? 1 : 0);
