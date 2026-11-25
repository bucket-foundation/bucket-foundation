"use client";

import { langName, type LangSystem } from "@academy/lang-systems";
import { levelLabel } from "@academy/placement-cefr";
import { useLangSystem } from "@learn/languages/useLangSystem";
import { useCefrPlacement } from "@learn/languages/useCefrPlacement";
import LangExercise from "@learn/languages/LangExercise";
import { appHref } from "@/lib/app/systems";
import { onboarding } from "@/lib/funnel";
import { useEffect, useState } from "react";
import { planDue } from "@/lib/app/quiz";
import { local } from "@/lib/storage";
import styles from "../../app.module.css";
import { Button, ButtonLink, Card, Stage } from "@/ui";

type PlacementResult = NonNullable<ReturnType<typeof useCefrPlacement>["result"]>;

function PlacementDone({ h, system, lang, result, asked }: { h: ReturnType<typeof useLangSystem>; system: LangSystem; lang: string; result: PlacementResult; asked: number }) {
  const nextLang = system.targets.find((t) => t !== lang && system.placement[t] === undefined);
  const known = result.placeIds.length;
  const level = levelLabel(result);
  const [plan, setPlan] = useState(false);
  useEffect(() => setPlan(planDue(local())), []);
  return (
    <Stage ground="paper">
      <Card as="section" className={styles.card} data-testid="placement-done" data-level={result.level}>
        <p className={styles.label}>Placement · {langName(lang)}</p>
        <h1 className={styles.title}>Level {level}</h1>
        <p className={styles.body}>
          {asked} questions. {known ? `${known} words you got right start as known.` : "You start from the first words."}
          {result.mapping === "none" ? " This language has no CEFR exam, so the level is a Polingual band." : " Levels map Polingual word bands to CEFR. No exam has checked them yet."}
        </p>
        <ul className={styles.bands} data-testid="bands">
          {result.bands.map((b) => (
            <li key={b.band}>
              {b.band}: {b.right} of {b.asked} right, {b.passed ? "passed" : "not passed"}
            </li>
          ))}
        </ul>
        {h.saveState === "local-only" || h.saveState === "failed" ? <p className={styles.small}>Saved on this device. It syncs when the connection comes back.</p> : null}
        <div className={styles.row}>
          {nextLang ? (
            <ButtonLink href={appHref.place(system.id, nextLang)}>Place {langName(nextLang)}</ButtonLink>
          ) : (
            plan ? <ButtonLink href={appHref.plan(system.id)} data-testid="see-plan">See your plan</ButtonLink> : <ButtonLink href={appHref.study(system.id)}>Start today</ButtonLink>
          )}
          <ButtonLink variant="ghost" size="md" href={appHref.home}>Your systems</ButtonLink>
        </div>
      </Card>
    </Stage>
  );
}

export default function Placement({ systemId, lang: requested }: { systemId: string; lang: string | null }) {
  const h = useLangSystem(systemId);
  const run = useCefrPlacement(h, requested);
  useEffect(() => onboarding("placement"), []);
  const { system } = h;

  if (h.status === "loading") return <Stage ground="paper"><p className={styles.muted} aria-busy="true">Loading placement</p></Stage>;
  if (h.status === "error") return <Stage ground="paper"><p className={styles.error}>Placement did not load. Reload the page to try again.</p></Stage>;
  if (!system || !run.lang) {
    return (
      <Stage ground="paper">
      <Card as="section" className={styles.card}>
        <h1 className={styles.title}>No such language system</h1>
        <ButtonLink variant="ghost" size="md" href={appHref.home}>Your systems</ButtonLink>
      </Card>
      </Stage>
    );
  }
  const lang = run.lang;

  if (run.result) return <PlacementDone h={h} system={system} lang={lang} result={run.result} asked={run.answers.length} />;

  if (!run.question) return <Stage ground="paper"><p className={styles.muted} aria-busy="true">Picking the next question</p></Stage>;

  return (
    <Stage ground="paper">
    <Card as="section" className={`${styles.card} ${styles.wide}`} data-testid="placement">
      <p className={styles.label}>Placement · {langName(system.root)} to {langName(lang)}</p>
      <p className={styles.small} data-testid="counter">Question {run.answers.length + 1} · level {run.band}</p>
      <div className={styles.exercise}>
        <LangExercise key={`${run.answers.length}`} ex={run.question.ex} optionReadings={run.readings} onDone={(r) => run.answer(r.every((x) => x.rating > 1))} />
      </div>
      <Button variant="quiet" size="sm" onClick={() => run.answer(false)} data-testid="skip">
        I do not know
      </Button>
    </Card>
    </Stage>
  );
}
