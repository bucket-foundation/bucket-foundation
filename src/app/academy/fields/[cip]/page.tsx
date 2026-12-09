import type { Metadata } from "next";
import Link from "next/link";
import { notFound } from "next/navigation";
import { PageHeader, Panel } from "@bucket-foundation/academy-shared/src/components/ui";
import { LevelLadder, LinkList, SourcesFooter } from "@/components/academy/OccupationParts";
import { fieldIds, fieldPage } from "@/lib/academy/certgraph/occupations";
import { payLabel } from "@/lib/academy/outcomes/goal";
import { jsonLdHtml } from "@/lib/seo/jsonld";
import { fieldJsonLd } from "@/lib/academy/certgraph/occupation-jsonld";
import lc from "@/components/academy/light.module.css";

export const dynamicParams = false;

const PROGRAM_JOB_ROWS = 8;


export function generateStaticParams() {
  return fieldIds().map((cip) => ({ cip }));
}

export function generateMetadata({ params }: { params: { cip: string } }): Metadata {
  const f = fieldPage(params.cip);
  if (!f) return {};
  return {
    title: `${f.title} · Fields of study · bucket.foundation`,
    description: `${f.title}, CIP ${f.id}: ${f.jobs.total} jobs it leads to and ${f.certs.total} certifications on the way.`,
    alternates: { canonical: `/academy/fields/${f.id}` },
    ...(f.indexable ? {} : { robots: { index: false, follow: true } }),
  };
}

export default function FieldPageView({ params }: { params: { cip: string } }) {
  const f = fieldPage(params.cip);
  if (!f) notFound();
  const paid = f.jobs.rows.filter((j) => j.pay);
  return (
    <main className="mx-auto max-w-4xl px-4 py-8 md:py-12">
      <script type="application/ld+json" dangerouslySetInnerHTML={{ __html: jsonLdHtml(fieldJsonLd(f)) }} />
      <nav className="flex gap-4 text-[12px]">
        <Link className={lc.a} href="/academy/certifications" prefetch={false}>
          Certifications
        </Link>
        <Link className={lc.a} href={`/academy/graph?node=field:${f.id}`} prefetch={false}>
          On the graph
        </Link>
        {f.family && <span className="text-[color:var(--basalt-3)]">{f.family.label}</span>}
      </nav>
      <div className="mt-3">
        <PageHeader
          eyebrow={`Field of study · CIP ${f.id}`}
          title={f.title}
          lede={
            <>
              Classification from the{" "}
              <a className={lc.a} href={f.source}>
                CIP 2020 taxonomy
              </a>
              .
            </>
          }
        />
      </div>
      <dl className="mt-6 grid gap-x-6 gap-y-2 text-[14px] sm:grid-cols-[10rem_1fr]">
        <dt className="text-[color:var(--basalt-3)]">Awards</dt>
        <dd>{f.levels.length ? f.levels.map((l) => `${l.label}, ${l.name}`).join("; ") : "No IPEDS award levels on record"}</dd>
      </dl>
      <div className="mt-8 grid gap-6">
        {f.programs.length > 0 && (
          <Panel title="Programs" meta={String(f.programs.length)}>
            <ul className="grid gap-3 text-[14px]">
              {f.programs.slice(0, PROGRAM_JOB_ROWS).map((p, idx) => (
                <li key={p.id} id={`cip-${p.id}`} className={lc.p}>
                  <span className={lc.pt}>{p.title}</span>{" "}
                  <span className={lc.m}>
                    CIP {p.id} · {p.jobCount} {p.jobCount === 1 ? "job" : "jobs"}
                  </span>
                  {idx < PROGRAM_JOB_ROWS && p.topJobs.length > 0 && (
                    <span className={lc.pj}>
                      {p.topJobs.map((j, k) => (
                        <span key={j.id}>
                          {k > 0 && ", "}
                          <Link className={lc.a} href={`/academy/jobs/${j.id}`} prefetch={false}>
                            {j.label}
                          </Link>
                        </span>
                      ))}
                    </span>
                  )}
                </li>
              ))}
            </ul>
            {f.programs.length > PROGRAM_JOB_ROWS && (
              <p className={lc.pl}>
                {f.programs.slice(PROGRAM_JOB_ROWS).map((p, k) => (
                  <span key={p.id} id={`cip-${p.id}`}>
                    {k > 0 && "; "}
                    {p.title} {p.id}
                  </span>
                ))}
              </p>
            )}
          </Panel>
        )}
        <LinkList title="Jobs it leads to" list={f.jobs} moreHref={`/academy/graph?node=field:${f.id}`} href={(id) => `/academy/jobs/${id}`} empty="No job linked." />
        {paid.length > 0 && (
          <Panel title="Sourced pay">
            <ul className="grid gap-1 text-[13px]">
              {paid.map((j) => (
                <li key={j.id}>
                  {j.label}:{" "}
                  <a className={lc.a} href={j.pay!.source}>
                    {payLabel(j.pay!)}
                  </a>
                </li>
              ))}
            </ul>
          </Panel>
        )}
        <LevelLadder
          rungs={f.ladder}
          caption={f.levels.length ? "The ISCED rungs up to the highest award IPEDS records for this field." : "IPEDS records no award level for this field."}
        />
        <LinkList title="Certifications on the way" list={f.certs} moreHref={`/academy/graph?node=field:${f.id}`} href={(id) => `/academy/certifications/${id}`} empty="No certification linked through these jobs yet." />
      </div>
      <SourcesFooter />
    </main>
  );
}
