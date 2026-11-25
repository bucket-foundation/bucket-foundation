"use client";

import type { WebPlan } from "@/lib/app/billing";
import styles from "./app.module.css";
import { Button } from "@/ui";

export interface OfferCopy {
  id: WebPlan;
  name: string;
  price: string;
  cadence: string;
  note: string;
}

export default function OfferCard({ offer, busy, buy }: { offer: OfferCopy; busy: WebPlan | null; buy: (plan: WebPlan) => Promise<void> }) {
  return (
    <div className={styles.plan} data-testid={offer.id}>
      <span className={styles.planName}>{offer.name}</span>
      <span className={styles.planPrice}>{offer.price}</span>
      <span className={styles.small}>{offer.cadence}. {offer.note}.</span>
      <Button size="sm" disabled={busy !== null} onClick={() => void buy(offer.id)} data-testid={`checkout-${offer.id}`}>
        {busy === offer.id ? "Opening checkout" : "Continue"}
      </Button>
    </div>
  );
}
