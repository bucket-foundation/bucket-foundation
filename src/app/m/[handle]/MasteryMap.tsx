import type { BranchSummary, ConceptSignal } from "@bucket-foundation/academy-shared/src/lib/academy/mastery";

const SHELL_COLOR: Record<string, string> = {
  prereq: "var(--aegean)",
  nucleus: "var(--gold)",
  frontier: "var(--laurel)",
};
const SHELL_RADIUS: Record<string, number> = {
  prereq: 0.42,
  nucleus: 0.27,
  frontier: 0.13,
};

interface PlacedNode extends ConceptSignal {
  x: number;
  y: number;
  r: number;
}

export default function MasteryMap({ branch }: { branch: BranchSummary }) {
  const W = 360;
  const H = 360;
  const cx = W / 2;
  const cy = H / 2;
  const base = Math.min(W, H);

  const byShell: Record<string, ConceptSignal[]> = {};
  for (const c of branch.concepts) {
    (byShell[c.shell] = byShell[c.shell] || []).push(c);
  }
  for (const k of Object.keys(byShell)) {
    byShell[k].sort((a, b) => b.leverage - a.leverage);
  }

  const placed: PlacedNode[] = [];
  for (const shell of ["prereq", "nucleus", "frontier"]) {
    const items = byShell[shell] || [];
    const radius = base * (SHELL_RADIUS[shell] ?? 0.27);
    items.forEach((c, k) => {
      const ang = (k / Math.max(1, items.length)) * Math.PI * 2 - Math.PI / 2;
      placed.push({
        ...c,
        x: cx + Math.cos(ang) * radius,
        y: cy + Math.sin(ang) * radius,
        r: 4 + c.leverage * 12,
      });
    });
  }

  const litCount = placed.filter((p) => p.started).length;
  const label =
    `Mastery map for ${branch.title}: ${litCount} of ${placed.length} concepts lit, ` +
    `${branch.mastered} mastered.`;

  return (
    <svg
      viewBox={`0 0 ${W} ${H}`}
      width="100%"
      role="img"
      aria-label={label}
      style={{ display: "block", maxWidth: 420, margin: "0 auto" }}
    >
      {["prereq", "nucleus", "frontier"].map((shell) => (
        <circle
          key={"ring-" + shell}
          cx={cx}
          cy={cy}
          r={base * (SHELL_RADIUS[shell] ?? 0.27)}
          fill="none"
          stroke="rgba(31,28,22,0.08)"
          strokeWidth={1}
        />
      ))}
      {placed.map((p) => {
        const color = SHELL_COLOR[p.shell] || "var(--gold)";
        const fillR = p.r * Math.max(0.12, p.mastery);
        return (
          <g key={p.id} transform={`translate(${p.x.toFixed(1)},${p.y.toFixed(1)})`}>
            <circle
              r={p.r}
              fill="none"
              stroke={color}
              strokeWidth={1}
              opacity={p.started ? 0.7 : 0.28}
            />
            <circle r={fillR} fill={color} opacity={p.started ? 0.85 : 0} />
            <title>
              {p.title} — {p.started ? `${Math.round(p.mastery * 100)}% · ${p.depthLabel}` : "not started"}
            </title>
          </g>
        );
      })}
    </svg>
  );
}
