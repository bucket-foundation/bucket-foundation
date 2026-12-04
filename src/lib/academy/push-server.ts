import { service } from "./groups-server";
import { fcmConfig, mergeResults, pushFcmCheer, pushFcmStreak, sendFcm, type FcmDevice, type FcmStore } from "./fcm";
import { apnsConfig, pushCheer, pushStreak, sendPush, withBudget, type CheerPushKind, type PushDevice, type PushEnv, type PushPlatform, type PushStore, type SendResult } from "./apns";

export const PUSH_DEVICES = "push_devices";

export const supabasePushStore: PushStore = {
  async devices(userId) {
    const res = await service().from(PUSH_DEVICES).select("token,env,bundle_id").eq("user_id", userId);
    if (res.error) throw new Error(`push devices read: ${res.error.message}`);
    return (res.data ?? []) as PushDevice[];
  },
  async prune(token) {
    await service().from(PUSH_DEVICES).delete().eq("token", token);
  },
  async setEnv(token, env) {
    await service().from(PUSH_DEVICES).update({ env, updated_at: new Date().toISOString() }).eq("token", token);
  },
};

export async function registerDevice(userId: string, token: string, env: PushEnv, bundleId: string): Promise<void> {
  const res = await service()
    .from(PUSH_DEVICES)
    .upsert({ token, user_id: userId, env, bundle_id: bundleId, updated_at: new Date().toISOString() }, { onConflict: "token" });
  if (res.error) throw new Error(`push register: ${res.error.message}`);
}

export const PUSH_DEVICES_FCM = "push_devices_fcm";

export async function registerFcmDevice(userId: string, token: string, bundleId: string): Promise<void> {
  const res = await service()
    .from(PUSH_DEVICES_FCM)
    .upsert({ token, user_id: userId, bundle_id: bundleId, updated_at: new Date().toISOString() }, { onConflict: "token" });
  if (res.error) throw new Error(`push register fcm: ${res.error.message}`);
}

export const supabaseFcmStore: FcmStore = {
  async devices(userId) {
    const res = await service().from(PUSH_DEVICES_FCM).select("token,bundle_id").eq("user_id", userId);
    if (res.error) throw new Error(`push fcm devices read: ${res.error.message}`);
    return (res.data ?? []) as FcmDevice[];
  },
  async prune(token) {
    await service().from(PUSH_DEVICES_FCM).delete().eq("token", token);
  },
};

export async function unregisterDevice(userId: string, token: string, platform: PushPlatform = "ios"): Promise<void> {
  const res = await service().from(platform === "android" ? PUSH_DEVICES_FCM : PUSH_DEVICES).delete().eq("user_id", userId).eq("token", token);
  if (res.error) throw new Error(`push unregister: ${res.error.message}`);
}

export const PUSH_BUDGET_MS = 3000;

export function pushCheerToDevices(cheer: { group_id: string; to_id: string; kind: CheerPushKind }, fromName: string): Promise<SendResult | null> {
  return withBudget(
    Promise.all([
      pushCheer(cheer, fromName, { cfg: apnsConfig(), store: supabasePushStore }),
      pushFcmCheer(cheer, fromName, { cfg: fcmConfig(), store: supabaseFcmStore }),
    ]).then(([a, b]) => mergeResults(a, b)),
    PUSH_BUDGET_MS,
  );
}

export function pushStreakToDevices(userId: string, streak: number): Promise<SendResult | null> {
  return withBudget(
    Promise.all([
      pushStreak(userId, streak, { cfg: apnsConfig(), store: supabasePushStore }),
      pushFcmStreak(userId, streak, { cfg: fcmConfig(), store: supabaseFcmStore }),
    ]).then(([a, b]) => mergeResults(a, b)),
    PUSH_BUDGET_MS,
  );
}

async function polyboardApns(userId: string, body: string, matchId: string): Promise<SendResult | null> {
  const cfg = apnsConfig();
  if (!cfg) return null;
  const devices = await supabasePushStore.devices(userId);
  return sendPush(devices, { aps: { alert: { body }, sound: "default", "thread-id": `polyboard:${matchId}` }, polyboard: matchId }, { cfg, prune: supabasePushStore.prune, setEnv: supabasePushStore.setEnv });
}

async function polyboardFcm(userId: string, body: string, matchId: string): Promise<SendResult | null> {
  const cfg = fcmConfig();
  if (!cfg) return null;
  const devices = await supabaseFcmStore.devices(userId);
  return sendFcm(devices, { body, tag: `polyboard:${matchId}`, data: { polyboard: matchId } }, { cfg, prune: supabaseFcmStore.prune });
}

export function pushPolyboardTurn(userId: string, body: string, matchId: string): Promise<SendResult | null> {
  return withBudget(Promise.all([polyboardApns(userId, body, matchId), polyboardFcm(userId, body, matchId)]).then(([a, b]) => mergeResults(a, b)), PUSH_BUDGET_MS);
}
