"use client";

import NewSystem from "../NewSystem";
import HeardAbout from "../HeardAbout";
import Quiz from "../Quiz";
import { useSystems } from "../useSystems";
import styles from "../app.module.css";

export default function NewSystemPage() {
  const { state, create } = useSystems();
  if (state.status === "loading") return <p className={styles.muted} aria-busy="true">Loading your languages</p>;
  const systems = state.status === "ready" ? state.systems : [];
  return (
    <HeardAbout>
      {systems.length === 0 ? (
        <Quiz>
          <NewSystem systems={systems} create={create} />
        </Quiz>
      ) : (
        <NewSystem systems={systems} create={create} />
      )}
    </HeardAbout>
  );
}
