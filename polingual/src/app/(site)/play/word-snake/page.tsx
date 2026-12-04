import { playMeta } from "@/lib/play-guides";
import GameGuide from "../GameGuide";
import WordSnake from "./WordSnake";

export const metadata = playMeta("word-snake");

export default function Page() {
  return (
    <>
      <WordSnake />
      <GameGuide slug="word-snake" />
    </>
  );
}
