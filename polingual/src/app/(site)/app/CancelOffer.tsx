"use client";

import { useEffect, useState } from "react";
import { CANCEL_OFFER, CANCEL_OFFER_KEY, cancelOfferDue } from "@/lib/app/plans";
import { billingMessage, fetchTrial, startCheckout, type WebPlan } from "@/lib/app/billing";
import { local } from "@/lib/storage";
import OfferCard from "./OfferCard";
import styles from "./app.module.css";
import { Button } from "@/ui";

function seenBefore(): boolean {
  try {
    return local()?.getItem(CANCEL_OFFER_KEY) != null;
  } catch {
    return true;
  }
}

function markSeen(): void {
  try {
    local()?.setItem(CANCEL_OFFER_KEY, new Date().toISOString());
  } catch {
  }
}

export default function CancelOffer() {
  const [show, setShow] = useState(false);
  const [busy, setBusy] = useState<WebPlan | null>(null);
  const [error, setError] = useState<string | null>(null);
  useEffect(() => {
    let live = true;
    void fetchTrial().then((t) => {
      if (!live || !cancelOfferDue(window.location.search, t.offer, seenBefore())) return;
      markSeen();
      setShow(true);
    });
    return () => {
      live = false;
    };
  }, []);
  if (!show) return null;
  async function buy(plan: WebPlan) {
    setBusy(plan);
    setError(null);
    const r = await startCheckout(plan);
    if (r.ok) {
      window.location.assign(r.url);
      return;
    }
    setBusy(null);
    setError(billingMessage(r.error));
  }
  return (
    <section role="dialog" aria-modal="true" aria-labelledby="cancel-offer-title" className={styles.stack} data-testid="cancel-offer">
      <p className={styles.label} id="cancel-offer-title">Your trial is canceled</p>
      <p className={styles.body}>You will not be charged. Keep learning for half the price of your first year.</p>
      <OfferCard offer={CANCEL_OFFER} busy={busy} buy={buy} />
      {error ? <p role="alert" className={styles.error}>{error}</p> : null}
      <Button variant="quiet" size="sm" onClick={() => setShow(false)} data-testid="cancel-offer-dismiss">
        No thanks
      </Button>
    </section>
  );
}
