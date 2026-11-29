import Link from "next/link";
import rungs from "@/lib/academy/certgraph/cert-rungs.json";

const LINK = "text-[color:var(--aegean-deep)] underline decoration-[color:var(--gold)] underline-offset-4 hover:text-[color:var(--basalt)]";

const GROUPS: { key: "L1" | "L2"; title: string; lede: string }[] = [
  { key: "L1", title: "L1 certifications", lede: "School and vocational exams up to ISCED 4." },
  { key: "L2", title: "L2 certifications", lede: "Degree-level and professional exams from ISCED 5." },
];

export default function CertRungs() {
  return (
    <section aria-labelledby="cert-rungs" className="mt-12">
      <h2 id="cert-rungs" className="small-caps text-[11px] tracking-[0.18em] text-[color:var(--aegean-deep)]">
        Certification rungs
      </h2>
      <p className="mt-2 text-[14px] leading-[1.7] text-[color:var(--basalt-2)]">
        Exams whose published outline Bucket maps to lessons and open sections.{" "}
        {rungs.numbersShown ? "The percentage is an estimate of outline topics matched. " : "Sources are matched automatically; check each source. "}
        <Link className={LINK} href="/academy/certifications" prefetch={false}>
          All certifications
        </Link>
      </p>
      <div className="mt-4 grid gap-6 md:grid-cols-2">
        {GROUPS.map((g) => (
          <div key={g.key}>
            <h3 className="text-[15px] font-semibold text-[color:var(--basalt)]">{g.title}</h3>
            <p className="text-[12px] text-[color:var(--basalt-3)]">{g.lede}</p>
            <ul className="mt-2 grid gap-1 text-[14px]">
              {rungs[g.key].map((r) => (
                <li key={r.id} className="flex items-baseline justify-between gap-3 border-b border-[color:var(--hairline)] py-1">
                  <Link className={`${LINK} min-w-0 truncate`} href={`/academy/certifications/${r.id}`} prefetch={false}>
                    {r.name}
                  </Link>
                  <span className="shrink-0 text-[12px] text-[color:var(--basalt-3)]">
                    {r.level}
                    {r.topicPct !== null ? ` · about ${r.topicPct}%` : ""}
                  </span>
                </li>
              ))}
            </ul>
          </div>
        ))}
      </div>
    </section>
  );
}
