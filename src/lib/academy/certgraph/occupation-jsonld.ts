import type { FieldPage, JobPage } from "./occupations";

const BASE = "https://www.bucket.foundation";

const ONET_SET = { "@type": "CategoryCodeSet", name: "O*NET-SOC 2019 Taxonomy", url: "https://www.onetcenter.org/taxonomy.html" };

export function jobJsonLd(j: JobPage) {
  const out: object[] = [
    {
      "@context": "https://schema.org",
      "@type": "Occupation",
      name: j.title,
      url: `${BASE}/academy/jobs/${j.id}`,
      occupationalCategory: { "@type": "CategoryCode", codeValue: j.id, name: j.title, inCodeSet: ONET_SET },
      ...(j.level ? { educationRequirements: { "@type": "EducationalOccupationalCredential", educationalLevel: `${j.level.label}, ${j.level.name}` } } : {}),
      sameAs: j.source,
    },
  ];
  if (j.certs.rows.length)
    out.push({
      "@context": "https://schema.org",
      "@type": "ItemList",
      name: `Credentials linked to ${j.title}`,
      numberOfItems: j.certs.total,
      itemListElement: j.certs.rows.map((c, k) => ({
        "@type": "ListItem",
        position: k + 1,
        item: { "@type": "EducationalOccupationalCredential", name: c.label, url: `${BASE}/academy/certifications/${c.id}` },
      })),
    });
  return out;
}

export function fieldJsonLd(f: FieldPage) {
  const out: object[] = [];
  if (f.jobs.rows.length)
    out.push({
      "@context": "https://schema.org",
      "@type": "ItemList",
      name: `Jobs reached from ${f.title}`,
      url: `${BASE}/academy/fields/${f.id}`,
      numberOfItems: f.jobs.total,
      itemListElement: f.jobs.rows.map((j, k) => ({
        "@type": "ListItem",
        position: k + 1,
        item: { "@type": "Occupation", name: j.label, url: `${BASE}/academy/jobs/${j.id}` },
      })),
    });
  if (f.certs.rows.length)
    out.push({
      "@context": "https://schema.org",
      "@type": "ItemList",
      name: `Credentials linked to ${f.title}`,
      numberOfItems: f.certs.total,
      itemListElement: f.certs.rows.map((c, k) => ({
        "@type": "ListItem",
        position: k + 1,
        item: { "@type": "EducationalOccupationalCredential", name: c.label, url: `${BASE}/academy/certifications/${c.id}` },
      })),
    });
  return out;
}
