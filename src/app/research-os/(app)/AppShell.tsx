"use client";

import Link from "next/link";
import { usePathname, useRouter } from "next/navigation";
import { useEffect, useState, type MouseEvent, type ReactNode } from "react";
import { useAccountGate } from "@/components/auth/AccountGate";
import { isGuestPath } from "@/lib/auth/paths";
import { trackOpenOnce } from "@/lib/analytics/funnel";
import SearchPalette from "./SearchPalette";
import WorkQuiz from "./quiz/WorkQuiz";
import { inLaunchScope } from "@/lib/research-os/launch-scope";
import { RESEARCH_PREFIX, researchHref } from "@bucket-foundation/academy-shared/src/lib/research-host";

export interface ShellUser {
  email: string | null;
  handle: string | null;
  staff: boolean;
}

interface Item {
  href: string;
  label: string;
  hint: string;
  match: string[];
}

const LEARN: Item[] = [
  { href: "/research-os/home", label: "Home", hint: "today, your path, your classes", match: ["/research-os/home"] },
  { href: "/research-os/workspace", label: "Workspace", hint: "any node: find, quote, check, produce", match: ["/research-os/workspace", "/research-os/n"] },
  { href: "/research-os/learn", label: "Learn", hint: "lessons and recall", match: ["/research-os/learn"] },
  { href: "/research-os/import", label: "Import", hint: "bring a file in", match: ["/research-os/import"] },
  { href: "/research-os/map", label: "Map", hint: "the graph, the globe", match: ["/research-os/map"] },
  { href: "/research-os/primes", label: "Primes", hint: "what the graph rests on", match: ["/research-os/primes"] },
  { href: "/research-os/attend", label: "Attention", hint: "rank the graph by shared primes", match: ["/research-os/attend"] },
  { href: "/research-os/nsm", label: "Semantic primes", hint: "the 65 meanings every language has", match: ["/research-os/nsm"] },
  { href: "/research-os/software", label: "Software", hint: "what each science runs, and how we reach it", match: ["/research-os/software"] },
  { href: "/research-os/solvability", label: "Solvability", hint: "open problems by level, proof and market", match: ["/research-os/solvability"] },
  { href: "/research-os/productions", label: "Productions", hint: "drafts, submitted, accepted", match: ["/research-os/productions"] },
  { href: "/research-os/profile", label: "Profile", hint: "levels, consent, privacy", match: ["/research-os/profile"] },
  { href: "/research-os/quiz", label: "Work quiz", hint: "surprise questions from our own work", match: ["/research-os/quiz"] },
];

const TEACH: Item[] = [
  { href: "/research-os/class", label: "Class", hint: "learners, assignments, overrides", match: ["/research-os/class"] },
  { href: "/research-os/review", label: "Review", hint: "productions waiting on you", match: ["/research-os/review"] },
  { href: "/research-os/nsm/review", label: "Semantic links", hint: "science primes to NSM primes", match: ["/research-os/nsm/review"] },
  { href: "/research-os/merges", label: "Duplicates", hint: "one concept listed twice: merge or keep", match: ["/research-os/merges"] },
  { href: "/research-os/roster", label: "Roster", hint: "members and consent", match: ["/research-os/roster"] },
  { href: "/research-os/edges", label: "Edges", hint: "proposed graph links", match: ["/research-os/edges"] },
  { href: "/research-os/status", label: "Status", hint: "engine, tutor model, builds", match: ["/research-os/status"] },
  { href: "/research-os/patents", label: "Patents", hint: "the design and its slices", match: ["/research-os/patents"] },
  { href: "/research-os/roadmap", label: "Roadmap", hint: "what ships next, and what waits", match: ["/research-os/roadmap"] },
];

function isOn(item: Item, pathname: string): boolean {
  return item.match.some((p) => pathname === p || pathname.startsWith(p + "/"));
}

