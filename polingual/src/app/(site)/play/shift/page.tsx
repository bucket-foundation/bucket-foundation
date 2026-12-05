import { playMeta } from "@/lib/play-guides";
import GameGuide from "../GameGuide";
import Shift from "./Shift";

export const metadata = playMeta("shift");

export default function Page() {
  return (
    <>
      <Shift />
      <GameGuide slug="shift" />
    </>
  );
}
