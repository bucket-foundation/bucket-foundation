"use client";

import { useEffect, useState, type FormEvent } from "react";
import { GIFT_CLOSED, giftCopy, loadGiftStatus, NAME_MAX, NOTE_MAX, startGiftCheckout, type GiftKind, type GiftLang, type GiftStatus } from "@/lib/gift";
import { Button, Field, Input, Select, Sheet, Stack } from "@/ui";

function today(): string {
  return new Date().toISOString().slice(0, 10);
}

function GiftKindField({ lang, status, kind, onKind }: { lang: GiftLang; status: GiftStatus; kind: GiftKind; onKind: (k: GiftKind) => void }) {
  const c = giftCopy(lang);
  if (!status.price) return null;
  if (!status.family) return <p data-testid="gift-price">{c.price(status.price)}</p>;
  return (
    <Field label={c.kind} hint={kind === "family" ? c.familyHint : undefined}>
      <Select name="kind" value={kind} onChange={(e) => onKind(e.target.value === "family" ? "family" : "yearly")} data-testid="gift-kind">
        <option value="yearly">{c.kindYearly(status.price)}</option>
        <option value="family">{c.kindFamily(status.family)}</option>
      </Select>
    </Field>
  );
}

export default function GiftForm({ lang }: { lang: GiftLang }) {
  const c = giftCopy(lang);
  const [status, setStatus] = useState<GiftStatus>(GIFT_CLOSED);
  const [paid, setPaid] = useState(false);
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [kind, setKind] = useState<GiftKind>("yearly");

  useEffect(() => {
    const search = new URLSearchParams(window.location.search);
    setPaid(search.get("paid") === "1");
    void loadGiftStatus().then((s) => {
      setStatus(s);
      if (s.family && search.get("kind") === "family") setKind("family");
    });
  }, []);

  async function submit(e: FormEvent<HTMLElement>) {
    e.preventDefault();
    setBusy(true);
    setError(null);
    const r = await startGiftCheckout(Object.fromEntries(new FormData(e.currentTarget as HTMLFormElement)), lang);
    if (r.ok) window.location.assign(r.value);
    else {
      setError(r.error);
      setBusy(false);
    }
  }

  if (paid) return <p role="status" data-testid="gift-paid">{c.paid}</p>;
  return (
    <Sheet as="form" onSubmit={submit} data-testid="gift-form">
      <Stack>
        <GiftKindField lang={lang} status={status} kind={kind} onKind={setKind} />
        <Field label={c.buyerEmail} hint={c.buyerHint}>
          <Input name="buyerEmail" type="email" autoComplete="email" required />
        </Field>
        <Field label={c.recipientName}>
          <Input name="recipientName" required maxLength={NAME_MAX} />
        </Field>
        <Field label={c.recipientEmail}>
          <Input name="recipientEmail" type="email" required />
        </Field>
        <Field label={c.note} hint={c.noteHint}>
          <Input name="note" maxLength={NOTE_MAX} />
        </Field>
        <Field label={c.deliverOn} hint={c.deliverHint}>
          <Input name="deliverOn" type="date" min={today()} defaultValue={today()} required />
        </Field>
        <Button type="submit" variant="accent" size="md" disabled={!status.open || busy} data-testid="gift-buy">
          {!status.open ? c.soon : busy ? c.sending : c.buy}
        </Button>
        {error ? <p role="alert">{error}</p> : null}
      </Stack>
    </Sheet>
  );
}
