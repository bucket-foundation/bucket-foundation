"use client";

import { useState } from "react";
import lc from "@/components/academy/light.module.css";
import TopicList, { type TopicMark } from "./TopicList";

interface Step {
  topic: string;
  domain: string;
  kind: string;
  title: string;
  url: string;
  publisher?: string;
  licence?: string;
}

interface PathData {
  steps: Step[];
  outline: { name: string; weight: string | null; topics: TopicMark[] }[] | null;
}

export default function ShowAll({ certId, what, from, label }: { certId: string; what: "steps" | "outline"; from: number; label: string }) {
  const [data, setData] = useState<PathData | null>(null);
  const [state, setState] = useState<"idle" | "loading" | "failed">("idle");

  if (!data)
    return (
      <p className="mt-3 text-[13px]">
        <button
          type="button"
          className={lc.a}
          disabled={state === "loading"}
          onClick={() => {
            setState("loading");
            fetch(`/academy/certifications/${certId}/path.json`)
              .then((r) => (r.ok ? (r.json() as Promise<PathData>) : Promise.reject(new Error(String(r.status)))))
              .then(setData)
              .catch(() => setState("failed"));
          }}
        >
          {state === "loading" ? "Loading" : label}
        </button>
        {state === "failed" && <span className={lc.mi}> The full list did not load.</span>}
      </p>
    );

  if (what === "steps")
    return (
      <ol start={from + 1} className="mt-3 grid list-decimal gap-3 pl-5 text-[14px]">
        {data.steps.slice(from).map((s, k) => (
          <li key={k}>
            <span className={lc.mi}>
              {s.domain} · {s.topic}
            </span>
            <span className="block">
              <a className={lc.a} href={s.url}>
                {s.title}
              </a>
              <span className={lc.mi}>
                {s.kind === "lesson" ? " · Academy lesson" : s.kind === "polingual" ? " · Polingual" : ` · ${s.publisher ?? "open source"}${s.licence ? `, ${s.licence}` : ""}`}
              </span>
            </span>
          </li>
        ))}
      </ol>
    );

  return (
    <div className="mt-4 grid gap-4" aria-label="Full exam outline">
      {(data.outline ?? []).map((d) => (
        <section key={d.name}>
          <h3 className="text-[15px] font-semibold text-[color:var(--basalt)]">
            {d.name}
            {d.weight && <span className={lc.mi}> · {d.weight} of the exam</span>}
          </h3>
          <TopicList topics={d.topics} />
        </section>
      ))}
    </div>
  );
}
