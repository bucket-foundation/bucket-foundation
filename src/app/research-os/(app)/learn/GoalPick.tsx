"use client";

import { useEffect, useState } from "react";
import { goalLadder, goalOptions, readGoal, readGoalLabel, writeGoal } from "@/lib/academy/outcomes/goal";
import { Panel } from "@bucket-foundation/academy-shared/src/components/ui";

export default function GoalPick() {
  const [goal, setGoal] = useState<string | null>(null);
  const [label, setLabel] = useState<string | null>(null);

  useEffect(() => {
    setGoal(readGoal());
    setLabel(readGoalLabel());
  }, []);

  function choose(id: string) {
    const next = id || null;
    const keep = next === goal ? label ?? undefined : undefined;
    writeGoal(next, keep);
    setGoal(next);
    setLabel(keep ?? null);
  }

  const OPTIONS = goalOptions(goal ? { id: goal, label } : undefined);
  const ladder = goal ? goalLadder(goal, label) : [];

  return (
    <Panel title="What is this for?" meta={goal ? "goal set" : "pick one"}>
      <select
        aria-label="Learning goal"
        value={goal ?? ""}
        onChange={(e) => choose(e.target.value)}
        className="w-full border border-[color:var(--basalt-3)] bg-transparent px-2 py-1 text-[13px]"
      >
        <option value="">No goal yet</option>
        {OPTIONS.map((o) => (
          <option key={o.outcomeId} value={o.outcomeId}>
            {o.label}
          </option>
        ))}
      </select>
      {ladder.length > 0 && (
        <ol className="mt-3 flex flex-col gap-1 text-[12px] text-[color:var(--basalt-2)]">
          {ladder.map((r, i) => (
            <li key={i}>
              <a href={r.url} target="_blank" rel="noopener noreferrer" className="underline underline-offset-4 hover:text-[color:var(--basalt)]">
                {r.label}
              </a>
            </li>
          ))}
        </ol>
      )}
    </Panel>
  );
}
