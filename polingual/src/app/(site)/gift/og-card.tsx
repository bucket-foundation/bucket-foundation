import { familyValue, holidayCopy, HOLIDAY_GREETINGS, type GiftLang } from "@/lib/gift";
import { OG_FONT_STACK, loadOgFonts } from "@/lib/og-fonts";
import { OG_CACHE_IMMUTABLE, renderOg } from "@/lib/og-render";
import { visualOrder } from "@/lib/rtl-shape";
import { tokens } from "@/ui/tokens";

const C = tokens.color;
const DOTS = [C.ochre, C.vermilion, C.maya, C.white];
const FLAKES = [[80, 120, 10], [210, 300, 6], [340, 90, 8], [990, 140, 9], [1100, 330, 6], [880, 470, 7], [150, 520, 7], [1040, 560, 10], [620, 80, 5], [470, 560, 6]];

export async function giftOgResponse(lang: GiftLang): Promise<Response> {
  const h = holidayCopy(lang);
  const value = familyValue(lang);
  const sub = value ? h.familyValue(value) : h.familySeats;
  const greetings = HOLIDAY_GREETINGS.slice(0, 6).map((g) => (g.dir === "rtl" ? visualOrder(g.text) : g.text));
  const fonts = await loadOgFonts(`polingual.com ${sub} ${greetings.join(" ")}`, `${h.title} ${h.eyebrow} Polingual`);
  return renderOg(
    (
      <div style={{ width: "100%", height: "100%", display: "flex", flexDirection: "column", alignItems: "center", justifyContent: "center", position: "relative", background: `linear-gradient(160deg, ${C["tyrian-deep"]}, ${C.tyrian} 55%, ${C["lapis-deep"]})`, color: C.white, fontFamily: OG_FONT_STACK }}>
        <div style={{ position: "absolute", top: 0, left: 0, right: 0, height: 40, display: "flex", justifyContent: "space-around", alignItems: "center" }}>
          {Array.from({ length: 24 }, (_, i) => (
            <div key={i} style={{ width: 16, height: 16, borderRadius: 8, background: DOTS[i % DOTS.length] }} />
          ))}
        </div>
        {FLAKES.map(([x, y, r], i) => (
          <div key={i} style={{ position: "absolute", left: x, top: y, width: r * 2, height: r * 2, borderRadius: r, background: C.white, opacity: 0.7 }} />
        ))}
        <div style={{ display: "flex", fontSize: 26, fontWeight: 700, letterSpacing: 4, textTransform: "uppercase", color: C["tyrian-deep"], background: C.ochre, padding: "8px 20px", borderRadius: 999 }}>{h.eyebrow}</div>
        <div style={{ display: "flex", fontSize: 84, fontWeight: 700, marginTop: 24, textAlign: "center", lineHeight: 1.05, maxWidth: 1000 }}>{h.title}</div>
        <div style={{ display: "flex", fontSize: 34, marginTop: 18, color: C["lapis-soft"] }}>{sub}</div>
        <div style={{ display: "flex", flexWrap: "wrap", justifyContent: "center", gap: 14, marginTop: 34, maxWidth: 1060 }}>
          {greetings.map((g, i) => (
            <div key={g} style={{ display: "flex", fontSize: 28, padding: "8px 18px", borderRadius: 12, background: [C.vermilion, C.malachite, C.lapis][i % 3], color: C.white }}>{g}</div>
          ))}
        </div>
        <div style={{ position: "absolute", bottom: 28, display: "flex", fontSize: 28, fontWeight: 700, color: C.white }}>polingual.com</div>
      </div>
    ),
    fonts,
    OG_CACHE_IMMUTABLE,
  );
}
