export interface HolidaySeason {
  start: string;
  end: string;
}

export const HOLIDAY_ENV = "POLINGUAL_HOLIDAY_DATE";

export function holidaySeason(at: Date | number): HolidaySeason | null {
  const d = new Date(at);
  if (!Number.isFinite(d.getTime())) return null;
  const y = d.getUTCFullYear();
  const m = d.getUTCMonth();
  const startYear = m === 11 ? y : m === 0 && d.getUTCDate() <= 6 ? y - 1 : null;
  if (startYear === null) return null;
  return { start: `${startYear}-12-01T00:00:00.000Z`, end: `${startYear + 1}-01-07T00:00:00.000Z` };
}

export function holidayNow(env: Record<string, string | undefined> = process.env, now: number = Date.now()): number {
  const raw = env[HOLIDAY_ENV]?.trim();
  const at = raw ? Date.parse(raw) : NaN;
  return Number.isFinite(at) ? at : now;
}

export function currentHolidaySeason(env: Record<string, string | undefined> = process.env, now: number = Date.now()): HolidaySeason | null {
  return holidaySeason(holidayNow(env, now));
}
