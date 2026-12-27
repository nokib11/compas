import type { ReactNode } from "react";
import type { Strategy } from "@/lib/api";
import { count, money } from "@/lib/format";

export const STRATEGY_COLOR: Record<Strategy, string> = {
  You: "bg-you",
  Compass: "bg-compass",
  "Max leads": "bg-leads",
};

export function Card({
  title,
  note,
  className = "",
  children,
}: {
  title: string;
  note?: string;
  className?: string;
  children: ReactNode;
}) {
  return (
    <section className={`animate-rise rounded-2xl bg-card p-6 ${className}`}>
      <h2 className="text-lg font-semibold">{title}</h2>
      {note && <p className="mt-1 text-sm text-muted">{note}</p>}
      <div className="mt-5">{children}</div>
    </section>
  );
}

export function Swatch({ color }: { color: string }) {
  return <span aria-hidden className={`inline-block size-2.5 shrink-0 rounded-sm ${color}`} />;
}

export function BudgetPicker({
  budgets,
  value,
  onChange,
}: {
  budgets: number[];
  value: number;
  onChange: (budget: number) => void;
}) {
  return (
    <div role="group" aria-label="Monthly budget" className="flex w-fit rounded-full bg-raised p-1">
      {budgets.map((budget) => (
        <button
          key={budget}
          type="button"
          aria-pressed={budget === value}
          onClick={() => onChange(budget)}
          className="cursor-pointer rounded-full px-4 py-1.5 text-muted tabular-nums transition-colors hover:text-ink aria-pressed:bg-ink aria-pressed:font-semibold aria-pressed:text-canvas"
        >
          {money(budget)}
        </button>
      ))}
    </div>
  );
}

export function Skeleton({ blocks = 3 }: { blocks?: number }) {
  return (
    <div role="status" className="grid gap-4 lg:grid-cols-2">
      <span className="sr-only">Loading</span>
      {Array.from({ length: blocks }, (_, i) => (
        <div key={i} className="h-60 animate-pulse rounded-2xl bg-card" />
      ))}
    </div>
  );
}

export function ErrorMessage({ message, onRetry }: { message: string; onRetry: () => void }) {
  return (
    <div role="alert" className="rounded-2xl bg-card p-6">
      <p className="font-semibold">Something went wrong</p>
      <p className="mt-1 text-muted">{message}</p>
      <button
        type="button"
        onClick={onRetry}
        className="mt-4 cursor-pointer rounded-full bg-ink px-5 py-2 font-semibold text-canvas"
      >
        Try again
      </button>
    </div>
  );
}

export function months(value: number): string {
  return `${count(value)} ${value === 1 ? "month" : "months"}`;
}
