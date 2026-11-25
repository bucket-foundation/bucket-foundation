"use client";

import { APP_STORE_URL, CANCEL_OFFER, CLOSE_OFFER, CLOSE_OFFER_KEY, closeOfferDue, PLANS, WINBACK, type Access } from "@/lib/app/plans";
import {
  billingMessage,
  fetchTrial,
  NO_TRIAL,
  type TrialState,
  isAppleDevice,
  startCheckout,
  type WebPlan,
} from "@/lib/app/billing";
import { useEffect, useState } from "react";
import { track } from "@/lib/funnel";
import { DEFAULT_PLAN, perWeek, TRIAL_DAYS, trialDays, trialTimeline } from "@/lib/app/trial";
import styles from "./app.module.css";
import { Button, ButtonLink, Stage } from "@/ui";
import { local } from "@/lib/storage";
import OfferCard from "./OfferCard";

const WEB_PLANS: readonly string[] = ["monthly", "yearly", "lifetime"];

function PlanList({
  busy,
  buy,
  all,
  trialOk,
}: {
  busy: WebPlan | null;
  buy: (plan: WebPlan) => Promise<void>;
  all: boolean;
  trialOk: boolean;
}) {
  return (
    <ul className={styles.plans}>
      {PLANS.filter((p) => all || p.id === DEFAULT_PLAN).map((p) => {
        const web = WEB_PLANS.includes(p.id);
        return (
          <li
            key={p.id}
            className={styles.plan}
            data-testid="plan"
            data-available={web ? "yes" : "no"}
          >
            <span className={styles.planName}>{p.name}</span>
            <span className={styles.planPrice}>{p.price}</span>
            <span className={styles.small}>{p.cadence}</span>
            {p.id === DEFAULT_PLAN ? <span className={styles.small} data-testid="per-week">{perWeek(59.99)}</span> : null}
            {web ? (
              <>
              <Button
                size="sm"
                disabled={busy !== null}
                onClick={() => void buy(p.id as WebPlan)}
                data-testid={`checkout-${p.id}`}
              >
                {busy === p.id ? "Opening checkout" : "Continue"}
              </Button>
              {trialOk && trialDays(p.id) > 0 ? <span className={styles.small} data-testid="no-payment">No payment now</span> : null}
              </>
            ) : (
              <span className={styles.soon} data-testid="coming-soon">
                Coming soon
              </span>
            )}
          </li>
        );
      })}
    </ul>
  );
}


function closeSeen(): boolean {
  try {
    return local()?.getItem(CLOSE_OFFER_KEY) != null;
  } catch {
    return true;
  }
}

function CloseOffer({ open, busy, buy, dismiss }: { open: boolean; busy: WebPlan | null; buy: (plan: WebPlan) => Promise<void>; dismiss: () => void }) {
  return (
    <section role="dialog" aria-modal="true" aria-labelledby="close-offer-title" className={styles.stack} data-testid="close-offer">
      <p className={styles.label} id="close-offer-title">Before you go</p>
      {open ? (
        <>
          <p className={styles.body}>This price shows once. Take 25% off your first year of Polingual.</p>
          <OfferCard offer={CLOSE_OFFER} busy={busy} buy={buy} />
        </>
      ) : (
        <p className={styles.body}>Your lessons stay saved. Come back when you are ready.</p>
      )}
      <Button variant="quiet" size="sm" onDark onClick={dismiss} data-testid="close-offer-dismiss">
        Back to plans
      </Button>
    </section>
  );
}

function Actions({ apple, retry }: { apple: boolean; retry: () => void }) {
  return (
    <div className={styles.row}>
      {apple ? (
        <ButtonLink variant="secondary" href={APP_STORE_URL} target="_blank" rel="noreferrer" data-testid="app-store-link">
          Subscribe in the app
        </ButtonLink>
      ) : null}
      <Button variant="quiet" size="sm" onDark onClick={retry} data-testid="recheck">
        I subscribed, check again
      </Button>
    </div>
  );
}

function usePaywall() {
  useEffect(() => track("paywall_view"), []);
  const [apple, setApple] = useState(false);
  const [busy, setBusy] = useState<WebPlan | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [trial, setTrial] = useState<TrialState>(NO_TRIAL);
  useEffect(() => void fetchTrial().then(setTrial), []);
  useEffect(() => setApple(isAppleDevice(navigator.userAgent, navigator.maxTouchPoints)), []);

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

  return { apple, busy, error, trial, buy };
}

function TrialIntro({ trial }: { trial: TrialState }) {
  const [start] = useState(() => new Date());
  return (
    <>
      <div>
        <p className={styles.label}>Polingual plans</p>
        <h1 className={styles.title}>{trial.used ? "Keep learning" : `${TRIAL_DAYS} days free`}</h1>
        <p className={styles.body}>
          {trial.used
            ? "One subscription opens Polingual on the web, iPhone and iPad."
            : `One subscription opens Polingual on the web, iPhone and iPad. The yearly plan starts with ${TRIAL_DAYS} days free. Cancel any time before the trial ends and you pay nothing.`}
        </p>
      </div>
      {trial.used ? null : <ol className={styles.stack} data-testid="trial-timeline">
        {trialTimeline(start, "$59.99 a year", trial.reminderEmail).map((s) => (
          <li key={s.day}>
            <b>{s.title}</b>
            <p className={styles.small}>{s.body}</p>
          </li>
        ))}
      </ol>}
    </>
  );
}

export default function Paywall({
  access,
  retry,
}: {
  access: Access;
  retry: () => void;
}) {
  const { apple, busy, error, trial, buy } = usePaywall();
  const [all, setAll] = useState(false);
  const [closing, setClosing] = useState<{ offer: boolean } | null>(null);

  function close() {
    const offer = closeOfferDue(trial.closeOffer, closeSeen());
    if (offer) {
      try {
        local()?.setItem(CLOSE_OFFER_KEY, new Date().toISOString());
      } catch {
      }
    }
    setClosing({ offer });
  }

  if (closing) {
    return (
      <Stage ground="lattice">
        <CloseOffer open={closing.offer} busy={busy} buy={buy} dismiss={() => setClosing(null)} />
      </Stage>
    );
  }

  return (
    <Stage ground="lattice">
      <section className={styles.stack} data-testid="paywall">
        <TrialIntro trial={trial} />
        {trial.offer === "cancel50" ? <OfferCard offer={CANCEL_OFFER} busy={busy} buy={buy} /> : trial.used ? <OfferCard offer={WINBACK} busy={busy} buy={buy} /> : null}
        <PlanList busy={busy} buy={buy} all={all} trialOk={!trial.used} />
        {all ? null : (
          <Button variant="quiet" size="sm" onDark onClick={() => setAll(true)} data-testid="see-all-plans">
            See all plans
          </Button>
        )}
        {error ? (
          <p role="alert" className={styles.error} data-testid="checkout-error">
            {error}
          </p>
        ) : null}
        <Actions apple={apple} retry={retry} />
        <Button variant="quiet" size="sm" onDark onClick={close} data-testid="paywall-close">
          Not now
        </Button>
        {access.status === "unknown" ? (
          <p className={styles.error} data-testid="access-unknown">
            Your subscription could not be checked. Try again in a minute.
          </p>
        ) : null}
        <p className={styles.small}>
          Web plans bill through Stripe and renew until you cancel from your
          account page. App plans renew through Apple.
        </p>
      </section>
    </Stage>
  );
}
