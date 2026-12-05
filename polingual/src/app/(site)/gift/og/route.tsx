import { giftOgResponse } from "../og-card";

export const dynamic = "force-static";

export function GET(): Promise<Response> {
  return giftOgResponse("en");
}
