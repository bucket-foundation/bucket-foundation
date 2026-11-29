import { readFileSync, readdirSync } from "node:fs";
import { gunzipSync } from "node:zlib";

const root = new URL("../data/opensources/", import.meta.url);
const usableLicences = new Set(["CC-BY", "CC-BY-SA", "CC0", "PD-USGov", "PD"]);
const rowKeys = ["sourceId", "work", "publisher", "licence", "licenceUrl", "sectionTitle", "sectionPath", "url", "language", "subjects", "usable"];
const sources = JSON.parse(readFileSync(new URL("sources.json", root), "utf8"));
const indexDir = new URL("index/", root);
const rows = readdirSync(indexDir).filter((f) => f.endsWith(".jsonl.gz")).flatMap((f) => gunzipSync(readFileSync(new URL(f, indexDir))).toString("utf8").trim().split("\n").map((l) => JSON.parse(l)));
const knownLicences = new Set([...usableLicences, "CC-BY-NC", "CC-BY-NC-SA", "CC-BY-ND", "CC-BY-NC-ND", "GFDL", "GPL"]);
const restriction = (l) => (!knownLicences.has(l) ? 100 : (usableLicences.has(l) ? 0 : 10) + ["NC", "ND", "SA"].filter((p) => l.split("-").includes(p)).length);
const stricter = (a, b) => (restriction(a) >= restriction(b) ? a : b);
for (const [a, b, want] of [["CC-BY", "CC-BY-NC-SA", "CC-BY-NC-SA"], ["CC-BY-NC-SA", "CC-BY", "CC-BY-NC-SA"], ["CC-BY", "CC-BY-SA", "CC-BY-SA"], ["CC-BY", "unclear", "unclear"]]) {
  if (stricter(a, b) !== want) { console.error("FAIL stricter", a, b); process.exitCode = 1; }
}
let fail = 0;
const bad = (msg, x) => { if (fail++ < 20) console.error("FAIL", msg, JSON.stringify(x).slice(0, 200)); };
const ids = new Map();
for (const s of sources) {
  if (!s.sourceId || !s.work || !s.licence || !/^https:\/\//.test(s.licenceEvidenceUrl || "")) bad("source fields", s);
  if (s.usable !== usableLicences.has(s.licence)) bad("source usable flag", s);
  if (!s.usable && !s.excludedReason) bad("excluded source without reason", s);
  if (s.family === "openstax" && (!s.archiveLicence || !s.cmsLicence || s.licence !== stricter(s.archiveLicence, s.cmsLicence))) bad("openstax licence is not the stricter of archive and CMS", s);
  ids.set(s.sourceId, s);
}
for (const r of rows) {
  for (const k of rowKeys) if (!(k in r)) bad(`row missing ${k}`, r);
  if (!r.licence || !/^https?:\/\//.test(r.url || "")) bad("row licence or url", r);
  if (r.usable && !usableLicences.has(r.licence)) bad("excluded licence marked usable", r);
  if (r.usable && !/^https?:\/\//.test(r.licenceUrl)) bad("usable row without licence url", r);
  if (!Array.isArray(r.subjects) || typeof r.language !== "string" || !r.language) bad("subjects or language", r);
  const s = ids.get(r.sourceId);
  if (!s) bad("row without source", r);
  else if (r.sourceId.startsWith("libretexts:") && !r.licenceCheckedOnPage) {
    if (r.usable) bad("LibreTexts row usable without a page licence check", r);
  } else if (!r.licenceCheckedOnPage && (s.licence !== r.licence || s.usable !== r.usable)) bad("row disagrees with source", r);
  if (r.licenceCheckedOnPage && !/^\d{4}-\d{2}-\d{2}$/.test(r.licenceCheckedOnPage)) bad("page licence check date", r);
  if (r.licencePage && (r.licence !== r.licencePage || r.usable !== usableLicences.has(r.licencePage))) bad("row disagrees with its page licence", r);
}
if (rows.length < 1000) bad("too few rows", rows.length);
console.log(fail ? `${fail} failure(s)` : `opensources index ok: ${sources.length} works, ${rows.length} sections`);
process.exit(fail || process.exitCode ? 1 : 0);
