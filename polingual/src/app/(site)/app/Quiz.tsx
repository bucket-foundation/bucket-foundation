"use client";

import { useEffect, useState } from "react";
import { MOTIVATION_AFTER, QUIZ, quizDone, readQuiz, saveQuiz, type QuizAnswers } from "@/lib/app/quiz";
import { onboarding } from "@/lib/funnel";
import type { OnboardingScreen } from "@/lib/funnel-steps";
import { local } from "@/lib/storage";
import styles from "./app.module.css";
import { Button, Card, Meter, Stage } from "@/ui";

function firstOpen(a: QuizAnswers): number {
  const i = QUIZ.findIndex((q) => a[q.id] === undefined);
  return i < 0 ? QUIZ.length : i;
}

export default function Quiz({ children }: { children: React.ReactNode }) {
  const [answers, setAnswers] = useState<QuizAnswers | null>(null);
  const [step, setStep] = useState(0);
  const [pause, setPause] = useState(false);
  useEffect(() => {
    const a = readQuiz(local()) ?? {};
    setAnswers(a);
    setStep(firstOpen(a));
  }, []);
  const done = answers !== null && step >= QUIZ.length;
  useEffect(() => {
    if (answers === null || done) return;
    onboarding(pause ? "motivation" : (`quiz_${QUIZ[step].id}` as OnboardingScreen));
  }, [answers, step, pause, done]);
  useEffect(() => {
    if (done && quizDone(answers)) onboarding("languages");
  }, [done, answers]);

  if (answers === null) return null;
  if (done) return <>{children}</>;

  if (pause) {
    return (
      <Stage ground="paper">
        <Card as="section" className={styles.card} data-testid="motivation">
          <p className={styles.label}>Halfway</p>
          <h1 className={styles.title}>{answers.minutes} minutes a day adds up</h1>
          <p className={styles.body}>Learners who say words out loud from day one remember more of them. Four more questions and your plan is ready.</p>
          <Button onClick={() => setPause(false)} data-testid="motivation-next">Keep going</Button>
        </Card>
      </Stage>
    );
  }

  const q = QUIZ[step];
  function pick(value: string) {
    const next = { ...answers, [q.id]: value };
    saveQuiz(local(), next);
    setAnswers(next);
    if (step + 1 === MOTIVATION_AFTER) setPause(true);
    setStep(step + 1);
  }
  return (
    <Stage ground="paper">
      <Card as="section" className={styles.card} data-testid="quiz" data-question={q.id}>
        <p className={styles.label}>Question {step + 1} of {QUIZ.length}</p>
        <Meter value={step} max={QUIZ.length} label="Quiz progress" />
        <h1 className={styles.title}>{q.title}</h1>
        <div className={styles.row}>
          {q.options.map((o) => (
            <Button key={o.value} variant={answers[q.id] === o.value ? "primary" : "secondary"} size="sm" onClick={() => pick(o.value)} data-testid={`quiz-${q.id}-${o.value}`}>
              {o.label}
            </Button>
          ))}
        </div>
      </Card>
    </Stage>
  );
}
