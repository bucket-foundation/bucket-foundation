import { certIds, certPage } from "@/lib/academy/certgraph/pages";

export const dynamic = "force-static";
export const dynamicParams = false;

export function generateStaticParams() {
  return certIds().map((id) => ({ id }));
}

export function GET(_req: Request, { params }: { params: { id: string } }) {
  const c = certPage(params.id);
  if (!c) return new Response("not found", { status: 404 });
  return Response.json({
    id: c.id,
    name: c.name,
    body: c.body,
    outline: c.outline ? c.outline.domains.map((d) => ({ name: d.name, weight: d.weight, topics: d.topics })) : null,
    steps: c.studyPath.map((s) => ({ topic: s.topic, domain: s.domain, kind: s.kind, title: s.title, url: s.url, publisher: s.publisher, licence: s.licence })),
  });
}
