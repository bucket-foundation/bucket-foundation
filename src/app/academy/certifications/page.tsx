import type { Metadata } from "next";
import Link from "next/link";
import { PageHeader } from "@bucket-foundation/academy-shared/src/components/ui";
import { certSummaries } from "@/lib/academy/certgraph/pages";
import type { Stage } from "@/lib/academy/certgraph/types";
import Credits from "./Credits";
import lc from "@/components/academy/light.module.css";

export const metadata: Metadata = {
  title: "Certifications · bucket.foundation",
  description: "Every certification Bucket maps, with its exam outline, the jobs it leads to and the lessons that cover it.",
  alternates: { canonical: "/academy/certifications" },
};

const STAGE_ORDER: [Stage, string][] = [
  ["k12", "K-12"],
  ["vocational", "Vocational"],
  ["undergrad", "Undergraduate"],
  ["grad", "Graduate"],
  ["professional", "Professional"],
  ["language", "Language"],
];

export default function CertificationsIndex() {
  const all = certSummaries();
  const withOutline = all.filter((c) => c.hasOutline).length;
  return (
    <main className="mx-auto max-w-5xl px-4 py-8 md:py-12">
      <PageHeader
        eyebrow="Academy"
        title="Certifications"
        lede={
          <>
            {all.length.toLocaleString()} certifications, {withOutline} with a published exam outline. Each page lists the jobs a
            certification leads to and the Academy lessons and open sections that cover its outline. See them all on the{" "}
            <Link className={lc.a} href="/academy/graph" prefetch={false}>
              certification graph
            </Link>
            .
          </>
        }
      />
      <nav aria-label="Stages" className="mt-6 flex flex-wrap gap-x-4 gap-y-2 text-[13px]">
        {STAGE_ORDER.map(([st, label]) => (
          <a key={st} className={lc.a} href={`#${st}`}>
            {label}
          </a>
        ))}
      </nav>
      {STAGE_ORDER.map(([st, label]) => {
        const rows = all.filter((c) => c.stage === st);
        if (!rows.length) return null;
        return (
          <section key={st} id={st} className="mt-10">
            <h2 className="small-caps text-[12px] tracking-[0.18em] text-[color:var(--aegean-deep)]">
              {label} · {rows.length}
            </h2>
            <ul className="mt-3 grid gap-x-6 gap-y-1 text-[14px] sm:grid-cols-2">
              {rows.map((c) => (
                <li key={c.id} className="flex min-w-0 items-baseline justify-between gap-3 border-b border-[color:var(--hairline)] py-1.5">
                  <Link className={`${lc.a} min-w-0 truncate`} href={`/academy/certifications/${c.id}`} prefetch={false}>
                    {c.name}
                  </Link>
                  <span className="shrink-0 text-[11px] text-[color:var(--basalt-3)]">
                    {c.level}
                    {c.hasOutline ? " · outline" : ""}
                  </span>
                </li>
              ))}
            </ul>
          </section>
        );
      })}
      <Credits polingual />
    </main>
  );
}
