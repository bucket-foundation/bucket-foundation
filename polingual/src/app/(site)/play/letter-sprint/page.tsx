import { playMeta } from "@/lib/play-guides";
import GameGuide from "../GameGuide";
import LetterSprint from "./LetterSprint";

export const metadata = playMeta("letter-sprint");

export default function Page() {
  return (
    <>
      <LetterSprint />
      <GameGuide slug="letter-sprint" />
    </>
  );
}
