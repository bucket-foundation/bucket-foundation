import { giftOgResponse } from "@/app/(site)/gift/og-card";

export const dynamic = "force-static";
export const dynamicParams = false;

export function generateStaticParams() {
  return [{ lang: "es" }];
}

export function GET(): Promise<Response> {
  return giftOgResponse("es");
}
