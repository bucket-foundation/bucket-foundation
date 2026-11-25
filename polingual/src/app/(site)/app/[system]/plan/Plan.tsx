"use client";

import { useEffect, useState } from "react";
import { langName, judgeTyped, type Verdict } from "@academy/lang-systems";
import { listenOnce, recognitionSupported, speak } from "@academy/lang-client";
import { useLangSystem } from "@learn/languages/useLangSystem";
import { appHref } from "@/lib/app/systems";
import { firstWord, markPlanSeen, planFor, readQuiz, type QuizAnswers } from "@/lib/app/quiz";
import { markFirstLesson } from "@/lib/app/first-lesson";
import { onboarding, track } from "@/lib/funnel";
import { local } from "@/lib/storage";
import styles from "../../app.module.css";
import { Button, ButtonLink, Card, Input, Stage } from "@/ui";

function PlanCard({ answers, langs, onCommit }: { answers: QuizAnswers; langs: string[]; onCommit: () => void }) {
  const p = planFor(answers, langs);
  return (
    <Card as="section" className={styles.card} data-testid="plan-screen">
      <p className={styles.label}>Your plan</p>
      <h1 className={styles.title}>{p.goal}</h1>
      <ul className={styles.body} data-testid="plan-lines">
        <li>Why: {p.reason}</li>
        <li>Daily: {p.schedule}</li>
        <li>First focus: {p.focus}</li>
        <li data-testid="plan-words">{p.weeks ? `About ${p.words} words by your date` : `About ${p.words} words in 12 weeks`}</li>
        <li>You start from {p.start}</li>
      </ul>
      <Button onClick={onCommit} data-testid="commit-goal">Commit to my goal</Button>
    </Card>
  );
}

function MicroLesson({ word, meaning, lang, onDone }: { word: string; meaning: string; lang: string; onDone: () => void }) {
  const [typed, setTyped] = useState("");
  const [verdict, setVerdict] = useState<Verdict | null>(null);
  const [listening, setListening] = useState(false);
  const [mic, setMic] = useState(false);
  useEffect(() => {
    setMic(recognitionSupported());
    speak(word, lang);
  }, [word, lang]);
  async function say() {
    setListening(true);
    const heard = await listenOnce(lang);
    setListening(false);
    const best = heard.map((h) => judgeTyped(h, word, lang)).find((v) => v !== "wrong") ?? "wrong";
    setVerdict(best);
  }
  return (
    <Card as="section" className={styles.card} data-testid="micro-lesson">
      <p className={styles.label}>Your first word · {langName(lang)}</p>
      <h1 className={styles.title} lang={lang}>{word}</h1>
      <p className={styles.body}>It means {meaning}. Listen, then say it or type it.</p>
      <div className={styles.row}>
        <Button variant="secondary" size="sm" onClick={() => speak(word, lang)} data-testid="micro-hear">Hear it</Button>
        {mic ? <Button variant="secondary" size="sm" disabled={listening} onClick={() => void say()} data-testid="micro-say">{listening ? "Listening" : "Say it"}</Button> : null}
      </div>
      <form className={styles.row} onSubmit={(e) => { e.preventDefault(); setVerdict(judgeTyped(typed, word, lang)); }}>
        <Input value={typed} onChange={(e) => setTyped(e.target.value)} lang={lang} aria-label={`Type ${word}`} data-testid="micro-input" />
        <Button type="submit" size="sm" disabled={!typed.trim()} data-testid="micro-check">Check</Button>
      </form>
      {verdict === "wrong" ? <p className={styles.small} role="alert" data-testid="micro-verdict">Close. Hear it once more and try again.</p> : null}
      {verdict && verdict !== "wrong" ? (
        <>
          <p className={styles.small} role="status" data-testid="micro-verdict">You got it. That is word one of your plan.</p>
          <Button onClick={onDone} data-testid="micro-done">Continue</Button>
        </>
      ) : null}
      <Button variant="quiet" size="sm" onClick={onDone} data-testid="micro-skip">Skip for now</Button>
    </Card>
  );
}

export default function Plan({ systemId }: { systemId: string }) {
  const h = useLangSystem(systemId);
  const [answers, setAnswers] = useState<QuizAnswers | null>(null);
  const [stage, setStage] = useState<"plan" | "lesson" | "done">("plan");
  useEffect(() => setAnswers(readQuiz(local()) ?? {}), []);
  useEffect(() => {
    if (stage !== "done") onboarding(stage === "plan" ? "plan" : "micro_lesson");
  }, [stage]);
  const { system, corpus } = h;

  if (h.status === "loading" || answers === null) return <Stage ground="paper"><p className={styles.muted} aria-busy="true">Building your plan</p></Stage>;
  if (!system) {
    return (
      <Stage ground="paper">
        <Card as="section" className={styles.card}>
          <h1 className={styles.title}>No such language system</h1>
          <ButtonLink variant="ghost" size="md" href={appHref.home}>Your systems</ButtonLink>
        </Card>
      </Stage>
    );
  }
  const lang = system.targets[0];
  const first = corpus ? firstWord(corpus.items, system.root, lang) : null;

  function finish() {
    markPlanSeen(local());
    track("first_lesson");
    markFirstLesson();
    setStage("done");
  }

  return (
    <Stage ground="paper">
      {stage === "plan" ? <PlanCard answers={answers} langs={system.targets.map(langName)} onCommit={() => (first ? setStage("lesson") : finish())} /> : null}
      {stage === "lesson" && first ? <MicroLesson word={first.word} meaning={first.meaning} lang={lang} onDone={finish} /> : null}
      {stage === "done" ? (
        <Card as="section" className={styles.card} data-testid="plan-done">
          <h1 className={styles.title}>Your plan is set</h1>
          <ButtonLink href={appHref.study(system.id)}>Start today</ButtonLink>
        </Card>
      ) : null}
    </Stage>
  );
}