export default function AppShell({ user, host, children }: { user: ShellUser | null; host: string | null; children: ReactNode }) {
  const raw = usePathname() || "/research-os/home";
  const pathname = raw.startsWith(RESEARCH_PREFIX) ? raw : RESEARCH_PREFIX + (raw === "/" ? "" : raw);
  const href = (p: string) => researchHref(p, host);
  const staff = user?.staff ?? false;
  const groups: { title: string; items: Item[] }[] = [{ title: "learn", items: staff ? LEARN : LEARN.filter((it) => inLaunchScope(it.href)) }];
  if (staff) groups.push({ title: "teach", items: TEACH });
  const all = groups.flatMap((g) => g.items);
  const name = user ? user.handle || (user.email ? user.email.split("@")[0] : "you") : null;
  const router = useRouter();
  const { requireAccount, openSignIn } = useAccountGate();
  const gated = (target: string) => (e: MouseEvent<HTMLAnchorElement>) => {
    if (user || isGuestPath(target) || e.metaKey || e.ctrlKey || e.shiftKey || e.button !== 0) return;
    e.preventDefault();
    requireAccount(() => router.push(href(target)));
  };
  const [searchOpen, setSearchOpen] = useState(false);
  useEffect(() => {
    trackOpenOnce({ guest: !user, path: pathname });
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, []);
  useEffect(() => {
    const onKey = (e: KeyboardEvent) => {
      if ((e.metaKey || e.ctrlKey) && e.key.toLowerCase() === "k") {
        e.preventDefault();
        setSearchOpen((o) => !o);
      }
    };
    window.addEventListener("keydown", onKey);
    return () => window.removeEventListener("keydown", onKey);
  }, []);

  return (
    <div className="stone-bone grain min-h-screen">
      <nav aria-label="Research OS" className="md:hidden sticky top-[58px] z-30 border-b border-[color:var(--hairline)] bg-[color:var(--bone)]/90 backdrop-blur-[2px]">
        <div className="flex items-center gap-1 overflow-x-auto px-2">
          <button type="button" onClick={() => setSearchOpen(true)} className="small-caps text-[10px] tracking-[0.18em] px-3 py-3 whitespace-nowrap min-h-[44px] text-[color:var(--basalt-3)]">
            search
          </button>
          {all.map((it) => {
            const on = isOn(it, pathname);
            return (
              <Link
                key={it.href}
                href={href(it.href)}
                onClick={gated(it.href)}
                aria-current={on ? "page" : undefined}
                className={
                  "small-caps text-[10px] tracking-[0.18em] px-3 py-3 whitespace-nowrap border-b-2 min-h-[44px] inline-flex items-center " +
                  (on ? "border-[color:var(--gold)] text-[color:var(--basalt)]" : "border-transparent text-[color:var(--basalt-3)]")
                }
              >
                {it.label}
              </Link>
            );
          })}
        </div>
      </nav>

      <SearchPalette open={searchOpen} onClose={() => setSearchOpen(false)} />
      <WorkQuiz enabled={staff} />
      <div className="max-w-[1200px] mx-auto md:grid md:grid-cols-[224px_minmax(0,1fr)] md:gap-8 px-4 md:px-6">
        <aside className="hidden md:block py-8">
          <div className="sticky top-[96px]">
            <button type="button" onClick={() => setSearchOpen(true)} className="w-full mb-3 flex items-center justify-between px-3 py-2 border border-[color:var(--hairline)] rounded-sm text-[12px] text-[color:var(--basalt-3)] hover:bg-[color:var(--bone)] transition">
              <span>search the graph</span>
              <kbd className="font-mono text-[10px]">⌘K</kbd>
            </button>
            {user ? (
              <Link href="/account" className="block p-3 border border-[color:var(--hairline)] rounded-sm hover:bg-[color:var(--bone-2)] transition">
                <div className="small-caps text-[10px] tracking-[0.18em] text-[color:var(--basalt-3)]">signed in</div>
                <div className="mt-0.5 text-[14px] text-[color:var(--basalt)] truncate" title={user.email ?? undefined}>{name}</div>
              </Link>
            ) : (
              <button type="button" onClick={openSignIn} data-guest-sign-in className="w-full text-left p-3 border border-[color:var(--hairline)] rounded-sm hover:bg-[color:var(--bone-2)] transition">
                <div className="small-caps text-[10px] tracking-[0.18em] text-[color:var(--basalt-3)]">guest</div>
                <div className="mt-0.5 text-[14px] text-[color:var(--basalt)]">Sign in to save progress</div>
              </button>
            )}
            {groups.map((g) => (
              <div key={g.title} className="mt-6">
                <div className="small-caps text-[10px] tracking-[0.22em] text-[color:var(--aegean-deep)] px-3">{g.title}</div>
                <ul className="mt-2 flex flex-col">
                  {g.items.map((it) => {
                    const on = isOn(it, pathname);
                    return (
                      <li key={it.href}>
                        <Link
                          href={href(it.href)}
                          onClick={gated(it.href)}
                          aria-current={on ? "page" : undefined}
                          className={
                            "block px-3 py-2 rounded-sm border-l-2 transition " +
                            (on ? "border-[color:var(--gold)] bg-[color:var(--bone)] text-[color:var(--basalt)]" : "border-transparent text-[color:var(--basalt-2)] hover:text-[color:var(--basalt)] hover:bg-[color:var(--bone)]/60")
                          }
                        >
                          <div className="text-[13px]">{it.label}</div>
                          <div className="text-[11px] text-[color:var(--basalt-3)]">{it.hint}</div>
                        </Link>
                      </li>
                    );
                  })}
                </ul>
              </div>
            ))}
            <div className="mt-6 px-3 flex flex-col gap-2 text-[12px]">
              <Link href={href("/research-os")} className="text-[color:var(--basalt-3)] hover:text-[color:var(--basalt)] underline underline-offset-4">about Research OS</Link>
              {user && (
                <form method="post" action="/auth/sign-out">
                  <button type="submit" className="text-[color:var(--basalt-3)] hover:text-[color:var(--basalt)] underline underline-offset-4">sign out</button>
                </form>
              )}
            </div>
          </div>
        </aside>

        <div className="min-w-0 py-6 md:py-8">{children}</div>
      </div>
    </div>
  );
}
