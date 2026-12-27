"""Builds the Compass's recommendation and explains it with the real numbers."""

from collections.abc import Sequence
from typing import Literal

from profit_compass.allocator import Split, allocate_for_leads, allocate_for_profit
from profit_compass.config import MIN_RETURN_PER_DOLLAR, STEP, TRUE_AREAS, Area
from profit_compass.schemas import Allocation, AreaPlan, Forecast, Step
from profit_compass.scoring import area_profit, expected_jobs, leads_from_spend
from profit_compass.world import World

SAME_SPEND = 0.10  # within 10% of the past average counts as "maintain"


def predicted_profit(areas: Sequence[Area], split: Split) -> float:
    return sum(area_profit(area, spend) for area, spend in zip(areas, split, strict=True))


def next_dollar_return(area: Area, spend: float) -> float:
    """Job profit brought in by each extra ad dollar, averaged over the next step."""
    return (area_profit(area, spend + STEP) - area_profit(area, spend)) / STEP + 1


def classify_change(spend: float, past: float) -> Literal["increase", "maintain", "reduce"]:
    if spend > past * (1 + SAME_SPEND):
        return "increase"
    if spend < past * (1 - SAME_SPEND):
        return "reduce"
    return "maintain"


def explain_steps(area: Area, spend: int) -> list[Step]:
    leads = leads_from_spend(area, spend)
    jobs = expected_jobs(leads, area.appointment_rate, area.close_rate)
    done = min(jobs, area.crew_capacity)
    k = area.max_leads * area.starting_lead_cost
    return [
        Step(
            title="Leads: each extra dollar brings fewer",
            formula=f"{area.max_leads:.1f} × (1 − e^(−${spend:,} ÷ ${k:,.0f}))",
            result=f"{leads:.1f} leads",
        ),
        Step(
            title="Jobs signed",
            formula=f"{leads:.1f} leads × {area.appointment_rate:.1%} × {area.close_rate:.1%}",
            result=f"{jobs:.2f} jobs",
        ),
        Step(
            title="Crew limit: jobs above it earn nothing",
            formula=f"the smaller of {jobs:.2f} and {area.crew_capacity}",
            result=f"{done:.2f} jobs",
        ),
        Step(
            title="Profit after ad spend",
            formula=f"{done:.2f} jobs × ${area.avg_job_profit:,.0f} − ${spend:,}",
            result=f"${area_profit(area, spend):,.0f}",
        ),
        Step(
            title=f"What the next ${STEP} would bring back",
            formula=f"job profit per extra ad dollar; the limit is ${MIN_RETURN_PER_DOLLAR:.2f}",
            result=f"${next_dollar_return(area, spend):.2f} per $1",
        ),
    ]


def explain_area(area: Area, spend: int) -> str:
    jobs = expected_jobs(leads_from_spend(area, spend), area.appointment_rate, area.close_rate)
    next_return = next_dollar_return(area, spend)
    if spend == 0:
        return (
            f"No spend. The first dollars here would bring back ${next_return:.2f} per $1, "
            "and the budget was worth more elsewhere."
        )
    if next_return < MIN_RETURN_PER_DOLLAR:
        return (
            f"${spend:,} should sign about {jobs:.1f} jobs, and crews can finish "
            f"{area.crew_capacity}. In an average month the crews are full, so it stops here."
        )
    return (
        f"${spend:,} should sign about {jobs:.1f} of the {area.crew_capacity} jobs crews can "
        f"finish. The next dollar would bring back about ${next_return:.2f}."
    )


def explain_stop(beliefs: Sequence[Area], split: Split, unspent: int) -> str:
    best = max(next_dollar_return(a, s) for a, s in zip(beliefs, split, strict=True))
    if unspent >= STEP:
        return (
            f"The best next step would bring back only ${best:.2f} per ad dollar. "
            f"The limit is ${MIN_RETURN_PER_DOLLAR:.2f}, so the Compass stops. "
            "It plans for an average month, so it can stop too early: in slow months the extra "
            "leads would still have helped."
        )
    return (
        f"The whole budget is used. Another dollar in the best area would bring back "
        f"about ${best:.2f}."
    )


def explain_forecast(predicted: float, with_true_values: float, simulated: float) -> list[str]:
    """Split the Compass's prediction error into its two causes."""

    def gap(amount: float) -> str:
        return f"${abs(amount):,.0f} too {'high' if amount >= 0 else 'low'}"

    history_gap = predicted - with_true_values
    chance_gap = with_true_values - simulated
    return [
        f"The Compass predicted ${predicted:,.0f} and the simulation gave ${simulated:,.0f}: "
        f"{gap(predicted - simulated)}.",
        f"Six months of history can mislead. That made the prediction {gap(history_gap)}.",
        f"Real months go up and down, and full crews cannot gain from a good month. "
        f"That and the different lead curve made it another {gap(chance_gap)}.",
    ]


def recommend(world: World, budget: int) -> Allocation:
    beliefs = world.beliefs
    split = allocate_for_profit(beliefs, budget)
    unspent = budget - sum(split)

    plans = []
    for area, spend, past in zip(beliefs, split, world.history, strict=True):
        leads = leads_from_spend(area, spend)
        jobs = expected_jobs(leads, area.appointment_rate, area.close_rate)
        expected = area_profit(area, spend)
        plans.append(
            AreaPlan(
                name=area.name,
                spend=spend,
                past_average_spend=past.average_spend,
                change=classify_change(spend, past.average_spend),
                expected_leads=leads,
                expected_jobs=jobs,
                crew_capacity=area.crew_capacity,
                capacity_used=min(jobs / area.crew_capacity, 1) if area.crew_capacity else 1,
                expected_profit=expected,
                profit_per_ad_dollar=expected / spend if spend else None,
                next_dollar_return=next_dollar_return(area, spend),
                why=explain_area(area, spend),
                steps=explain_steps(area, spend),
            )
        )

    def forecast(strategy: Literal["Compass", "Max leads"], plan: Split) -> Forecast:
        return Forecast(
            strategy=strategy,
            predicted=predicted_profit(beliefs, plan),
            simulated=float(world.market.profits(plan).sum(axis=1).mean()),
        )

    compass = forecast("Compass", split)
    return Allocation(
        budget=budget,
        unspent=unspent,
        stop_reason=explain_stop(beliefs, split, unspent),
        areas=plans,
        forecasts=[compass, forecast("Max leads", allocate_for_leads(beliefs, budget))],
        forecast_notes=explain_forecast(
            compass.predicted, predicted_profit(TRUE_AREAS, split), compass.simulated
        ),
    )
