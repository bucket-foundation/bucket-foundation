"use client";

import { useState } from "react";
import { certGoalId, writeGoal } from "@/lib/academy/outcomes/goal";
import { BTN_PRIMARY } from "@bucket-foundation/academy-shared/src/components/ui";

export default function StartPath({ certId, label }: { certId: string; label: string }) {
  const [busy, setBusy] = useState(false);
  return (
    <button
      type="button"
      className={BTN_PRIMARY}
      disabled={busy}
      onClick={() => {
        setBusy(true);
        writeGoal(certGoalId(certId), label);
        window.location.assign("/research-os/learn");
      }}
    >
      Start this path
    </button>
  );
}
