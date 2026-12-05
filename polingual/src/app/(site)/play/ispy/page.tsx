import { playMeta } from "@/lib/play-guides";
import GameGuide from "../GameGuide";
import ISpy from "./ISpy";

export const metadata = playMeta("ispy");

export default function Page() {
  return (
    <>
      <ISpy />
      <GameGuide slug="ispy" />
    </>
  );
}
