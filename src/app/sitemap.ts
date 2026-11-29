import type { MetadataRoute } from "next";
import { BRANCHES } from "@/lib/canon";
import { internalPaths } from "@/lib/routes";
import { TOOLS } from "@/lib/tools";
import { listPapers } from "@/lib/papers";
import { listDatasets, datasetSlug } from "@/lib/research-atlas";
import { certIds } from "@/lib/academy/certgraph/pages";
import { DATA_DATE, indexableFieldIds, jobIds } from "@/lib/academy/certgraph/occupations";

const BASE = "https://www.bucket.foundation";

export default function sitemap(): MetadataRoute.Sitemap {
  const now = new Date();

  const topSeed = [
    { p: "",                    pri: 1.0,  freq: "weekly"  as const },
    { p: "/canon",              pri: 0.95, freq: "weekly"  as const },
    { p: "/canon/search",       pri: 0.9,  freq: "daily"   as const },
    { p: "/canon/bridges",      pri: 0.9,  freq: "weekly"  as const },
    { p: "/canon/graph",        pri: 0.85, freq: "weekly"  as const },
    { p: "/excerpts",       pri: 0.9,  freq: "weekly"  as const },
    { p: "/access",             pri: 0.9,  freq: "weekly"  as const },
    { p: "/learn",              pri: 0.9,  freq: "weekly"  as const },
    { p: "/build",              pri: 0.9,  freq: "weekly"  as const },
    { p: "/protocol",           pri: 0.9,  freq: "weekly"  as const },
    { p: "/manifesto",          pri: 0.8,  freq: "monthly" as const },
    { p: "/protocol/envelope",  pri: 0.8,  freq: "weekly"  as const },
    { p: "/cite-forever/v0.1",  pri: 0.8,  freq: "yearly"  as const },
    { p: "/governance",         pri: 0.7,  freq: "monthly" as const },
    { p: "/download",           pri: 0.9,  freq: "weekly"  as const },
    { p: "/about",              pri: 0.7,  freq: "monthly" as const },
    { p: "/terms",              pri: 0.5,  freq: "yearly"  as const },
    { p: "/contributors",       pri: 0.7,  freq: "weekly"  as const },
    { p: "/research",           pri: 0.85, freq: "weekly"  as const },
    { p: "/research/tools",     pri: 0.85, freq: "weekly"  as const },
    { p: "/research/figures",   pri: 0.6,  freq: "weekly"  as const },
    { p: "/research/atlas",     pri: 0.85, freq: "weekly"  as const },
    { p: "/research/datasets",  pri: 0.8,  freq: "weekly"  as const },
    { p: "/research/papers",    pri: 0.8,  freq: "weekly"  as const },
    { p: "/research-os",        pri: 0.8,  freq: "weekly"  as const },
    { p: "/earth",              pri: 0.75, freq: "monthly" as const },
    { p: "/support",            pri: 0.7,  freq: "monthly" as const },
    { p: "/contribute",         pri: 0.75, freq: "monthly" as const },
    { p: "/research-os/learn",  pri: 0.7,  freq: "weekly"  as const },
    { p: "/whats-new",          pri: 0.6,  freq: "daily"   as const },
  ];
  const listed = new Set(topSeed.map((t) => t.p));
  const top = [
    ...topSeed,
    ...internalPaths().filter((p) => !listed.has(p)).map((p) => ({ p, pri: 0.6, freq: "monthly" as const })),
  ].map(({ p, pri, freq }) => ({
    url: `${BASE}${p}`,
    lastModified: now,
    changeFrequency: freq,
    priority: pri,
  }));

  const certRoutes = [
    { url: `${BASE}/academy/certifications`, lastModified: new Date(DATA_DATE), changeFrequency: "weekly" as const, priority: 0.75 },
    ...certIds().map((id) => ({
      url: `${BASE}/academy/certifications/${id}`,
      lastModified: new Date(DATA_DATE),
      changeFrequency: "monthly" as const,
      priority: 0.6,
    })),
    ...jobIds().map((id) => ({ url: `${BASE}/academy/jobs/${id}`, lastModified: new Date(DATA_DATE), changeFrequency: "monthly" as const, priority: 0.55 })),
    ...indexableFieldIds().map((id) => ({ url: `${BASE}/academy/fields/${id}`, lastModified: new Date(DATA_DATE), changeFrequency: "monthly" as const, priority: 0.5 })),
  ];

  const branchRoutes = BRANCHES.map((b) => ({
    url: `${BASE}/canon/${b.slug}`,
    lastModified: now,
    changeFrequency: "weekly" as const,
    priority: 0.8,
  }));

  const figureRoutes = BRANCHES.flatMap((b) =>
    b.figures.map((f) => ({
      url: `${BASE}/canon/${b.slug}/figures/${f.slug}`,
      lastModified: now,
      changeFrequency: "monthly" as const,
      priority: 0.65,
    }))
  );

  const toolRoutes = TOOLS.map((t) => ({
    url: `${BASE}/research/tools/${t.slug}`,
    lastModified: now,
    changeFrequency: "monthly" as const,
    priority: 0.7,
  }));

  const paperRoutes = listPapers().map((p) => ({
    url: `${BASE}/research/papers/${p.slug}`,
    lastModified: now,
    changeFrequency: "monthly" as const,
    priority: 0.75,
  }));

  const datasetRoutes = listDatasets().map((d) => ({
    url: `${BASE}/research/datasets/${datasetSlug(d)}`,
    lastModified: now,
    changeFrequency: "monthly" as const,
    priority: 0.65,
  }));

  return [
    ...top,
    ...certRoutes,
    ...branchRoutes,
    ...figureRoutes,
    ...toolRoutes,
    ...paperRoutes,
    ...datasetRoutes,
  ];
}
