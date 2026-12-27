"use client";

import { useRequest, type Assumptions } from "@/lib/api";
import { count } from "@/lib/format";
import { Card, ErrorMessage, Skeleton } from "@/components/ui";

export function About() {
  const { data, error, retry } = useRequest<Assumptions>("/assumptions");
  if (error) return <ErrorMessage message={error} onRetry={retry} />;
  if (!data) return <Skeleton blocks={3} />;

  const limit = `$${data.min_return_per_dollar.toFixed(2)}`;
  return (
    <div className="grid gap-4 lg:grid-cols-2">
      <Card title="What it is">
        <p className="text-muted">
          A small prototype that asks where a contractor&apos;s next ad dollar should go. It uses
          statistics, diminishing returns, crew capacity limits and simulation.
        </p>
      </Card>
      <Card title="What it is not">
        <p className="text-muted">
          It is not a CRM, a chatbot or a lead dashboard. It does not learn on its own, and it is
          not proof that a real contractor would earn more.
        </p>
      </Card>
      <Card title="How it works">
        <ol className="list-decimal space-y-3 pl-5 text-muted">
          <li>
            It estimates lead cost, sign rates and job profit from {data.history_months} synthetic
            past months.
          </li>
          <li>Each extra dollar in an area brings fewer leads than the one before.</li>
          <li>Signed jobs above crew capacity earn nothing.</li>
          <li>
            It spends the budget ${data.step} at a time, always where the next step adds the most
            profit.
          </li>
          <li>
            It stops when an extra dollar is expected to bring back less than {limit} of job profit.
          </li>
          <li>
            A separate simulator plays {count(data.simulated_months)} random months. Every strategy
            faces the same ones, fixed by seed {data.seed}.
          </li>
        </ol>
      </Card>
      <Card title="Limits">
        <ul className="list-disc space-y-3 pl-5 text-muted">
          {data.limitations.map((limitation) => (
            <li key={limitation}>{limitation}</li>
          ))}
        </ul>
      </Card>
    </div>
  );
}
