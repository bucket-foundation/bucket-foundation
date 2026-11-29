import { dayKey, type EngineState } from "@academy/engine";
import { DAY_MS } from "@academy/fsrs";

const STREAK_GOAL = 100;
export const FREE_FREEZES = 2;
export const FREEZE_MILESTONE = 7;

export interface StreakCard {
  day: number;
  goal: number;
  studiedToday: boolean;
  complete: boolean;
  label: string;
  freezes: number;
}

export interface LiveStreak {
  streak: number;
  studiedToday: boolean;
  freezes: number;
}

function dayIndex(day: string): number {
  const [y, m, d] = day.split("-").map(Number);
  return Math.round(Date.UTC(y, m - 1, d) / DAY_MS);
}

export function freezeStreak(days: readonly string[], today: string): LiveStreak {
  const t = dayIndex(today);
  const sorted = [...new Set(days.map(dayIndex))].filter((d) => Number.isFinite(d) && d <= t).sort((a, b) => a - b);
  let streak = 0;
  let freezes = FREE_FREEZES;
  let prev = 0;
  for (const d of sorted) {
    const missed = d - prev - 1;
    if (streak > 0 && missed <= freezes) {
      freezes -= missed;
      streak += 1;
      if (streak % FREEZE_MILESTONE === 0) freezes = FREE_FREEZES;
    } else {
      streak = 1;
      freezes = FREE_FREEZES;
    }
    prev = d;
  }
  if (streak === 0) return { streak: 0, studiedToday: false, freezes: FREE_FREEZES };
  const studiedToday = prev === t;
  const missedNow = studiedToday ? 0 : t - prev - 1;
  if (missedNow > freezes) return { streak: 0, studiedToday: false, freezes: FREE_FREEZES };
  return { streak, studiedToday, freezes: freezes - missedNow };
}

export function liveStreak(stats: EngineState["stats"], now: number): LiveStreak {
  const days = Object.keys(stats.history ?? {});
  if (days.length > 0) return freezeStreak(stats.lastStudyDay ? [...days, stats.lastStudyDay] : days, dayKey(now));
  const today = dayKey(now);
  const yesterday = dayKey(now - DAY_MS);
  if (stats.lastStudyDay === today) return { streak: stats.streak || 0, studiedToday: true, freezes: FREE_FREEZES };
  if (stats.lastStudyDay === yesterday) return { streak: stats.streak || 0, studiedToday: false, freezes: FREE_FREEZES };
  return { streak: 0, studiedToday: false, freezes: FREE_FREEZES };
}

export function streakCard(states: EngineState[], now: number, inputDays: readonly string[] = []): StreakCard {
  const studyDays = states.flatMap((s) => Object.keys(s.stats.history));
  let best: LiveStreak = inputDays.length ? freezeStreak([...studyDays, ...inputDays], dayKey(now)) : { streak: 0, studiedToday: false, freezes: FREE_FREEZES };
  for (const s of states) {
    const live = liveStreak(s.stats, now);
    if (live.streak > best.streak || (live.streak === best.streak && live.studiedToday)) best = live;
  }
  const day = Math.min(best.streak, STREAK_GOAL);
  return { day, goal: STREAK_GOAL, studiedToday: best.studiedToday, complete: best.streak >= STREAK_GOAL, label: `Day ${day} of ${STREAK_GOAL}`, freezes: best.freezes };
}
