"use client";

import { useEffect, useState } from "react";
import { holidaySeason } from "@/lib/holiday-season";

export function holidayOnNow(search: string, now: number): boolean {
  const q = new URLSearchParams(search).get("holiday");
  if (q === "1") return true;
  if (q === "0") return false;
  return holidaySeason(now) !== null;
}

export function useHoliday(initial: boolean): boolean {
  const [on, setOn] = useState(initial);
  useEffect(() => {
    setOn(holidayOnNow(window.location.search, Date.now()));
  }, []);
  return on;
}

export default function HolidayGuard({ initial, children, fallback = null }: { initial: boolean; children: React.ReactNode; fallback?: React.ReactNode }) {
  return <>{useHoliday(initial) ? children : fallback}</>;
}
