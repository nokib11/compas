"use client";

import { useEffect, useRef, useState } from "react";
import { money } from "@/lib/format";

const DURATION_MS = 900;

/** Counts from the last shown amount to the new one. Screen readers get the final amount only. */
export function AnimatedMoney({ value }: { value: number }) {
  const [shown, setShown] = useState(0);
  const latest = useRef(0);

  useEffect(() => {
    const from = latest.current;
    const still = window.matchMedia?.("(prefers-reduced-motion: reduce)").matches;
    let start: number | undefined;
    let frame = requestAnimationFrame(function draw(now) {
      start ??= now;
      const progress = still ? 1 : Math.min((now - start) / DURATION_MS, 1);
      const eased = 1 - (1 - progress) ** 4;
      latest.current = from + (value - from) * eased;
      setShown(latest.current);
      if (progress < 1) frame = requestAnimationFrame(draw);
    });
    return () => cancelAnimationFrame(frame);
  }, [value]);

  return (
    <>
      <span aria-hidden className="tabular-nums">
        {money(shown)}
      </span>
      <span className="sr-only">{money(value)}</span>
    </>
  );
}
