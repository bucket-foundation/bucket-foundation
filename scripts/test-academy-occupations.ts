import "./lib/css-stub";
import { readFileSync } from "node:fs";
import { join } from "node:path";
import { CERT_GRAPH } from "../src/lib/academy/certgraph";
import * as React from "react";
import { renderToStaticMarkup } from "react-dom/server";
import { FIELD_LIST_CAP, LIST_CAP, fieldHref, fieldPageId, fieldIds, fieldPage, indexableFieldIds, jobIds, jobPage } from "../src/lib/academy/certgraph/occupations";
import JobView from "../src/app/academy/jobs/[soc]/page";
import { fieldJsonLd as fieldLd, jobJsonLd as jobLd } from "../src/lib/academy/certgraph/occupation-jsonld";
import FieldView from "../src/app/academy/fields/[cip]/page";
import { jsonLdHtml } from "../src/lib/seo/jsonld";

let failures = 0;
function check(cond: boolean, msg: string) {
  if (!cond) {
    failures++;
    console.error("FAIL", msg);
  }
}

const jobs = jobIds();
check(jobs.length === CERT_GRAPH.jobs.length && new Set(jobs).size === jobs.length, "one page per job, unique ids");
check(jobs.every((id) => /^\d{2}-\d{4}\.\d{2}$/.test(id) && jobPage(id) !== null), "every job id is an O*NET-SOC code with a page");
check(jobPage("99-9999.99") === null, "unknown job returns null");

const fields = fieldIds();
check(fields.length > 0 && fields.every((id) => fieldPage(id)!.jobs.total > 0), "every field page links at least one job");
check(CERT_GRAPH.fields.filter((f) => !fields.includes(f.id)).every((f) => fieldPage(f.id) === null), "fields with no job get no page");
check(fields.every((id) => /^\d{2}\.\d{2}$/.test(id)), "field pages exist at the 4-digit CIP level only");
check(fieldPage("14.1901") === null && fieldPage("14") === null, "6-digit and 2-digit CIPs get no page");
check(fieldHref("14.1901") === "/academy/fields/14.19#cip-14.1901" && fieldHref("14.19") === "/academy/fields/14.19", "6-digit CIPs link into their 4-digit page");

const mech = jobPage("17-2141.00")!;
check(mech.title === "Mechanical Engineers", "Mechanical Engineers resolves");
check(mech.certs.rows.some((c) => c.id === "ncees-fe-mechanical"), "FE Mechanical leads to Mechanical Engineers");
check(mech.fields.rows.length > 0 && mech.fields.rows.every((f) => fieldPage(fieldPageId(f.id)!) !== null), "job field links resolve to field pages");
check(mech.ladder.length === 9 && mech.ladder.filter((r) => r.reached).length === Number(mech.level!.id.slice(6)) + 1, "ladder reaches the job's ISCED level");

const ag = fieldPage("14.19")!;
check(ag.programs.some((p) => p.id === "14.1901" && p.topJobs.some((j) => j.id === "17-2141.00")), "14.19 lists program 14.1901 with Mechanical Engineers");
check(ag.family?.id === "14", "4-digit page names its family");
check(ag.jobs.rows.every((j) => jobPage(j.id) !== null), "field job links resolve");
check(ag.ladder.some((r) => r.reached), "field ladder reaches its top award");

const all = [...jobs.map((id) => jobPage(id)!), ...fields.map((id) => fieldPage(id)!)];
check(all.every((p) => ("jobs" in p ? p.jobs.rows.length : 0) <= LIST_CAP && p.certs.rows.length <= LIST_CAP), "every list is capped");
check(fields.every((id) => fieldPage(id)!.jobs.rows.length <= FIELD_LIST_CAP && fieldPage(id)!.certs.rows.length <= FIELD_LIST_CAP), "field lists use the tighter cap");
const family = [...fields].map((id) => fieldPage(id)!).sort((a, b) => b.jobs.total - a.jobs.total)[0];
check(family.jobs.total > FIELD_LIST_CAP && family.jobs.rows.length === FIELD_LIST_CAP, "a large field caps its job list");
const thin = fields.filter((id) => fieldPage(id)!.jobs.total < 2);
check(thin.length > 0 && thin.every((id) => !fieldPage(id)!.indexable && !indexableFieldIds().includes(id)), "fields with one job are noindex and out of the sitemap");

