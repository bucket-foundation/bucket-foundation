import { existsSync } from "node:fs";
import path from "node:path";
import { PLAY_HUB_META } from "@/lib/play-guides";
import { PlayIndex } from "./GameGuide";
import Lobbies from "./Lobbies";

export const metadata = PLAY_HUB_META;

export default function PlayPage() {
  const ispyReady = existsSync(path.join(process.cwd(), "src/app/(site)/play/ispy/page.tsx"));
  return (
    <>
      <Lobbies ispyReady={ispyReady} />
      <PlayIndex />
    </>
  );
}
