import lc from "@/components/academy/light.module.css";

export interface TopicMark {
  name: string;
  covered?: boolean;
}

export default function TopicList({ topics }: { topics: TopicMark[] }) {
  return (
    <ul className={lc.tl}>
      {topics.map((t) => (
        <li key={t.name} className={t.covered ? lc.tc : undefined}>
          {t.name}
          {t.covered !== undefined && <span className="sr-only">{t.covered ? ", covered by Bucket" : ", not yet covered"}</span>}
        </li>
      ))}
    </ul>
  );
}
