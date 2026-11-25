import { test } from "node:test";
import assert from "node:assert/strict";
import { firstWord, lessonLimit, markPlanSeen, planDue, planFor, QUIZ, QUIZ_KEY, quizDone, readQuiz, saveQuiz } from "./quiz";
import { ONBOARDING_SCREENS } from "../funnel-steps";

function store(init: Record<string, string> = {}) {
  const m = new Map(Object.entries(init));
  return { getItem: (k: string) => m.get(k) ?? null, setItem: (k: string, v: string) => void m.set(k, v) };
}

const full = { reason: "travel", deadline: "3", minutes: "15", level: "new", days: "5", time: "evening", focus: "speak", tried: "apps" };

test("quiz has 8 questions and every one has a funnel screen", () => {
  assert.equal(QUIZ.length, 8);
  for (const q of QUIZ) assert.ok((ONBOARDING_SCREENS as readonly string[]).includes(`quiz_${q.id}`));
  for (const s of ["motivation", "plan", "micro_lesson"]) assert.ok((ONBOARDING_SCREENS as readonly string[]).includes(s));
});

test("answers round-trip and unknown values drop", () => {
  const s = store();
  saveQuiz(s, { ...full });
  assert.deepEqual(readQuiz(s), full);
  assert.equal(quizDone(readQuiz(s)), true);
  assert.deepEqual(readQuiz(store({ [QUIZ_KEY]: JSON.stringify({ minutes: "99", reason: "work" }) })), { reason: "work" });
  assert.equal(readQuiz(store({ [QUIZ_KEY]: "{bad" })), null);
});

test("plan is due once after a full quiz", () => {
  const s = store({ [QUIZ_KEY]: JSON.stringify(full) });
  assert.equal(planDue(s), true);
  markPlanSeen(s);
  assert.equal(planDue(s), false);
  assert.equal(planDue(store()), false);
});

test("first lesson length follows daily minutes", () => {
  assert.equal(lessonLimit({ minutes: "5" }), 20);
  assert.equal(lessonLimit({ minutes: "20" }), 80);
  assert.equal(lessonLimit(null), undefined);
});

test("plan echoes the answers", () => {
  const p = planFor(full, ["Spanish", "French"]);
  assert.equal(p.goal, "Hold a short conversation in Spanish and French in 3 months");
  assert.equal(p.schedule, "15 minutes, 5 days a week, evening");
  assert.equal(p.reason, "Travel");
  assert.equal(p.weeks, 13);
  assert.equal(p.words, 5 * 2 * 5 * 13);
  assert.equal(planFor({ ...full, deadline: "none" }, ["Spanish"]).weeks, null);
});

test("first word is the lowest tier single word", () => {
  const items = [{ tier: 2, forms: { en: "dog", es: "perro" } }, { tier: 1, forms: { en: "good morning", es: "buenos días" } }, { tier: 1, forms: { en: "water", es: "agua" } }];
  assert.deepEqual(firstWord(items, "en", "es"), { word: "agua", meaning: "water" });
  assert.equal(firstWord([], "en", "es"), null);
});
