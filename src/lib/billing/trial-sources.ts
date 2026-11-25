import { POLINGUAL_BUNDLE_ID } from "@/app/api/app-store/notifications/handler";
import { supabaseAppStoreEventStore } from "@/lib/app-store/store";
import { offerGranted, offerUsed, readEntitlementState, readTrialFlag } from "./entitlement-store";
import type { Offer } from "./polingual-checkout";
import { appStoreTrialCanceled, type OpenOffers, type TrialSources } from "./trial-used";

export function trialSources(userId: string): TrialSources {
  return {
    flag: () => readTrialFlag(userId),
    webRow: async () => (await readEntitlementState(userId, "polingual")) !== null,
    appStoreEvents: async () => {
      const store = supabaseAppStoreEventStore();
      return store?.eventsFor ? store.eventsFor(userId, POLINGUAL_BUNDLE_ID) : null;
    },
  };
}

export async function polingualOfferGranted(userId: string, offer: Offer): Promise<boolean> {
  if (offer !== "cancel50") return false;
  if (await offerGranted(userId, offer)) return true;
  return appStoreTrialCanceled(await trialSources(userId).appStoreEvents());
}

export async function openOffers(userId: string): Promise<OpenOffers> {
  const [cancelGranted, cancelUsed, closeUsed] = await Promise.all([polingualOfferGranted(userId, "cancel50"), offerUsed(userId, "cancel50"), offerUsed(userId, "close25")]);
  return { cancel50: cancelGranted && !cancelUsed, close25: !closeUsed };
}
