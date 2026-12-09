import Link from "next/link";
import { Panel } from "@bucket-foundation/academy-shared/src/components/ui";
import type { Capped, LadderRung, LinkRow } from "@/lib/academy/certgraph/occupations";
import { sourceAttribution } from "@/lib/academy/certgraph/occupations";
import lc from "@/components/academy/light.module.css";

export function LinkList({
  title,
  list,
  href,
  empty,
  moreHref,
}: {
  title: string;
  list: Capped<LinkRow>;
  href: (id: string) => string;
  empty: string;
  moreHref: string;
}) {
  const rows = list.rows;
  return (
    <Panel title={title} meta={list.total ? String(list.total) : undefined}>
      {rows.length ? (
        <ul className={lc.g}>
          {rows.map((r) => (
            <li key={r.id} className={lc.r}>
              <Link className={lc.a} href={href(r.id)} prefetch={false}>
                {r.label}
              </Link>
              {r.meta && <span className={lc.m}>{r.meta}</span>}
            </li>
          ))}
        </ul>
      ) : (
        <p className="text-[14px] text-[color:var(--basalt-2)]">{empty}</p>
      )}
      {list.total > rows.length && (
        <p className="mt-3 text-[13px] text-[color:var(--basalt-2)]">
          Showing {rows.length} of {list.total}, ranked by how directly they connect.{" "}
          <Link className={lc.a} href={moreHref} prefetch={false}>
            See all {list.total} on the graph
          </Link>
        </p>
      )}
    </Panel>
  );
}

export function LevelLadder({ rungs, caption }: { rungs: LadderRung[]; caption: string }) {
  const top = rungs.filter((r) => r.reached).pop();
  return (
    <Panel title="Level ladder">
      <p className="text-[13px] text-[color:var(--basalt-2)]">{caption}</p>
      <ol aria-label={top ? `ISCED 0 to ${top.label.split(" ")[1]}` : "ISCED ladder"} className={lc.l}>
        {rungs.map((r) => (
          <li key={r.id} title={r.name} className={r.reached ? lc.on : lc.off}>
            {r.label.split(" ")[1]}
          </li>
        ))}
      </ol>
      {top && <p className={lc.m}>Top rung: {top.label}, {top.name}</p>}
    </Panel>
  );
}

export function SourcesFooter() {
  const onet = sourceAttribution("onet");
  const cip = sourceAttribution("cip");
  const esco = sourceAttribution("esco");
  return (
    <footer className="mt-10 grid gap-2 border-t border-[color:var(--hairline)] pt-4 text-[12px] leading-[1.7] text-[color:var(--basalt-3)]">
      <p>
        {onet.text}{" "}
        <a className={lc.a} href={onet.licenseUrl ?? "https://www.onetcenter.org/license_db.html"}>
          O*NET licence
        </a>
        ,{" "}
        <a className={lc.a} href="https://creativecommons.org/licenses/by/4.0/">
          CC BY 4.0
        </a>
        . Modified by Bucket: selected and linked to certifications and fields of study.
      </p>
      <p>
        {cip.text}{" "}
        {esco.text}{" "}
        <a className={lc.a} href="https://uis.unesco.org/en/topic/international-standard-classification-education-isced">
          ISCED
        </a>{" "}
        levels from UNESCO. Links between jobs, fields and certifications mix sourced crosswalks with Bucket judgments.
      </p>
    </footer>
  );
}
