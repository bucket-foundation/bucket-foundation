import { playMeta } from "@/lib/play-guides";
import GameGuide from "../GameGuide";
import Mini from "./Mini";

export const metadata = playMeta("mini");

export default function Page() {
  return (
    <>
      <Mini />
      <GameGuide slug="mini" />
    </>
  );
}
