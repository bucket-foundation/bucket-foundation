import type { SupabaseClient } from "@supabase/supabase-js";
import { getBrowserSupabase } from "@bucket-foundation/academy-shared/src/lib/supabase/browser";

export function getSupabase(): SupabaseClient {
  return getBrowserSupabase();
}

export const supabase: SupabaseClient = new Proxy({} as SupabaseClient, {
  get(_t, prop: string | symbol) {
    const real = getSupabase() as unknown as Record<string | symbol, unknown>;
    const value = real[prop];
    return typeof value === "function" ? (value as (...args: unknown[]) => unknown).bind(real) : value;
  },
});
