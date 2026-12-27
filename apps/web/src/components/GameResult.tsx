import type { Evaluation } from "@/lib/api";
import { count, money, signedMoney } from "@/lib/format";
import { AnimatedMoney } from "@/components/AnimatedMoney";
import { DifferenceHistogram } from "@/components/DifferenceHistogram";
import { Card, STRATEGY_COLOR, Swatch } from "@/components/ui";

export function GameResult({ result }: { result: Evaluation }) {
  const best = Math.max(...result.results.map((r) => r.mean));
  const { wins, ties, losses, mean_difference } = result.head_to_head;
  const record = [
    { label: "You won", value: wins, color: "bg-you" },
    { label: "Tied", value: ties, color: "bg-muted" },
    { label: "Compass won", value: losses, color: "bg-compass" },
  ];

  return (
    <div className="grid gap-4 lg:grid-cols-2">
      <section className="animate-rise py-6 lg:col-span-2">
        <h2
          tabIndex={-1}
          id="verdict"
          className="text-4xl font-semibold tracking-tight sm:text-6xl"
        >
          {result.verdict}
        </h2>
        <p className="mt-4 max-w-3xl text-lg text-muted">
          On average your split made{" "}
          <strong className="text-ink">{money(Math.abs(mean_difference))}</strong> a month{" "}
          {mean_difference < 0 ? "less" : "more"} than the Compass. {result.explanation}
        </p>
      </section>

      <Card
        title="Average profit per month"
        note="After ad spend. All three faced the same months."
      >
        <ul className="space-y-6">
          {result.results.map((r) => (
            <li key={r.strategy}>
              <div className="flex items-baseline justify-between">
                <span className="flex items-center gap-2">
                  <Swatch color={STRATEGY_COLOR[r.strategy]} /> {r.strategy}
                </span>
                <span className="text-3xl font-semibold">
                  <AnimatedMoney value={r.mean} />
                </span>
              </div>
              <div
                className={`spring mt-2 h-3 rounded-r ${STRATEGY_COLOR[r.strategy]}`}
                style={{ width: `${Math.max(0, (100 * r.mean) / best)}%` }}
              />
              <p className="mt-2 text-sm text-muted tabular-nums">
                Middle month {money(r.median)} · 1 month in 20 falls below{" "}
                {money(r.worst_5_percent)} · worst month {money(r.worst_month)}
                {r.unspent > 0 && ` · kept ${money(r.unspent)}`}
              </p>
            </li>
          ))}
        </ul>
      </Card>

      <Card title={`You against the Compass, ${count(result.months)} months`}>
        <div className="mb-3 flex h-3 gap-0.5" aria-hidden>
          {record.map(
            (part) =>
              part.value > 0 && (
                <div
                  key={part.label}
                  className={`spring rounded ${part.color}`}
                  style={{ width: `${(100 * part.value) / result.months}%` }}
                />
              ),
          )}
        </div>
        <dl className="mb-6 flex gap-8">
          {record.map((part) => (
            <div key={part.label}>
              <dt className="flex items-center gap-2 text-sm text-muted">
                <Swatch color={part.color} /> {part.label}
              </dt>
              <dd className="text-2xl font-semibold tabular-nums">{count(part.value)}</dd>
            </div>
          ))}
        </dl>
        <DifferenceHistogram bins={result.histogram} />
      </Card>

      <Card
        title="What was really true"
        note="You and the Compass both planned with estimates from past months. Now you can see how wrong they were."
        className="lg:col-span-2"
      >
        <div className="overflow-x-auto">
          <table className="w-full min-w-3xl text-right tabular-nums">
            <thead className="text-sm text-muted">
              <tr className="*:pb-2 *:font-normal">
                <th className="text-left">Area</th>
                <th>You spent</th>
                <th>Compass spent</th>
                <th>You vs Compass</th>
                <th>Jobs per 100 leads: estimate</th>
                <th>True</th>
                <th>Profit per job: estimate</th>
                <th>True</th>
              </tr>
            </thead>
            <tbody>
              {result.areas.map((area) => (
                <tr key={area.name} className="border-t border-line *:py-2.5">
                  <th className="text-left font-normal">{area.name}</th>
                  <td>{money(area.your_spend)}</td>
                  <td>{money(area.compass_spend)}</td>
                  <td>{signedMoney(area.mean_difference)}</td>
                  <td className="text-muted">{area.estimated_jobs_per_100_leads.toFixed(1)}</td>
                  <td>{area.true_jobs_per_100_leads.toFixed(1)}</td>
                  <td className="text-muted">{money(area.estimated_job_profit)}</td>
                  <td>{money(area.true_job_profit)}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </Card>
    </div>
  );
}
