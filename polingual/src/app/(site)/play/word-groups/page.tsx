import { playMeta } from "@/lib/play-guides";
import GameGuide from "../GameGuide";
import WordGroups from "./WordGroups";

export const metadata = playMeta("word-groups");

export default function Page() {
  return (
    <>
      <WordGroups />
      <GameGuide slug="word-groups" />
    </>
  );
}
