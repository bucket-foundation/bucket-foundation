import type { Metadata } from "next";
import Link from "next/link";
import { redirect } from "next/navigation";
import { PageHeader, Panel } from "@bucket-foundation/academy-shared/src/components/ui";
import { certIds, certPage, precisionRange, type CertPage } from "@/lib/academy/certgraph/pages";
import { payLabel } from "@/lib/academy/outcomes/goal";
import type { Stage } from "@/lib/academy/certgraph/types";
import Credits from "../Credits";
import StartPath from "../StartPath";
import ShowAll from "../ShowAll";
import TopicList from "../TopicList";
import { jsonLdHtml } from "@/lib/seo/jsonld";
import lc from "@/components/academy/light.module.css";

export const dynamicParams = false;

const STUDY_CAP = 25;
const TOPIC_CAP = 8;
const DOMAIN_CAP = 15;

const BASE = "https://www.bucket.foundation";

const STAGE_LABEL: Record<Stage, string> = {
  k12: "K-12",
  vocational: "Vocational",
  undergrad: "Undergraduate",
  grad: "Graduate",
  professional: "Professional",
  language: "Language",
};

const KIND_LABEL: Record<CertPage["kind"], string> = {
  exam: "Exam",
  license: "License",
  certification: "Certification",
};

export function generateStaticParams() {
  return certIds().map((id) => ({ id }));
}

export function generateMetadata({ params }: { params: { id: string } }): Metadata {
  const c = certPage(params.id);
  if (!c) return {};
  const outline = c.outline ? `exam outline with ${c.outline.domains.length} domains, ` : "";
  return {
    title: `${c.name} · Certifications · bucket.foundation`,
    description: `${c.name} from ${c.body}: ${outline}${c.jobs.length} linked jobs and a study path through open lessons.`,
    alternates: { canonical: `/academy/certifications/${c.id}` },
  };
}

function jsonLd(c: CertPage) {
  return {
    "@context": "https://schema.org",
    "@type": "EducationalOccupationalCredential",
    name: c.name,
    url: `${BASE}/academy/certifications/${c.id}`,
    credentialCategory: KIND_LABEL[c.kind].toLowerCase(),
    educationalLevel: c.levels.map((l) => l.label).join(", "),
    recognizedBy: { "@type": "Organization", name: c.body, ...(c.bodyUrl ? { url: c.bodyUrl } : {}) },
    ...(c.jobs.length
      ? { occupationalCategory: c.jobs.map((j) => ({ "@type": "CategoryCode", codeValue: j.soc, name: j.title, inCodeSet: "O*NET-SOC" })) }
      : {}),
  };
}

function pct(n: number): string {
  return `${Math.round(n * 100)}%`;
}

