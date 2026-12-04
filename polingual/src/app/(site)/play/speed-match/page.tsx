import { playMeta } from "@/lib/play-guides";
import GameGuide from "../GameGuide";
import SpeedMatch from "./SpeedMatch";

export const metadata = playMeta("speed-match");

export default function Page() {
  return (
    <>
      <SpeedMatch />
      <GameGuide slug="speed-match" />
    </>
  );
}
