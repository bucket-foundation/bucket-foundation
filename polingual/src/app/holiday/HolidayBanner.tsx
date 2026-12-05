import Link from "next/link";
import { currentHolidaySeason } from "@/lib/holiday-season";
import HolidayGuard from "./HolidayGuard";
import styles from "./holiday.module.css";

export function holidayGiftHref(code: string): string {
  return code === "es" ? "/es/gift" : "/gift";
}

export default function HolidayBanner({ code, text, cta }: { code: string; text: string; cta: string }) {
  const season = currentHolidaySeason();
  if (!season) return null;
  return (
    <HolidayGuard end={season.end}>
      <aside className={styles.bar} data-testid="holiday-banner" aria-label={text}>
        <span className={styles.snow} aria-hidden="true" />
        <span>{text}</span>
        <Link prefetch={false} href={holidayGiftHref(code)}>{cta}</Link>
        <span className={styles.lights} aria-hidden="true" />
      </aside>
    </HolidayGuard>
  );
}
