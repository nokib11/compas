"""The shapes of every API request and response."""

from typing import Literal

from pydantic import BaseModel, ConfigDict, Field

from profit_compass.config import MAX_BUDGET

Strategy = Literal["You", "Compass", "Max leads"]


class AreaEstimate(BaseModel):
    """What six past months suggest about an area. Never the true values."""

    name: str
    starting_lead_cost: float
    appointment_rate: float
    close_rate: float
    avg_job_profit: float
    crew_capacity: int
    past_average_spend: float
    past_leads: int
    past_signed_jobs: int


class Setup(BaseModel):
    budgets: list[int]
    default_budget: int
    step: int
    history_months: int
    simulated_months: int
    seed: int
    areas: list[AreaEstimate]


class AllocateRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    budget: int = Field(ge=0, le=MAX_BUDGET)


class Step(BaseModel):
    """One line of the calculation, with the real numbers filled in."""

    title: str
    formula: str
    result: str


class AreaPlan(BaseModel):
    name: str
    spend: int
    past_average_spend: float
    change: Literal["increase", "maintain", "reduce"]
    expected_leads: float
    expected_jobs: float
    crew_capacity: int
    capacity_used: float
    expected_profit: float
    profit_per_ad_dollar: float | None
    next_dollar_return: float
    why: str
    steps: list[Step]


class Forecast(BaseModel):
    strategy: Strategy
    predicted: float
    simulated: float


class Allocation(BaseModel):
    budget: int
    unspent: int
    stop_reason: str
    areas: list[AreaPlan]
    forecasts: list[Forecast]
    forecast_notes: list[str]


class EvaluateRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    budget: int = Field(gt=0, le=MAX_BUDGET)
    split: dict[str, int]


class StrategyResult(BaseModel):
    strategy: Strategy
    unspent: int
    mean: float
    median: float
    worst_5_percent: float
    worst_month: float


class HeadToHead(BaseModel):
    """Your profit minus the Compass's profit."""

    mean_difference: float
    wins: int
    ties: int
    losses: int
    worst_difference: float


class HistogramBin(BaseModel):
    low: int
    high: int
    months: int


class AreaResult(BaseModel):
    """One area after the game: both spends, who earned more, and what was really true."""

    name: str
    your_spend: int
    compass_spend: int
    mean_difference: float
    estimated_jobs_per_100_leads: float
    true_jobs_per_100_leads: float
    estimated_job_profit: float
    true_job_profit: float


class Evaluation(BaseModel):
    budget: int
    months: int
    verdict: str
    explanation: str
    results: list[StrategyResult]
    head_to_head: HeadToHead
    histogram: list[HistogramBin]
    areas: list[AreaResult]


class Assumptions(BaseModel):
    history_months: int
    simulated_months: int
    seed: int
    step: int
    min_return_per_dollar: float
    limitations: list[str]
