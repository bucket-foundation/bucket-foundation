import { playMeta } from "@/lib/play-guides";
import GameGuide from "../GameGuide";
import BabelMatch from "./BabelMatch";

export const metadata = playMeta("babel-match");

export default function Page() {
  return (
    <>
      <BabelMatch />
      <GameGuide slug="babel-match" />
    </>
  );
}
