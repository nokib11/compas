"use client";

import { useState } from "react";
import type { Allocation, AreaPlan } from "@/lib/api";
import { money } from "@/lib/format";
import { WhyDrawer } from "@/components/WhyDrawer";

const CHANGE = {
  increase: { icon: "↑", label: "Increase" },
  maintain: { icon: "→", label: "Maintain" },
  reduce: { icon: "↓", label: "Reduce" },
};

export function Recommendations({ allocation }: { allocation: Allocation }) {
  const [open, setOpen] = useState<AreaPlan | null>(null);
  return (
    <div>
      {allocation.unspent > 0 && (
        <p className="mb-4 rounded-xl bg-ink p-4 text-2xl font-semibold text-canvas">
          Keep {money(allocation.unspent)} unspent
        </p>
      )}
      <p className="mb-3 text-muted">{allocation.stop_reason}</p>
      <ul className="divide-y divide-line">
        {allocation.areas.map((area) => (
          <li key={area.name} className="flex items-center gap-4 py-3">
            <div className="flex-1">
              <h3 className="font-semibold">{area.name}</h3>
              <p className="text-sm text-muted tabular-nums">
                {CHANGE[area.change].icon} {CHANGE[area.change].label} from{" "}
                {money(area.past_average_spend)}
              </p>
            </div>
            <span className="text-xl font-semibold tabular-nums">{money(area.spend)}</span>
            <button
              type="button"
              aria-label={`Why ${money(area.spend)} for ${area.name}?`}
              onClick={() => setOpen(area)}
              className="cursor-pointer rounded-full border border-line px-4 py-1.5 hover:bg-raised"
            >
              Why?
            </button>
          </li>
        ))}
      </ul>
      {open && <WhyDrawer area={open} onClose={() => setOpen(null)} />}
    </div>
  );
}
