import { playMeta } from "@/lib/play-guides";
import GameGuide from "../GameGuide";
import WhichVoice from "./WhichVoice";

export const metadata = playMeta("which-voice");

export default function Page() {
  return (
    <>
      <WhichVoice />
      <GameGuide slug="which-voice" />
    </>
  );
}
