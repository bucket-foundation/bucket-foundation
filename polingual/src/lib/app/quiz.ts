import { NEW_PER_LANG_PER_DAY } from "@academy/lang-systems";

export const QUIZ_KEY = "pl.quiz";
export const PLAN_KEY = "pl.plan-seen";

export const QUIZ_IDS = ["reason", "deadline", "minutes", "level", "days", "time", "focus", "tried"] as const;
export type QuizId = (typeof QUIZ_IDS)[number];
export type QuizAnswers = Partial<Record<QuizId, string>>;
export type QuizQuestion = { id: QuizId; title: string; options: { value: string; label: string }[] };

export const QUIZ: readonly QuizQuestion[] = [
  { id: "reason", title: "Why are you learning?", options: [
    { value: "travel", label: "Travel" }, { value: "family", label: "Family and friends" }, { value: "work", label: "Work" },
    { value: "school", label: "School" }, { value: "culture", label: "Books, film and music" }, { value: "brain", label: "Keep my mind sharp" },
  ] },
  { id: "deadline", title: "When do you want to hold a conversation?", options: [
    { value: "1", label: "In 1 month" }, { value: "3", label: "In 3 months" }, { value: "6", label: "In 6 months" },
    { value: "12", label: "In a year" }, { value: "none", label: "No date, I am in it for good" },
  ] },
  { id: "minutes", title: "How many minutes a day can you give?", options: [
    { value: "5", label: "5 minutes" }, { value: "10", label: "10 minutes" }, { value: "15", label: "15 minutes" }, { value: "20", label: "20 minutes" },
  ] },
  { id: "level", title: "How much do you know already?", options: [
    { value: "new", label: "Nothing yet" }, { value: "words", label: "A few words" }, { value: "basics", label: "Simple sentences" }, { value: "talk", label: "I can hold a short chat" },
  ] },
  { id: "days", title: "How many days a week will you study?", options: [
    { value: "3", label: "3 days" }, { value: "5", label: "5 days" }, { value: "7", label: "Every day" },
  ] },
  { id: "time", title: "When in the day will you study?", options: [
    { value: "morning", label: "Morning" }, { value: "lunch", label: "Lunch break" }, { value: "evening", label: "Evening" }, { value: "bed", label: "Before bed" },
  ] },
  { id: "focus", title: "What do you want to get good at first?", options: [
    { value: "speak", label: "Speaking" }, { value: "listen", label: "Listening" }, { value: "read", label: "Reading" }, { value: "all", label: "A bit of each" },
  ] },
  { id: "tried", title: "Have you studied a language before?", options: [
    { value: "never", label: "This is my first" }, { value: "apps", label: "With other apps" }, { value: "class", label: "In a class" }, { value: "abroad", label: "Living abroad" },
  ] },
];

export const MOTIVATION_AFTER = 4;

type Store = Pick<Storage, "getItem" | "setItem">;

export function readQuiz(store: Pick<Storage, "getItem"> | null): QuizAnswers | null {
  try {
    const raw = JSON.parse(store?.getItem(QUIZ_KEY) || "null") as unknown;
    if (!raw || typeof raw !== "object") return null;
    const out: QuizAnswers = {};
    for (const q of QUIZ) {
      const v = (raw as Record<string, unknown>)[q.id];
      if (typeof v === "string" && q.options.some((o) => o.value === v)) out[q.id] = v;
    }
    return out;
  } catch {
    return null;
  }
}

export function quizDone(answers: QuizAnswers | null): boolean {
  return !!answers && QUIZ.every((q) => answers[q.id] !== undefined);
}

export function saveQuiz(store: Store | null, answers: QuizAnswers): void {
  try {
    store?.setItem(QUIZ_KEY, JSON.stringify(answers));
  } catch {}
}

export function planDue(store: Pick<Storage, "getItem"> | null): boolean {
  try {
    return quizDone(readQuiz(store)) && store?.getItem(PLAN_KEY) !== "1";
  } catch {
    return false;
  }
}

export function markPlanSeen(store: Store | null): void {
  try {
    store?.setItem(PLAN_KEY, "1");
  } catch {}
}

export const EXERCISES_PER_MINUTE = 4;
export const DEFAULT_MINUTES = 10;

export function dailyMinutes(answers: QuizAnswers | null): number {
  const m = Number(answers?.minutes);
  return Number.isFinite(m) && m > 0 ? m : DEFAULT_MINUTES;
}

export function lessonLimit(answers: QuizAnswers | null): number | undefined {
  return answers?.minutes ? dailyMinutes(answers) * EXERCISES_PER_MINUTE : undefined;
}

function label(id: QuizId, value: string | undefined): string {
  return QUIZ.find((q) => q.id === id)?.options.find((o) => o.value === value)?.label ?? "";
}

export type Plan = { goal: string; schedule: string; words: number; weeks: number | null; focus: string; reason: string; start: string };

export function planFor(answers: QuizAnswers, languages: string[]): Plan {
  const minutes = dailyMinutes(answers);
  const days = Number(answers.days) || 5;
  const months = Number(answers.deadline);
  const weeks = Number.isFinite(months) && months > 0 ? Math.round(months * 4.33) : null;
  const perWeek = NEW_PER_LANG_PER_DAY * Math.max(1, languages.length) * days;
  const words = perWeek * (weeks ?? 12);
  const list = languages.length > 1 ? `${languages.slice(0, -1).join(", ")} and ${languages[languages.length - 1]}` : languages[0] ?? "your language";
  const start = answers.level === "new" || answers.level === "words" ? "the first words" : "the words placement left open";
  return {
    goal: weeks ? `Hold a short conversation in ${list} in ${label("deadline", answers.deadline).replace(/^In /, "")}` : `Hold a short conversation in ${list}`,
    schedule: `${minutes} minutes, ${days === 7 ? "every day" : `${days} days a week`}, ${label("time", answers.time).toLowerCase()}`,
    words,
    weeks,
    focus: label("focus", answers.focus),
    reason: label("reason", answers.reason),
    start,
  };
}

export function firstWord(items: readonly { tier: number; forms: Record<string, string> }[], root: string, lang: string): { word: string; meaning: string } | null {
  let best: { tier: number; word: string; meaning: string } | null = null;
  for (const it of items) {
    const word = it.forms[lang];
    const meaning = it.forms[root];
    if (!word || !meaning || word.includes(" ")) continue;
    if (!best || it.tier < best.tier) best = { tier: it.tier, word, meaning };
  }
  return best ? { word: best.word, meaning: best.meaning } : null;
}
