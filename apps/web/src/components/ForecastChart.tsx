import type { Allocation } from "@/lib/api";
import { AnimatedMoney } from "@/components/AnimatedMoney";
import { STRATEGY_COLOR } from "@/components/ui";

export function ForecastChart({ allocation }: { allocation: Allocation }) {
  const highest = Math.max(...allocation.forecasts.flatMap((f) => [f.predicted, f.simulated]), 1);
  return (
    <div>
      <dl className="space-y-6">
        {allocation.forecasts.map((forecast) => (
          <div key={forecast.strategy}>
            <dt className="mb-2 font-semibold">{forecast.strategy}</dt>
            {[
              { label: "Predicted", value: forecast.predicted, color: "bg-neutral-500" },
              {
                label: "Simulated",
                value: forecast.simulated,
                color: STRATEGY_COLOR[forecast.strategy],
              },
            ].map((bar) => (
              <dd key={bar.label} className="mt-1 flex items-center gap-3">
                <span className="w-20 text-sm text-muted">{bar.label}</span>
                <span className="flex-1">
                  <span
                    className={`spring block h-5 rounded-r ${bar.color}`}
                    style={{ width: `${Math.max(0, (100 * bar.value) / highest)}%` }}
                  />
                </span>
                <span className="w-20 text-right">
                  <AnimatedMoney value={bar.value} />
                </span>
              </dd>
            ))}
          </div>
        ))}
      </dl>
      <h3 className="mt-7 font-semibold">Why is the prediction off?</h3>
      <ul className="mt-2 space-y-2 text-muted">
        {allocation.forecast_notes.map((note) => (
          <li key={note}>{note}</li>
        ))}
      </ul>
    </div>
  );
}