export default function CertificationPage({ params }: { params: { id: string } }) {
  const c = certPage(params.id);
  if (!c) redirect("/academy/certifications");
  const precision = precisionRange();
  const outlineTopics = c.outline ? c.outline.domains.reduce((n, d) => n + d.topics.length, 0) : 0;
  const outlineTrimmed = !!c.outline && (c.outline.domains.length > DOMAIN_CAP || c.outline.domains.some((d) => d.topics.length > TOPIC_CAP));
  const lessons = c.studyPath.filter((s) => s.kind === "lesson").length;
  const open = c.studyPath.filter((s) => s.kind === "open-section").length;

  return (
    <main className="mx-auto max-w-4xl px-4 py-8 md:py-12">
      <script type="application/ld+json" dangerouslySetInnerHTML={{ __html: jsonLdHtml(jsonLd(c)) }} />
      <nav className="text-[12px]">
        <Link className={lc.a} href="/academy/certifications" prefetch={false}>
          Certifications
        </Link>
      </nav>
      <div className="mt-3">
        <PageHeader
          eyebrow={`${KIND_LABEL[c.kind]} · ${STAGE_LABEL[c.stage]}`}
          title={c.name}
          lede={
            <>
              Awarded by{" "}
              {c.bodyUrl ? (
                <a className={lc.a} href={c.bodyUrl}>
                  {c.body}
                </a>
              ) : (
                c.body
              )}
              .
            </>
          }
          actions={<StartPath certId={c.id} label={c.name} />}
        />
      </div>

      <dl className="mt-6 grid gap-x-6 gap-y-2 text-[14px] sm:grid-cols-[10rem_1fr]">
        <dt className="text-[color:var(--basalt-3)]">Level</dt>
        <dd>
          {c.levels.map((l) => `${l.label}, ${l.name}`).join("; ")}
          {c.stage === "language" && (
            <span className={lc.m}>
              {c.levelProvenance === "sourced" && c.levelSource ? (
                <>
                  CEFR levels from the{" "}
                  <a className={lc.a} href={c.levelSource}>
                    awarding body
                  </a>
                  .
                </>
              ) : c.levelProvenance === "unpublished" ? (
                "The awarding body publishes no CEFR mapping for this exam, so Bucket places it on no CEFR level."
              ) : (
                "CEFR level set by Bucket from the exam description."
              )}
            </span>
          )}
        </dd>
        {c.language && (
          <>
            <dt className="text-[color:var(--basalt-3)]">Language</dt>
            <dd>{c.language}</dd>
          </>
        )}
        <dt className="text-[color:var(--basalt-3)]">On the graph</dt>
        <dd>
          <Link className={lc.a} href={`/academy/graph?node=cert:${c.id}`} prefetch={false}>
            See where it sits among all certifications
          </Link>
        </dd>
      </dl>

      <div className="mt-8 grid gap-6">
        <Panel title="Jobs it leads to" meta={c.jobs.length ? `${c.jobs.length}` : undefined}>
          {c.jobs.length ? (
            <ul className="grid gap-2 text-[14px]">
              {c.jobs.map((j) => (
                <li key={j.id}>
                  <Link className={lc.a} href={`/academy/jobs/${j.id}`} prefetch={false}>
                    {j.title}
                  </Link>{" "}
                  <span className={lc.mi}>
                    SOC {j.soc},{" "}
                    <a className={lc.a} href={j.source}>
                      O*NET
                    </a>
                  </span>
                  {j.pay && (
                    <span className="block text-[12px] text-[color:var(--basalt-2)]">
                      <a className={lc.a} href={j.pay.source}>
                        {payLabel(j.pay)}
                      </a>
                    </span>
                  )}
                </li>
              ))}
            </ul>
          ) : (
            <p className="text-[14px] text-[color:var(--basalt-2)]">No job links mapped yet.</p>
          )}
        </Panel>

        <Panel
          title="Exam outline"
          meta={
            c.outline?.fetchedAt ? (
              <>
                {c.outline.sourceUrl ? (
                  <a className={lc.a} href={c.outline.sourceUrl}>
                    source
                  </a>
                ) : (
                  "source"
                )}
                , fetched {c.outline.fetchedAt}
              </>
            ) : undefined
          }
        >
          {c.outline ? (
            <>
              {!c.coverageHidden && (
                <p className="mb-3 text-[12px] text-[color:var(--basalt-3)]" aria-hidden>
                  ● Bucket covers the topic. ○ Not covered yet.
                </p>
              )}
              {c.outline.provenance === "framework-mapped" && (
                <p className="mb-3 text-[12px] text-[color:var(--basalt-3)]">
                  Topics come from the CEFR descriptors the exam is built on.
                </p>
              )}
              <ol className="grid gap-4">
                {c.outline.domains.slice(0, DOMAIN_CAP).map((d) => (
                  <li key={d.name}>
                    <div className="flex items-baseline justify-between gap-3">
                      <h3 className="text-[15px] font-semibold text-[color:var(--basalt)]">{d.name}</h3>
                      {d.weight && <span className="shrink-0 text-[12px] text-[color:var(--basalt-3)]">{d.weight} of the exam</span>}
                    </div>
                    <TopicList topics={d.topics.slice(0, TOPIC_CAP)} />
                    {d.topics.length > TOPIC_CAP && <span className={lc.m}>{`and ${d.topics.length - TOPIC_CAP} more topics`}</span>}
                  </li>
                ))}
              </ol>
              {outlineTrimmed && <ShowAll certId={c.id} what="outline" from={0} label={`Show the full outline, ${outlineTopics} topics in ${c.outline.domains.length} domains`} />}
            </>
          ) : (
            <p className="text-[14px] text-[color:var(--basalt-2)]">
              No published outline found.
              {c.bodyUrl && (
                <>
                  {" "}
                  Check the{" "}
                  <a className={lc.a} href={c.bodyUrl}>
                    awarding body
                  </a>{" "}
                  for the current exam content.
                </>
              )}
            </p>
          )}
        </Panel>

        {c.outline && c.coverage && (
          <Panel title="Coverage estimate" meta={`measured ${c.coverage.status}`}>
            <p className="text-[14px] text-[color:var(--basalt-2)]">
              Bucket matches {Math.round(c.coverage.topicPct)}% of the {c.coverage.topics} outline topics to an Academy lesson or an open
              section
              {c.coverage.weightPct !== null ? `, about ${Math.round(c.coverage.weightPct)}% of the exam by weight` : ""}. Matching is
              automatic. An independent reviewer found {pct(precision.low)} to {pct(precision.high)} of sampled matches right, so treat this as
              an estimate of where to study.
            </p>
            <ul className="mt-4 grid gap-1 text-[13px]">
              {c.outline.domains.slice(0, DOMAIN_CAP).map((d) => (
                <li key={d.name} className={lc.cv}>
                  <span>{d.name}</span>
                  <meter min={0} max={d.topics.length || 1} value={d.coveredCount} className={lc.bar} />
                  <span className={lc.mi}>
                    {d.coveredCount}/{d.topics.length}
                  </span>
                </li>
              ))}
            </ul>
          </Panel>
        )}

        {c.studyPath.length > 0 && (
          <Panel title={c.coverageHidden ? "Sources matched to this outline" : "Study path"} meta={c.coverageHidden ? "Matched automatically; check each source" : `${lessons} lessons, ${open} open sections`}>
            <ol className="grid list-decimal gap-3 pl-5 text-[14px]">
              {c.studyPath.slice(0, STUDY_CAP).map((s, k) => (
                <li key={k}>
                  <span className={lc.mi}>
                    {s.domain} · {s.topic}
                  </span>
                  <span className="block">
                    <a className={lc.a} href={s.url}>
                      {s.title}
                    </a>
                    <span className={lc.mi}>
                      {s.kind === "lesson" && " · Academy lesson"}
                      {s.kind === "polingual" && " · Polingual"}
                      {s.kind === "open-section" && ` · ${s.publisher ?? "open source"}${s.licence ? `, ${s.licence}` : ""}`}
                    </span>
                  </span>
                  {s.foundation && (
                    <span className={lc.m}>
                      Foundation:{" "}
                      <Link className={lc.a} href={s.foundation.url} prefetch={false} title={s.foundation.reason}>
                        {s.foundation.name}
                      </Link>
                      {s.foundation.work ? `, ${s.foundation.work}` : ""}
                    </span>
                  )}
                </li>
              ))}
            </ol>
            {c.studyPath.length > STUDY_CAP && (
              <ShowAll certId={c.id} what="steps" from={STUDY_CAP} label={`Show the other ${c.studyPath.length - STUDY_CAP} steps`} />
            )}
          </Panel>
        )}
      </div>

      {c.foundations.length > 0 && (
        <div className="mt-6">
          <Panel title="Foundations behind this">
            <ul className="grid gap-4 text-[14px] sm:grid-cols-2">
              {c.foundations.map((b) => (
                <li key={b.slug}>
                  <Link className={`${lc.a} font-semibold`} href={b.url} prefetch={false}>
                    Canon: {b.name}
                  </Link>
                  <ul className="mt-1 grid gap-0.5 text-[13px] text-[color:var(--basalt-2)]">
                    {b.figures.map((f) => (
                      <li key={f.url}>
                        <Link className={lc.a} href={f.url} prefetch={false} title={f.reason}>
                          {f.name}
                        </Link>
                        {f.work ? <span className="text-[color:var(--basalt-3)]">, {f.work}</span> : null}
                        {f.reason ? <span className={lc.m}>{f.reason}</span> : null}
                      </li>
                    ))}
                  </ul>
                </li>
              ))}
            </ul>
          </Panel>
        </div>
      )}

      <Credits body={c.body} polingual={c.usesPolingual || c.stage === "language"} licences={c.licences} />
    </main>
  );
}
