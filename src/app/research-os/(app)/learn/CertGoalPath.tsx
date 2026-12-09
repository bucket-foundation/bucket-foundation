"use client";

import { useEffect, useState } from "react";
import { GOAL_EVENT, certFromGoal, readGoal } from "@/lib/academy/outcomes/goal";
import { LINK, Panel } from "@bucket-foundation/academy-shared/src/components/ui";

export interface PathStep {
  topic: string;
  domain: string;
  kind: "lesson" | "open-section" | "polingual";
  title: string;
  url: string;
  publisher?: string;
  licence?: string;
}

export interface CertPath {
  id: string;
  name: string;
  body: string;
  steps: PathStep[];
}

export default function CertGoalPath() {
  const [certId, setCertId] = useState<string | null>(null);
  const [path, setPath] = useState<CertPath | null>(null);
  const [failed, setFailed] = useState(false);

  useEffect(() => {
    const sync = () => {
      const g = readGoal();
      setCertId(g ? certFromGoal(g) : null);
    };
    sync();
    window.addEventListener(GOAL_EVENT, sync);
    return () => window.removeEventListener(GOAL_EVENT, sync);
  }, []);

  useEffect(() => {
    setPath(null);
    setFailed(false);
    if (!certId) return;
    let alive = true;
    fetch(`/academy/certifications/${certId}/path.json`)
      .then((r) => {
        if (!r.ok) throw new Error(String(r.status));
        return r.json() as Promise<CertPath>;
      })
      .then((p) => alive && setPath(p))
      .catch(() => alive && setFailed(true));
    return () => {
      alive = false;
    };
  }, [certId]);

  if (!certId) return null;
  if (failed)
    return (
      <Panel title="Certification path">
        This certification is no longer listed.{" "}
        <a className={LINK} href="/academy/certifications">
          Pick another certification
        </a>
      </Panel>
    );
  if (!path) return <Panel title="Certification path">Loading the study path.</Panel>;

  return <CertPathView path={path} />;
}

export function CertPathView({ path }: { path: CertPath }) {
  const lessons = path.steps.filter((s) => s.kind === "lesson").length;
  const open = path.steps.filter((s) => s.kind === "open-section").length;

  return (
    <Panel title={`Path to ${path.name}`} meta={`0 of ${lessons} lessons reviewed`}>
      <p className="text-[13px] text-[color:var(--basalt-2)]">
        Academy lessons for this certification are in review and open once a reviewer signs them off. Until then, study from the{" "}
        {open} open sections below.{" "}
        <a className={LINK} href={`/academy/certifications/${path.id}`}>
          Exam outline and coverage
        </a>
      </p>
      {path.steps.length === 0 ? (
        <p className="mt-3 text-[13px] text-[color:var(--basalt-3)]">No study path mapped for this certification yet.</p>
      ) : (
        <ol className="mt-3 grid list-decimal gap-2 pl-5 text-[13px]">
          {path.steps.map((s, k) => (
            <li key={k}>
              <span className="text-[12px] text-[color:var(--basalt-3)]">
                {s.domain} · {s.topic}
              </span>
              <span className="block">
                {s.kind === "lesson" ? (
                  <span className="text-[color:var(--basalt-2)]">{s.title}, lesson in review</span>
                ) : (
                  <>
                    <a className={LINK} href={s.url} target="_blank" rel="noopener noreferrer">
                      {s.title}
                    </a>
                    <span className="text-[12px] text-[color:var(--basalt-3)]">
                      {s.kind === "open-section" ? ` · ${s.publisher ?? "open source"}${s.licence ? `, ${s.licence}` : ""}` : " · Polingual"}
                    </span>
                  </>
                )}
              </span>
            </li>
          ))}
        </ol>
      )}
    </Panel>
  );
}
