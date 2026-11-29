import Plan from "./Plan";

export default async function Page({ params }: { params: Promise<{ system: string }> }) {
  const { system } = await params;
  return <Plan systemId={decodeURIComponent(system)} />;
}
