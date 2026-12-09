"use client";

import Link from "next/link";
import { usePathname } from "next/navigation";
import { useSession } from "@bucket-foundation/academy-shared/src/providers/SessionProvider";
import { useSignInClosed, useSignInHref } from "@/components/auth/SignInEntryContext";
import { useAccountGate } from "@/components/auth/AccountGate";
import SyncedAccountPill from "@/components/auth/SyncedAccountPill";
import { pillHidden } from "@/lib/account-pill";

const BUTTON =
  "small-caps text-[11px] text-[color:var(--basalt-3)] hover:text-[color:var(--basalt)] tracking-[0.14em] px-2 underline underline-offset-4 transition inline-flex items-center whitespace-nowrap h-11";
const DRAWER_BUTTON =
  "block text-center small-caps text-[12px] text-[color:var(--bone)] bg-[color:var(--laurel-deep)] px-6 py-4 rounded-sm shadow-[0_1px_0_rgba(239,232,212,0.35)_inset,0_2px_6px_rgba(31,28,22,0.25)] min-h-[52px] tracking-[0.1em]";

export default function UserMenuV2({ drawer = false, onNavigate, launchList = false }: { drawer?: boolean; onNavigate?: () => void; launchList?: boolean }) {
  const { loading, user } = useSession();
  const pathname = usePathname() || "/";
  const closed = useSignInClosed();
  const signIn = useSignInHref(pathname === "/" ? "/research-os/home" : pathname);
  const { openSignIn } = useAccountGate();

  if (!drawer && !pillHidden(pathname)) return <SyncedAccountPill />;

  if (!user) {
    const cta = launchList && !closed ? "Notify me" : "Sign in";
    const href = closed ? signIn : launchList ? "/sign-in" : signIn;
    if (drawer) {
      return (
        <Link href={href} onClick={onNavigate} className={DRAWER_BUTTON}>
          {cta}
        </Link>
      );
    }
    return (
      <button type="button" onClick={openSignIn} data-header-sign-in className={BUTTON + (loading ? " opacity-70" : "")}>
        Sign in
      </button>
    );
  }

  const label = user.email ? user.email.split("@")[0] : "account";
  if (drawer) {
    return (
      <div className="flex flex-col gap-3">
        <Link href="/account" onClick={onNavigate} className={DRAWER_BUTTON}>
          {label}
        </Link>
        <form method="post" action="/auth/sign-out" className="text-center">
          <button type="submit" className="small-caps text-[11px] text-[color:var(--basalt-3)] underline underline-offset-4 min-h-[44px] px-2">
            sign out
          </button>
        </form>
      </div>
    );
  }
  return (
    <div className="flex items-center gap-2">
      <Link href="/account" title={user.email ?? undefined} className={BUTTON + " max-w-[180px] truncate"}>
        {label}
      </Link>
      <form method="post" action="/auth/sign-out">
        <button type="submit" className="small-caps text-[11px] text-[color:var(--basalt-3)] hover:text-[color:var(--basalt)] underline underline-offset-4 h-11 inline-flex items-center px-1 whitespace-nowrap">
          sign out
        </button>
      </form>
    </div>
  );
}
