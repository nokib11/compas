import type { AreaPlan } from "@/lib/api";
import { money, percent } from "@/lib/format";

// One blue, darker to lighter. White text stays readable on every step.
const SHADES = ["#0e3d7e", "#0f4a96", "#1757ac", "#1b64be", "#2370cd"];

export function shade(value: number, lowest: number, highest: number): string {
  const share = highest > lowest ? (value - lowest) / (highest - lowest) : 1;
  return SHADES[Math.round(share * (SHADES.length - 1))]!;
}

export function AreaTiles({ areas }: { areas: AreaPlan[] }) {
  const values = areas.flatMap((area) => area.profit_per_ad_dollar ?? []);
  const lowest = Math.min(...values);
  const highest = Math.max(...values);
  return (
    <div>
      <ul className="grid grid-cols-2 gap-2 lg:grid-cols-5">
        {areas.map((area) => {
          const value = area.profit_per_ad_dollar;
          return (
            <li
              key={area.name}
              title={`${area.name}: ${area.expected_leads.toFixed(0)} leads, ${area.expected_jobs.toFixed(1)} jobs, ${money(area.expected_profit)} expected profit`}
              className="flex min-h-44 flex-col rounded-xl bg-raised p-4 transition-colors duration-500"
              style={value === null ? undefined : { background: shade(value, lowest, highest) }}
            >
              <h3 className="font-semibold">{area.name}</h3>
              <p className="mt-1 text-3xl font-semibold tabular-nums">
                {value === null ? "–" : `$${value.toFixed(2)}`}
              </p>
              <p className="text-sm">{value === null ? "no spend" : "profit per ad dollar"}</p>
              <div className="mt-auto pt-4">
                <div className="h-2 rounded-full bg-black/40">
                  <div
                    className="spring h-full rounded-full bg-white"
                    style={{ width: `${100 * area.capacity_used}%` }}
                  />
                </div>
                <p className="mt-1.5 text-sm tabular-nums">
                  {percent(area.capacity_used)} of {area.crew_capacity} crew jobs used
                </p>
              </div>
            </li>
          );
        })}
      </ul>
      <p className="mt-3 text-sm text-muted">
        Lighter blue means more profit per ad dollar. The tiles are not a map and show no real
        geography.
      </p>
    </div>
  );
}
