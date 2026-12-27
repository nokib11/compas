"use client";

import { useEffect, useRef } from "react";
import type { AreaPlan } from "@/lib/api";
import { money } from "@/lib/format";

/** A side panel. The browser's own dialog handles focus and the Escape key. */
export function WhyDrawer({ area, onClose }: { area: AreaPlan; onClose: () => void }) {
  const dialog = useRef<HTMLDialogElement>(null);

  useEffect(() => {
    if (!dialog.current?.open) dialog.current?.showModal();
  }, []);

  return (
    <dialog
      ref={dialog}
      aria-labelledby="why-title"
      onClose={onClose}
      onClick={(event) => event.target === dialog.current && dialog.current.close()}
      className="ml-auto h-dvh max-h-none w-full max-w-lg animate-rise bg-card text-ink"
    >
      <div className="min-h-full p-8">
        <div className="flex items-start justify-between gap-4">
          <h2 id="why-title" className="text-2xl font-semibold">
            Why {money(area.spend)} for {area.name}?
          </h2>
          <button
            type="button"
            onClick={() => dialog.current?.close()}
            className="cursor-pointer rounded-full border border-line px-4 py-1.5 hover:bg-raised"
          >
            Close
          </button>
        </div>
        <p className="mt-4 text-lg text-muted">{area.why}</p>
        <ol className="mt-8 space-y-6">
          {area.steps.map((step) => (
            <li key={step.title}>
              <h3 className="text-sm text-muted">{step.title}</h3>
              <p className="mt-1">{step.formula}</p>
              <p className="mt-1 text-xl font-semibold tabular-nums">= {step.result}</p>
            </li>
          ))}
        </ol>
        <p className="mt-8 text-sm text-muted">
          These are the Compass&apos;s estimates, not the true values. Displayed numbers are
          rounded.
        </p>
      </div>
    </dialog>
  );
}
