import { playMeta } from "@/lib/play-guides";
import GameGuide from "../GameGuide";
import FlagTiles from "./FlagTiles";

export const metadata = playMeta("flag-tiles");

export default function Page() {
  return (
    <>
      <FlagTiles />
      <GameGuide slug="flag-tiles" />
    </>
  );
}
