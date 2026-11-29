import { NextResponse } from "next/server";
import { OUTCOMES, TRACKS } from "@/lib/academy/outcomes";

export const runtime = "nodejs";
export const dynamic = "force-static";

export function GET(): NextResponse {
  return NextResponse.json(
    { outcomes: OUTCOMES, tracks: TRACKS },
    {
      headers: {
        "access-control-allow-origin": "*",
        "cache-control": "public, max-age=86400, s-maxage=604800, stale-while-revalidate=86400",
      },
    }
  );
}
