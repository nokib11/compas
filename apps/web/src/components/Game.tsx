"use client";

import { useEffect, useRef, useState } from "react";
import { request, useRequest, type Evaluation, type Setup } from "@/lib/api";
import { count, money } from "@/lib/format";
import { emptySplit, spent, type Split } from "@/lib/split";
import { GameResult } from "@/components/GameResult";
import { SplitEditor } from "@/components/SplitEditor";
import { BudgetPicker, ErrorMessage, Skeleton } from "@/components/ui";

export function Game() {
  const { data: setup, error, retry } = useRequest<Setup>("/areas");
  if (error) return <ErrorMessage message={error} onRetry={retry} />;
  if (!setup) return <Skeleton blocks={2} />;
  return <Board setup={setup} />;
}

function Board({ setup }: { setup: Setup }) {
  const names = setup.areas.map((area) => area.name);
  const [budget, setBudget] = useState(setup.default_budget);
  const [split, setSplit] = useState<Split>(() => emptySplit(names));
  const [result, setResult] = useState<Evaluation | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [running, setRunning] = useState(false);
  const resultRef = useRef<HTMLDivElement>(null);

  // Take the player to the answer as soon as it is ready.
  useEffect(() => {
    if (!result) return;
    resultRef.current?.scrollIntoView?.({ block: "start" });
    document.getElementById("verdict")?.focus({ preventScroll: true });
  }, [result]);

  function change(next: Split, nextBudget = budget) {
    setSplit(next);
    setBudget(nextBudget);
    setResult(null); // an old result no longer matches the sliders
    setError(null);
  }

  async function run() {
    setRunning(true);
    setError(null);
    try {
      setResult(await request<Evaluation>("/evaluate", { budget, split }));
    } catch (problem) {
      setError(problem instanceof Error ? problem.message : "Unknown problem");
    } finally {
      setRunning(false);
    }
  }

  return (
    <div className="space-y-6">
      <div className="flex flex-wrap items-end justify-between gap-6">
        <div>
          <h1 className="text-4xl font-semibold tracking-tight sm:text-5xl">
            Where would you spend {money(budget)}?
          </h1>
          <p className="mt-3 max-w-2xl text-lg text-muted">
            Split a month of roofing ads across five areas. The Compass does the same with the same
            estimates. Then {count(setup.simulated_months)} simulated months show who earns more.
          </p>
        </div>
        <BudgetPicker
          budgets={setup.budgets}
          value={budget}
          onChange={(next) => change(emptySplit(names), next)}
        />
      </div>

      <section aria-label="Your split" className="animate-rise rounded-2xl bg-card px-6 py-5">
        <SplitEditor
          areas={setup.areas}
          budget={budget}
          step={setup.step}
          split={split}
          onChange={change}
        />
        <div className="mt-2 flex flex-wrap items-center justify-between gap-4">
          <p className="text-sm text-muted">
            Estimates from {setup.history_months} past months. They may be wrong. Each extra dollar
            in an area brings fewer leads.
          </p>
          <button
            type="button"
            disabled={running || spent(split) === 0}
            onClick={run}
            className="cursor-pointer rounded-full bg-ink px-7 py-3 text-lg font-semibold text-canvas transition-transform duration-300 ease-spring hover:scale-[1.03] active:scale-95 disabled:cursor-not-allowed disabled:opacity-40 disabled:hover:scale-100"
          >
            {running ? "Running…" : `Run ${count(setup.simulated_months)} months`}
          </button>
        </div>
      </section>

      {error && <ErrorMessage message={error} onRetry={run} />}
      <div ref={resultRef} className="scroll-mt-16">
        {running && <Skeleton blocks={2} />}
        {result && !running && <GameResult result={result} />}
      </div>
    </div>
  );
}
