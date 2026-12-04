import { playMeta } from "@/lib/play-guides";
import GameGuide from "../GameGuide";
import DailySet from "./DailySet";

export const metadata = playMeta("daily-set");

export default function Page() {
  return (
    <>
      <DailySet />
      <GameGuide slug="daily-set" />
    </>
  );
}
