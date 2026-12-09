import type { Metadata } from "next";
import Link from "next/link";
import { notFound } from "next/navigation";
import { PageHeader, Panel } from "@bucket-foundation/academy-shared/src/components/ui";
import { LevelLadder, LinkList, SourcesFooter } from "@/components/academy/OccupationParts";
import { fieldHref, jobIds, jobPage } from "@/lib/academy/certgraph/occupations";
import { payLabel } from "@/lib/academy/outcomes/goal";
import { jsonLdHtml } from "@/lib/seo/jsonld";
import { jobJsonLd } from "@/lib/academy/certgraph/occupation-jsonld";
import lc from "@/components/academy/light.module.css";

export const dynamicParams = false;


export function generateStaticParams() {
  return jobIds().map((soc) => ({ soc }));
}

export function generateMetadata({ params }: { params: { soc: string } }): Metadata {
  const j = jobPage(params.soc);
  if (!j) return {};
  return {
    title: `${j.title} · Jobs · bucket.foundation`,
    description: `${j.title}, O*NET-SOC ${j.id}: ${j.certs.total} certifications and ${j.fields.total} fields of study that lead to it, with the education level it asks for.`,
    alternates: { canonical: `/academy/jobs/${j.id}` },
  };
}

export default function JobPageView({ params }: { params: { soc: string } }) {
  const j = jobPage(params.soc);
  if (!j) notFound();
  return (
    <main className="mx-auto max-w-4xl px-4 py-8 md:py-12">
      <script type="application/ld+json" dangerouslySetInnerHTML={{ __html: jsonLdHtml(jobJsonLd(j)) }} />
      <nav className="flex gap-4 text-[12px]">
        <Link className={lc.a} href="/academy/certifications" prefetch={false}>
          Certifications
        </Link>
        <Link className={lc.a} href={`/academy/graph?node=job:${j.id}`} prefetch={false}>
          On the graph
        </Link>
      </nav>
      <div className="mt-3">
        <PageHeader
          eyebrow={`Job · O*NET-SOC ${j.id}`}
          title={j.title}
          lede={
            <>
              Profile from{" "}
              <a className={lc.a} href={j.source}>
                O*NET OnLine
              </a>
              {j.jobZone !== null ? `, job zone ${j.jobZone} of 5` : ""}.
            </>
          }
        />
      </div>
      <dl className="mt-6 grid gap-x-6 gap-y-2 text-[14px] sm:grid-cols-[10rem_1fr]">
        <dt className="text-[color:var(--basalt-3)]">Education</dt>
        <dd>{j.level ? `${j.level.label}, ${j.level.name}` : "No level mapped"}</dd>
        <dt className="text-[color:var(--basalt-3)]">Pay</dt>
        <dd>
          {j.pay ? (
            <a className={lc.a} href={j.pay.source}>
              {payLabel(j.pay)}
            </a>
          ) : (
            "No sourced pay figure yet"
          )}
        </dd>
        <dt className="text-[color:var(--basalt-3)]">Licences</dt>
        <dd>
          <a className={lc.a} href={j.licenseFinder}>
            CareerOneStop License Finder
          </a>
        </dd>
      </dl>
      <div className="mt-8 grid gap-6">
        <LinkList title="Certifications that lead here" list={j.certs} moreHref={`/academy/graph?node=job:${j.id}`} href={(id) => `/academy/certifications/${id}`} empty="No certification linked yet." />
        <LinkList title="Fields of study that lead here" list={j.fields} moreHref={`/academy/graph?node=job:${j.id}`} href={(id) => fieldHref(id) ?? `/academy/graph?node=field:${id}`} empty="No field of study linked yet." />
        <LevelLadder rungs={j.ladder} caption={j.level ? `The ISCED rungs up to ${j.level.label}, the education level O*NET reports for this job.` : "O*NET reports no education level for this job."} />
        {j.esco.length > 0 && (
          <Panel title="ESCO occupations">
            <ul className="grid gap-1 text-[13px]">
              {j.esco.map((e) => (
                <li key={e.url}>
                  <a className={lc.a} href={e.url}>
                    {e.url.split("/").pop()}
                  </a>{" "}
                  <span className="text-[color:var(--basalt-3)]">{e.match}</span>
                </li>
              ))}
            </ul>
          </Panel>
        )}
      </div>
      <SourcesFooter />
    </main>
  );
}
