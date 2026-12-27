"use client";

import { useState } from "react";
import type { Evaluation } from "@/lib/api";
import { signedMoney } from "@/lib/format";
import { months, Swatch } from "@/components/ui";

/** How many simulated months ended with each profit difference between the player and the Compass. */
export function DifferenceHistogram({ bins }: { bins: Evaluation["histogram"] }) {
  const [active, setActive] = useState<number | null>(null);
  const first = bins[0];
  const last = bins.at(-1);
  if (!first || !last) return <p className="text-muted">Every month was a tie.</p>;

  const tallest = Math.max(...bins.map((bin) => bin.months));
  const range = (bin: (typeof bins)[number]) =>
    `${signedMoney(bin.low)} to ${signedMoney(bin.high)}`;
  const selected = active === null ? undefined : bins[active];

  return (
    <div>
      <div className="flex flex-wrap gap-x-5 gap-y-1 text-sm">
        <span className="flex items-center gap-2">
          <Swatch color="bg-compass" /> Compass earned more
        </span>
        <span className="flex items-center gap-2">
          <Swatch color="bg-you" /> You earned more
        </span>
        <span className="ml-auto text-muted" aria-live="polite">
          {selected ? `${range(selected)}: ${months(selected.months)}` : "Point at a bar"}
        </span>
      </div>
      <div
        role="img"
        aria-label="Histogram of your profit minus the Compass's profit. The table below has every value."
        className="mt-4 flex h-44 items-end gap-0.5 border-b border-line"
        onMouseLeave={() => setActive(null)}
      >
        {bins.map((bin, i) => (
          <div
            key={bin.low}
            onMouseEnter={() => setActive(i)}
            className={`flex h-full flex-1 items-end justify-center ${bin.low === 0 && i > 0 ? "border-l border-muted" : ""}`}
          >
            <div
              className={`spring w-full max-w-6 rounded-t ${bin.low < 0 ? "bg-compass" : "bg-you"} ${active !== null && active !== i ? "opacity-50" : ""}`}
              style={{ height: `${(100 * bin.months) / tallest}%` }}
            />
          </div>
        ))}
      </div>
      <div className="mt-2 flex justify-between text-sm text-muted tabular-nums">
        <span>{signedMoney(first.low)}</span>
        <span>Your profit minus the Compass&apos;s, per month</span>
        <span>{signedMoney(last.high)}</span>
      </div>
      <details className="mt-3 text-sm">
        <summary className="cursor-pointer text-muted">Show as a table</summary>
        <table className="mt-2 w-full max-w-sm tabular-nums">
          <thead className="text-left text-muted">
            <tr>
              <th className="font-normal">Difference</th>
              <th className="text-right font-normal">Months</th>
            </tr>
          </thead>
          <tbody>
            {bins.map((bin) => (
              <tr key={bin.low}>
                <td>{range(bin)}</td>
                <td className="text-right">{bin.months}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </details>
    </div>
  );
}
