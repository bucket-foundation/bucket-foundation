import type { Metadata } from "next";
import { giftMeta } from "@/lib/gift";
import { CardView } from "../views";

export const metadata: Metadata = giftMeta("en", "/card");

export default function Page() {
  return <CardView lang="en" />;
}
