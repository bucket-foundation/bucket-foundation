import Site from "@/app/site";
import { siteLocale } from "@/app/(site)/word/views";
import HolidayGuard from "@/app/holiday/HolidayGuard";
import { giftCopy, holidayCopy, HOLIDAY_GREETINGS, type GiftLang } from "@/lib/gift";
import { currentHolidaySeason } from "@/lib/holiday-season";
import { Banner } from "@/ui";
import GiftForm from "./GiftForm";
import GiftCard from "./GiftCard";
import Redeem from "./Redeem";
import styles from "./holiday.module.css";

function Shell({ lang, children }: { lang: GiftLang; children: React.ReactNode }) {
  return <Site loc={lang === "en" ? undefined : siteLocale(lang)}>{children}</Site>;
}

function PlainHero({ lang }: { lang: GiftLang }) {
  const c = giftCopy(lang);
  return (
    <Banner testId="gift-banner">
      <h1>{c.title}</h1>
      <p className="lede">{c.lede}</p>
    </Banner>
  );
}

export function HolidayHero({ lang, title, lede }: { lang: GiftLang; title: string; lede: string }) {
  const h = holidayCopy(lang);
  return (
    <section className={styles.hero} data-testid="gift-holiday-hero">
      <span className={styles.snow} aria-hidden="true" />
      <span className={styles.lights} aria-hidden="true" />
      <p className={styles.eyebrow}>{h.eyebrow}</p>
      <h1 className={styles.title}>{title}</h1>
      <p className={styles.lede}>{lede}</p>
      <ul className={styles.greetings} aria-label={h.greetings}>
        {HOLIDAY_GREETINGS.map((g) => (
          <li key={`${g.lang}-${g.text}`} lang={g.lang} dir={g.dir}>{g.text}</li>
        ))}
      </ul>
    </section>
  );
}

export function GiftView({ lang }: { lang: GiftLang }) {
  const c = giftCopy(lang);
  const h = holidayCopy(lang);
  const season = currentHolidaySeason();
  return (
    <Shell lang={lang}>
      {season ? (
        <HolidayGuard end={season.end} fallback={<PlainHero lang={lang} />}>
          <HolidayHero lang={lang} title={h.title} lede={h.lede} />
        </HolidayGuard>
      ) : (
        <PlainHero lang={lang} />
      )}
      <GiftForm lang={lang} holiday={season !== null} />
      <p>{c.terms}</p>
    </Shell>
  );
}

export function RedeemView({ lang }: { lang: GiftLang }) {
  const c = giftCopy(lang);
  const season = currentHolidaySeason();
  return (
    <Shell lang={lang}>
      {season ? <HolidayHero lang={lang} title={c.redeemTitle} lede={c.redeemLede} /> : (
        <>
          <h1>{c.redeemTitle}</h1>
          <p className="lede">{c.redeemLede}</p>
        </>
      )}
      <section className={styles.steps} aria-label={c.stepsLabel}>
        <h2>{c.stepsLabel}</h2>
        <ol>
          {c.steps.map((s) => (
            <li key={s}>{s}</li>
          ))}
        </ol>
      </section>
      <Redeem lang={lang} />
    </Shell>
  );
}

export function CardView({ lang }: { lang: GiftLang }) {
  return (
    <Shell lang={lang}>
      <GiftCard lang={lang} />
    </Shell>
  );
}
