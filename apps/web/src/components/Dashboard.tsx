"use client";

import { useState } from "react";
import { useRequest, type Allocation, type Setup } from "@/lib/api";
import { money } from "@/lib/format";
import { AreaTiles } from "@/components/AreaTiles";
import { ForecastChart } from "@/components/ForecastChart";
import { Recommendations } from "@/components/Recommendations";
import { BudgetPicker, Card, ErrorMessage, Skeleton } from "@/components/ui";

export function Dashboard() {
  const { data: setup, error, retry } = useRequest<Setup>("/areas");
  const [chosen, setChosen] = useState<number | null>(null);
  if (error) return <ErrorMessage message={error} onRetry={retry} />;
  if (!setup) return <Skeleton blocks={4} />;

  const budget = chosen ?? setup.default_budget;
  return (
    <div className="space-y-8">
      <div className="flex flex-wrap items-end justify-between gap-6">
        <div>
          <h1 className="text-4xl font-semibold tracking-tight">The Compass&apos;s plan</h1>
          <p className="mt-2 text-lg text-muted">How it would spend {money(budget)} next month.</p>
        </div>
        <BudgetPicker budgets={setup.budgets} value={budget} onChange={setChosen} />
      </div>
      <Plan budget={budget} />
    </div>
  );
}

function Plan({ budget }: { budget: number }) {
  const { data, error, loading, retry } = useRequest<Allocation>("/allocate", { budget });
  if (error) return <ErrorMessage message={error} onRetry={retry} />;
  if (!data) return <Skeleton blocks={4} />;
  return (
    <div aria-busy={loading} className="grid gap-4 lg:grid-cols-2">
      <Card title="Expected profit by area" className="lg:col-span-2">
        <AreaTiles areas={data.areas} />
      </Card>
      <Card title="Recommendation" note="Compared with the average past spend in each area.">
        <Recommendations allocation={data} />
      </Card>
      <Card title="Predicted and simulated profit" note="Average per month, after ad spend.">
        <ForecastChart allocation={data} />
      </Card>
    </div>
  );
}
