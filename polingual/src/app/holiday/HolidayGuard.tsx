"use client";

import { useEffect, useState } from "react";

export default function HolidayGuard({ end, children, fallback = null }: { end: string; children: React.ReactNode; fallback?: React.ReactNode }) {
  const [over, setOver] = useState(false);
  useEffect(() => {
    if (Date.now() >= Date.parse(end)) setOver(true);
  }, [end]);
  if (over) return <>{fallback}</>;
  return <>{children}</>;
}
