import type { Metadata, Viewport } from "next";
import { headers } from "next/headers";
import { preconnect } from "react-dom";
import { ADS, needsConsent } from "@/lib/lobby/ads";
import { tokens } from "@/ui/tokens";
import styles from "../app/app.module.css";
import { AccountCta } from "./Account";
import PlayFrame from "./PlayFrame";
import { SilentSwitch } from "@/ui";
import play from "./play.module.css";

const FONTS = "https://fonts.googleapis.com/css2?family=Fredoka:wght@500;600;700&family=Nunito:wght@400;700;800;900&family=Space+Mono:wght@400;700&family=Noto+Sans:wght@400;700&display=swap";

export const metadata: Metadata = {
  title: "Play",
  description: "Free Polingual game lobbies. Play with friends from the app or a browser with one room code.",
  robots: { index: false },
};

export const viewport: Viewport = { width: "device-width", initialScale: 1, themeColor: tokens.color.tyrian, viewportFit: "cover" };

export default async function PlayLayout({ children }: { children: React.ReactNode }) {
  preconnect("https://fonts.googleapis.com");
  preconnect("https://fonts.gstatic.com", { crossOrigin: "anonymous" });
  const country = ADS.mode === "placeholder" ? (await headers()).get("x-vercel-ip-country") : null;
  const header = (
    <header className={`${styles.bar} ${play.playBar}`}>
      <a href="/play" className={styles.brand} aria-label="Polingual games">
        <img src="/brand/kit/mark-on-dark.svg" alt="" width={32} height={32} />
        <span className={play.brandText}>polingual</span>
      </a>
      <span className={play.headTools}>
        <SilentSwitch onDark compact />
        <AccountCta />
      </span>
    </header>
  );
  return (
    <div className={styles.page}>
      <link rel="stylesheet" href={FONTS} precedence="default" />
      <PlayFrame header={header} consentRequired={needsConsent(country)}>
        {children}
      </PlayFrame>
    </div>
  );
}
