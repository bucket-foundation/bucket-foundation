"use client";

import qrcode from "qrcode-generator";
import { useEffect, useMemo, useState } from "react";
import { CARD_COPY, CARD_GREETINGS, parseGiftCardHash, type GiftCardData } from "@/lib/billing/gift-card";
import type { GiftLang } from "@/lib/gift";
import { Button } from "@/ui";
import styles from "./card.module.css";

function Qr({ text, label }: { text: string; label: string }) {
  const { n, d } = useMemo(() => {
    const qr = qrcode(0, "M");
    qr.addData(text);
    qr.make();
    const size = qr.getModuleCount();
    const cells: string[] = [];
    for (let r = 0; r < size; r++) for (let c = 0; c < size; c++) if (qr.isDark(r, c)) cells.push(`M${c} ${r}h1v1h-1z`);
    return { n: size, d: cells.join("") };
  }, [text]);
  return (
    <svg className={styles.qr} viewBox={`-4 -4 ${n + 8} ${n + 8}`} role="img" aria-label={label} shapeRendering="crispEdges">
      <rect x={-4} y={-4} width={n + 8} height={n + 8} fill="var(--pl-white)" />
      <path d={d} fill="var(--pl-ink)" />
    </svg>
  );
}

export default function GiftCard({ lang }: { lang: GiftLang }) {
  const [card, setCard] = useState<GiftCardData | null | undefined>(undefined);
  useEffect(() => {
    const read = () => setCard(parseGiftCardHash(window.location.hash));
    read();
    window.addEventListener("hashchange", read);
    return () => window.removeEventListener("hashchange", read);
  }, []);
  if (card === undefined) return null;
  if (card === null) return <p role="alert" data-testid="gift-card-missing">{CARD_COPY[lang].missing}</p>;
  const k = CARD_COPY[card.locale];
  const redeem = `${window.location.origin}${card.locale === "es" ? "/es" : ""}/gift/redeem?code=${card.code}`;
  return (
    <div className={styles.wrap}>
      <article className={styles.card} data-holiday={card.holiday || undefined} data-testid="gift-card">
        <header className={styles.top}>
          {card.holiday ? <span className={styles.lights} aria-hidden="true" /> : null}
          {card.holiday ? <span className={styles.snow} aria-hidden="true" /> : null}
          <p className={styles.brand}>Polingual</p>
          <h1 className={styles.title}>{k.title(card.kind)}</h1>
          <p className={styles.plan}>{k.plan(card.kind, 6)}</p>
          {card.holiday ? (
            <ul className={styles.greetings}>
              {CARD_GREETINGS.map((g) => (
                <li key={g.text} lang={g.lang} dir={g.dir}>{g.text}</li>
              ))}
            </ul>
          ) : null}
        </header>
        <div className={styles.body}>
          {card.to ? <p className={styles.to}>{k.to(card.to)}</p> : null}
          {card.note ? <blockquote className={styles.note}>{card.note}</blockquote> : null}
          {card.from ? <p className={styles.from}>{k.from(card.from)}</p> : null}
          <div className={styles.redeem}>
            <div>
              <p className={styles.label}>{k.codeLabel}</p>
              <p className={styles.code} data-testid="gift-card-code">{card.code}</p>
              <p className={styles.at}>{k.redeemAt}</p>
            </div>
            <figure className={styles.qrBox}>
              <Qr text={redeem} label={k.scan} />
              <figcaption>{k.scan}</figcaption>
            </figure>
          </div>
        </div>
      </article>
      <div className={styles.actions}>
        <Button type="button" variant="accent" size="md" onClick={() => window.print()}>{k.printButton}</Button>
        <a className={styles.link} href={redeem}>{k.redeem}</a>
      </div>
    </div>
  );
}