(globalThis as { React?: typeof React }).React = React;
function lds(html: string): unknown[] {
  return Array.from(html.matchAll(/<script type="application\/ld\+json">([\s\S]*?)<\/script>/g)).flatMap((m) => JSON.parse(m[1]));
}
const jobHtml = renderToStaticMarkup(JobView({ params: { soc: "17-2141.00" } }) as React.ReactElement);
const jobData = lds(jobHtml) as { "@type": string; occupationalCategory?: { "@type": string; inCodeSet: { "@type": string } }; itemListElement?: unknown[] }[];
const occ = jobData.find((d) => d["@type"] === "Occupation");
check(!!occ && occ.occupationalCategory?.["@type"] === "CategoryCode" && occ.occupationalCategory.inCodeSet["@type"] === "CategoryCodeSet", "job JSON-LD carries a CategoryCode in a code set");
check(jobData.filter((d) => d["@type"] === "ItemList").every((d) => (d.itemListElement?.length ?? 0) > 0), "job page emits no empty ItemList");
check(jobHtml.includes("O*NET is a trademark of USDOL/ETA") && jobHtml.includes("Modified by Bucket: selected and linked"), "job page carries the O*NET credit and change notice");
const fieldHtml = renderToStaticMarkup(FieldView({ params: { cip: "14.19" } }) as React.ReactElement);
check(fieldHtml.includes('id="cip-14.1901"'), "program rows carry anchors");
const fieldData = lds(fieldHtml) as { "@type": string; itemListElement: unknown[] }[];
check(fieldData.length > 0 && fieldData.every((d) => d["@type"] === "ItemList" && d.itemListElement.length > 0), "field page emits non-empty ItemLists");
const noCerts = jobs.map((id) => jobPage(id)!).find((p) => p.certs.total === 0)!;
check(!jobLd(noCerts).some((d) => (d as { "@type": string })["@type"] === "ItemList"), "a job with no certs emits no ItemList");
check(fields.map((id) => fieldPage(id)!).filter((p) => p.certs.total === 0).every((p) => fieldLd(p).length === 1), "a field with no certs emits one ItemList");

const evil = { name: "</script><script>alert(1)</script> & \u2028" };
const html = jsonLdHtml(evil);
check(!html.includes("</script") && !html.includes("<") && !html.includes("&") && !html.includes("\u2028"), "JSON-LD escapes markup characters");
check(JSON.parse(html).name === evil.name, "escaped JSON-LD parses back to the same value");

const pages = ["src/app/academy/certifications/[id]/page.tsx", "src/app/academy/jobs/[soc]/page.tsx", "src/app/academy/fields/[cip]/page.tsx"];
for (const p of pages) {
  const src = readFileSync(join(__dirname, "..", p), "utf8");
  check(src.includes("jsonLdHtml(") && !src.includes("__html: JSON.stringify"), `${p} escapes its JSON-LD`);
  const stale = p.includes("certifications") && src.includes("dynamicParams = true") && src.includes('redirect("/academy/certifications")');
  check((src.includes("dynamicParams = false") || stale) && src.includes("generateStaticParams"), `${p} prerenders every page and handles unknown ids`);
}
const sitemap = readFileSync(join(__dirname, "../src/app/sitemap.ts"), "utf8");
check(sitemap.includes("/academy/jobs/") && sitemap.includes("/academy/fields/"), "sitemap lists job and field pages");
const config = readFileSync(join(__dirname, "../next.config.mjs"), "utf8");
check(/\/academy\/jobs\/:path\*"[\s\S]{0,120}s-maxage=31536000/.test(config) && /\/academy\/fields\/:path\*"[\s\S]{0,120}s-maxage=31536000/.test(config), "job and field pages cache a year");

if (failures) {
  console.error(`${failures} occupation page check(s) failed`);
  process.exit(1);
}
console.log(`occupation pages: ok, ${jobs.length} jobs, ${fields.length} fields`);
