import { playMeta } from "@/lib/play-guides";
import GameGuide from "../GameGuide";
import { buildBank } from "@/lib/polyword/bank";
import { WORDS } from "@/lib/words";
import Polyword from "./Polyword";

export const metadata = playMeta("polyword");

const BANK = buildBank(WORDS);

export default function PolywordPage() {
  return (
    <>
      <Polyword bank={BANK} />
      <GameGuide slug="polyword" />
    </>
  );
}
