import { test } from "node:test";
import assert from "node:assert/strict";
import { dayKey, normalizeState } from "@academy/engine";
import { DAY_MS } from "@academy/fsrs";
import { freezeStreak, liveStreak, streakCard } from "./streak";

const NOW = new Date(2027, 2, 10, 12).getTime();
const st = (streak: number, daysAgo: number | null) => {
  const s = normalizeState(null);
  s.stats.streak = streak;
  s.stats.lastStudyDay = daysAgo === null ? null : dayKey(NOW - daysAgo * DAY_MS);
  return s;
};

test("liveStreak holds through yesterday and resets after a missed day", () => {
  assert.deepEqual(liveStreak(st(5, 0).stats, NOW), { streak: 5, studiedToday: true, freezes: 2 });
  assert.deepEqual(liveStreak(st(5, 1).stats, NOW), { streak: 5, studiedToday: false, freezes: 2 });
  assert.deepEqual(liveStreak(st(5, 2).stats, NOW), { streak: 0, studiedToday: false, freezes: 2 });
  assert.deepEqual(liveStreak(st(0, null).stats, NOW), { streak: 0, studiedToday: false, freezes: 2 });
});

test("streakCard reads Day N of 100 from the best live system and caps at 100", () => {
  assert.equal(streakCard([], NOW).label, "Day 0 of 100");
  const c = streakCard([st(3, 1), st(12, 0), st(40, 3)], NOW);
  assert.equal(c.label, "Day 12 of 100");
  assert.equal(c.studiedToday, true);
  const done = streakCard([st(130, 0)], NOW);
  assert.equal(done.label, "Day 100 of 100");
  assert.equal(done.complete, true);
});

test("a day with 5 minutes of input joins the study days in the streak", () => {
  const s = normalizeState(null);
  s.stats.history[dayKey(NOW - 2 * DAY_MS)] = { new: 1, reviews: 0 };
  const input = [dayKey(NOW - DAY_MS), dayKey(NOW)];
  const c = streakCard([s], NOW, input);
  assert.equal(c.label, "Day 3 of 100");
  assert.equal(c.studiedToday, true);
  assert.equal(streakCard([s], NOW, [dayKey(NOW)]).label, "Day 2 of 100");
});

test("freezeStreak grants two freezes at streak start and spends one per missed day", () => {
  assert.deepEqual(freezeStreak([], "2027-03-10"), { streak: 0, studiedToday: false, freezes: 2 });
  assert.deepEqual(freezeStreak(["2027-03-08", "2027-03-09", "2027-03-10"], "2027-03-10"), { streak: 3, studiedToday: true, freezes: 2 });
  assert.deepEqual(freezeStreak(["2027-03-06", "2027-03-08", "2027-03-10"], "2027-03-10"), { streak: 3, studiedToday: true, freezes: 0 });
  assert.deepEqual(freezeStreak(["2027-03-07"], "2027-03-10"), { streak: 1, studiedToday: false, freezes: 0 });
  assert.deepEqual(freezeStreak(["2027-03-06"], "2027-03-10"), { streak: 0, studiedToday: false, freezes: 2 });
  assert.deepEqual(freezeStreak(["2027-03-01", "2027-03-05", "2027-03-06"], "2027-03-06"), { streak: 2, studiedToday: true, freezes: 2 });
  const week = ["2027-03-01", "2027-03-03", "2027-03-05", "2027-03-06", "2027-03-07", "2027-03-08", "2027-03-09"];
  assert.deepEqual(freezeStreak(week, "2027-03-09"), { streak: 7, studiedToday: true, freezes: 2 });
  assert.deepEqual(freezeStreak(week.slice(0, 6), "2027-03-08"), { streak: 6, studiedToday: true, freezes: 0 });
});

test("liveStreak reads study history so a frozen day keeps the streak", () => {
  const s = normalizeState(null);
  for (const ago of [4, 3, 1]) s.stats.history[dayKey(NOW - ago * DAY_MS)] = { new: 1, reviews: 0 };
  s.stats.lastStudyDay = dayKey(NOW - DAY_MS);
  s.stats.streak = 1;
  assert.deepEqual(liveStreak(s.stats, NOW), { streak: 3, studiedToday: false, freezes: 1 });
});
