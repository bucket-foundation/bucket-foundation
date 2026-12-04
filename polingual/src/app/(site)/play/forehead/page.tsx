import { playMeta } from "@/lib/play-guides";
import GameGuide from "../GameGuide";
import Forehead from "./Forehead";

export const metadata = playMeta("forehead");

export default function Page() {
  return (
    <>
      <Forehead />
      <GameGuide slug="forehead" />
    </>
  );
}
