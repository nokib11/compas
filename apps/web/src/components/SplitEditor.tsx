"use client";

import type { CSSProperties } from "react";
import type { AreaEstimate } from "@/lib/api";
import { money, percent } from "@/lib/format";
import { emptySplit, equalSplit, setAmount, spent, type Split } from "@/lib/split";

interface Props {
  areas: AreaEstimate[];
  budget: number;
  step: number;
  split: Split;
  onChange: (split: Split) => void;
}

/** One slider per area. The sliders can never add up to more than the budget. */
export function SplitEditor({ areas, budget, step, split, onChange }: Props) {
  const names = areas.map((area) => area.name);
  const quickButton =
    "cursor-pointer rounded-full border border-line px-4 py-1.5 text-sm hover:bg-raised";
  return (
    <div>
      <div className="flex flex-wrap items-center gap-3">
        <p className="mr-auto text-lg" aria-live="polite">
          <strong className="tabular-nums">{money(budget - spent(split))}</strong>{" "}
          <span className="text-muted">left. You may keep some.</span>
        </p>
        <button
          type="button"
          className={quickButton}
          onClick={() => onChange(equalSplit(names, budget, step))}
        >
          Split equally
        </button>
        <button type="button" className={quickButton} onClick={() => onChange(emptySplit(names))}>
          Clear
        </button>
      </div>

      <ul className="mt-2 divide-y divide-line">
        {areas.map((area) => {
          const amount = split[area.name] ?? 0;
          return (
            <li
              key={area.name}
              className="grid items-center gap-x-8 gap-y-1 py-2.5 md:grid-cols-[1.4fr_1fr_5rem]"
            >
              <div>
                <h3 className="font-semibold">{area.name}</h3>
                <p className="mt-0.5 text-sm text-muted">
                  First leads cost {money(area.starting_lead_cost)} ·{" "}
                  {percent(area.appointment_rate * area.close_rate)} of leads sign ·{" "}
                  {money(area.avg_job_profit)} profit per job · crews can do {area.crew_capacity}{" "}
                  jobs
                </p>
              </div>
              <input
                type="range"
                aria-label={`Spend in ${area.name}`}
                aria-valuetext={money(amount)}
                min={0}
                max={budget}
                step={step}
                value={amount}
                style={{ "--filled": `${(100 * amount) / budget}%` } as CSSProperties}
                onChange={(event) =>
                  onChange(setAmount(split, area.name, event.target.valueAsNumber, budget))
                }
              />
              <output className="text-right text-lg font-semibold tabular-nums">
                {money(amount)}
              </output>
            </li>
          );
        })}
      </ul>
    </div>
  );
}
