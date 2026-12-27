import { render, screen, waitFor } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { afterEach, beforeAll, describe, expect, it, vi } from "vitest";
import type { Allocation, AreaPlan, Evaluation, Setup } from "@/lib/api";
import { AreaTiles } from "./AreaTiles";
import { ForecastChart } from "./ForecastChart";
import { Game } from "./Game";
import { GameResult } from "./GameResult";
import { Recommendations } from "./Recommendations";

const plan: AreaPlan = {
  name: "Area A",
  spend: 1000,
  past_average_spend: 1500,
  change: "reduce",
  expected_leads: 20,
  expected_jobs: 2,
  crew_capacity: 4,
  capacity_used: 0.5,
  expected_profit: 3000,
  profit_per_ad_dollar: 3,
  next_dollar_return: 1.5,
  why: "Because of the numbers.",
  steps: [{ title: "Jobs signed", formula: "20 leads × 10%", result: "2.00 jobs" }],
};

const allocation: Allocation = {
  budget: 1500,
  unspent: 500,
  stop_reason: "The next step is not worth it.",
  areas: [plan, { ...plan, name: "Area B", spend: 0, profit_per_ad_dollar: null }],
  forecasts: [{ strategy: "Compass", predicted: 3000, simulated: 2000 }],
  forecast_notes: ["$1,000 too high."],
};

const setup: Setup = {
  budgets: [1000, 2000],
  default_budget: 1000,
  step: 100,
  history_months: 6,
  simulated_months: 1000,
  seed: 1,
  areas: ["Area A", "Area B"].map((name) => ({
    name,
    starting_lead_cost: 40,
    appointment_rate: 0.4,
    close_rate: 0.25,
    avg_job_profit: 4000,
    crew_capacity: 5,
    past_average_spend: 1500,
    past_leads: 200,
    past_signed_jobs: 20,
  })),
};

const strategy = { unspent: 0, median: 900, worst_5_percent: 100, worst_month: -200 };
const evaluation: Evaluation = {
  budget: 1000,
  months: 10,
  verdict: "You beat the Compass",
  explanation: "You gained most in Area A.",
  results: [
    { ...strategy, strategy: "You", mean: 1100 },
    { ...strategy, strategy: "Compass", mean: 1000 },
  ],
  head_to_head: { mean_difference: 100, wins: 6, ties: 1, losses: 3, worst_difference: -50 },
  histogram: [
    { low: -100, high: 0, months: 3 },
    { low: 0, high: 100, months: 6 },
  ],
  areas: [],
};

beforeAll(() => {
  // jsdom has no layout, so it does not open dialogs by itself.
  HTMLDialogElement.prototype.showModal ??= function (this: HTMLDialogElement) {
    this.open = true;
  };
});

afterEach(() => vi.unstubAllGlobals());

function stubFetch(answer: (url: string) => Response) {
  const fetchMock = vi.fn<(url: string, options?: RequestInit) => Promise<Response>>((url) =>
    Promise.resolve(answer(url)),
  );
  vi.stubGlobal("fetch", fetchMock);
  return fetchMock;
}

describe("dashboard cards", () => {
  it("shows profit per ad dollar, and a dash when nothing is spent", () => {
    render(<AreaTiles areas={allocation.areas} />);

    expect(screen.getByText("$3.00")).toBeTruthy();
    expect(screen.getByText("no spend")).toBeTruthy();
  });

  it("shows the unspent amount and explains a recommendation", async () => {
    render(<Recommendations allocation={allocation} />);
    expect(screen.getByText("Keep $500 unspent")).toBeTruthy();

    await userEvent.click(screen.getByRole("button", { name: "Why $1,000 for Area A?" }));

    expect(screen.getByText("Because of the numbers.")).toBeTruthy();
    expect(screen.getByText("= 2.00 jobs")).toBeTruthy();
  });

  it("hides the unspent banner when the whole budget is used", () => {
    render(<Recommendations allocation={{ ...allocation, unspent: 0 }} />);

    expect(screen.queryByText(/unspent/)).toBeNull();
  });

  it("shows predicted and simulated profit with the reason", () => {
    render(<ForecastChart allocation={allocation} />);

    expect(screen.getByText("$3,000")).toBeTruthy();
    expect(screen.getByText("$2,000")).toBeTruthy();
    expect(screen.getByText("$1,000 too high.")).toBeTruthy();
  });
});

describe("game", () => {
  it("says so when the player wins", () => {
    render(<GameResult result={evaluation} />);

    expect(screen.getByRole("heading", { name: "You beat the Compass" })).toBeTruthy();
    expect(screen.getByText(/a month more than the Compass/)).toBeTruthy();
  });

  it("sends the player's split to the engine", async () => {
    const fetchMock = stubFetch((url) =>
      Response.json(url.endsWith("/areas") ? setup : evaluation),
    );
    render(<Game />);

    await userEvent.click(await screen.findByRole("button", { name: "Split equally" }));
    await userEvent.click(screen.getByRole("button", { name: "Run 1,000 months" }));

    await screen.findByRole("heading", { name: "You beat the Compass" });
    expect(JSON.parse(String(fetchMock.mock.lastCall?.[1]?.body))).toEqual({
      budget: 1000,
      split: { "Area A": 500, "Area B": 500 },
    });
  });

  it("shows a clear error and can try again", async () => {
    let healthy = false;
    stubFetch(() => (healthy ? Response.json(setup) : new Response("", { status: 500 })));
    render(<Game />);
    expect((await screen.findByRole("alert")).textContent).toContain("error 500");

    healthy = true;
    await userEvent.click(screen.getByRole("button", { name: "Try again" }));

    await waitFor(() => expect(screen.getByLabelText("Spend in Area A")).toBeTruthy());
  });
});
