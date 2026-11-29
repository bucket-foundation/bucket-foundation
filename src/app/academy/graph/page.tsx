import type { Metadata } from "next";
import manifest from "@/lib/academy/certgraph/explorer/manifest.json";
import Explorer from "./Explorer";

export const metadata: Metadata = {
  title: "Certification graph · bucket.foundation",
  description: "Every certification, job, field and Academy atom Bucket maps, placed on its ISCED or CEFR level.",
  alternates: { canonical: "/academy/graph" },
};

export default function CertGraphPage() {
  return (
    <main>
      <h1 className="sr-only">Certification graph</h1>
      <Explorer realUrl={manifest.real} />
    </main>
  );
}
