import Link from "next/link";
import { KIND_LABEL, LOBBY_GUIDES, PLAY_GUIDES, playGuide, playGuidePath, type PlayKind } from "@/lib/play-guides";
import styles from "./play.module.css";

const KINDS: PlayKind[] = ["daily", "solo", "party"];

export default function GameGuide({ slug }: { slug: string }) {
  const guide = playGuide(slug);
  const others = PLAY_GUIDES.filter((g) => g.slug !== slug && g.kind === guide.kind).slice(0, 4);
  const more = others.length >= 2 ? others : PLAY_GUIDES.filter((g) => g.slug !== slug).slice(0, 4);
  return (
    <section className={styles.guide} data-testid="game-guide" aria-labelledby="game-guide-title">
      <h2 id="game-guide-title" className={styles.guideTitle}>How to play {guide.name}</h2>
      <p>{guide.intro}</p>
      <ol className={styles.guideSteps}>
        {guide.steps.map((step) => <li key={step}>{step}</li>)}
      </ol>
      <h2 className={styles.guideTitle}>What you practice</h2>
      <p>{guide.practice}</p>
      <h2 className={styles.guideTitle}>More games</h2>
      <ul className={styles.guideMore}>
        {more.map((g) => (
          <li key={g.slug}><Link prefetch={false} href={playGuidePath(g)}>{g.name}</Link>: {g.description}</li>
        ))}
        <li><Link prefetch={false} href="/play">All Polingual games</Link></li>
      </ul>
    </section>
  );
}

export function PlayIndex() {
  return (
    <section className={styles.guide} data-testid="play-index" aria-labelledby="play-index-title">
      <h2 id="play-index-title" className={styles.guideTitle}>Free language games</h2>
      <p>Polingual games run in a browser on a phone or a computer, and inside the Polingual app. Every game is free and draws on the Polingual word list: one meaning in up to 29 languages, each word in its own script. You need no account to play. Pick a nickname, choose your languages and start.</p>
      <p>Free players see ads between games. Polingual subscribers play without ads.</p>
      {KINDS.map((kind) => (
        <div key={kind}>
          <h3 className={styles.guideKind}>{KIND_LABEL[kind]}</h3>
          <ul className={styles.guideMore}>
            {PLAY_GUIDES.filter((g) => g.kind === kind).map((g) => (
              <li key={g.slug}><Link prefetch={false} href={playGuidePath(g)}>{g.name}</Link>: {g.description}</li>
            ))}
          </ul>
        </div>
      ))}
      <h3 className={styles.guideKind}>Games with friends</h3>
      <p>Lobby games run live for a group. One player starts a lobby and shares its room code, and the others join from the app or a browser.</p>
      <ul className={styles.guideMore}>
        {LOBBY_GUIDES.map((g) => <li key={g.name}><b>{g.name}</b>: {g.body}</li>)}
      </ul>
      <h3 className={styles.guideKind}>Learn the words you meet</h3>
      <p>Every word in the games has a page with its forms, scripts and pronunciations. Browse them in the <Link prefetch={false} href="/word">word list</Link>, or read the <Link prefetch={false} href="/learn">guides</Link> on studying several languages at once.</p>
    </section>
  );
}
