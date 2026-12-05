import { playMeta } from "@/lib/play-guides";
import GameGuide from "../GameGuide";
import { NeedsSound } from "@/ui";
import VoiceAtlas from "./VoiceAtlas";

export const metadata = playMeta("voice-atlas");

export default function Page() {
  return (
    <>
      <NeedsSound game="Voice Atlas">
        <VoiceAtlas />
      </NeedsSound>
      <GameGuide slug="voice-atlas" />
    </>
  );
}
