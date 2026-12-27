"""Judges a player's split against the Compass on the same simulated months."""

import numpy as np

from profit_compass.allocator import Split, allocate_for_leads, allocate_for_profit
from profit_compass.comparison import check_split, compare
from profit_compass.config import TRUE_AREAS, Area
from profit_compass.schemas import (
    AreaResult,
    Evaluation,
    HeadToHead,
    HistogramBin,
    Strategy,
    StrategyResult,
)
from profit_compass.simulator import Floats
from profit_compass.world import World

BIN_WIDTHS = (100, 200, 500, 1_000, 2_000, 5_000, 10_000, 20_000, 50_000)
MAX_BINS = 24


def order_split(split: dict[str, int], budget: int) -> Split:
    """Check the player's amounts and put them in the engine's area order."""
    names = [area.name for area in TRUE_AREAS]
    unknown = sorted(set(split) - set(names))
    missing = [name for name in names if name not in split]
    if unknown:
        raise ValueError(f"unknown area: {', '.join(unknown)}")
    if missing:
        raise ValueError(f"missing area: {', '.join(missing)}")
    return check_split([split[name] for name in names], TRUE_AREAS, budget)


def build_histogram(differences: Floats) -> list[HistogramBin]:
    """Count months by profit difference. Zero is always a bin edge; tied months are left out."""
    decided = differences[differences != 0]
    if decided.size == 0:
        return []
    for width in BIN_WIDTHS:
        low = int(np.floor(decided.min() / width))
        high = int(np.floor(decided.max() / width)) + 1
        if high - low <= MAX_BINS:
            break
    counts, edges = np.histogram(decided, bins=np.arange(low, high + 1) * width)
    return [
        HistogramBin(low=int(edges[i]), high=int(edges[i + 1]), months=int(count))
        for i, count in enumerate(counts)
    ]


def judge(differences: Floats) -> str:
    """Name a winner only if the average gap is clearly larger than random noise."""
    mean = float(differences.mean())
    standard_error = float(differences.std()) / np.sqrt(differences.size)
    if not differences.any():
        return "A perfect tie"
    if abs(mean) < 2 * standard_error:
        return "Too close to call"
    return "You beat the Compass" if mean > 0 else "The Compass earned more"


def explain_result(area_differences: Floats) -> str:
    """Say which area helped the player most and which cost the most."""
    names = [area.name for area in TRUE_AREAS]
    best, worst = int(area_differences.argmax()), int(area_differences.argmin())
    parts = []
    if area_differences[best] > 0:
        parts.append(
            f"You gained most in {names[best]}: ${area_differences[best]:,.0f} a month "
            "more than the Compass."
        )
    if area_differences[worst] < 0:
        parts.append(
            f"You fell behind most in {names[worst]}: "
            f"${-area_differences[worst]:,.0f} a month less."
        )
    return " ".join(parts) or "Both splits earned the same in every area."


def _jobs_per_100_leads(area: Area) -> float:
    return 100 * area.appointment_rate * area.close_rate


def evaluate(world: World, budget: int, split: Split) -> Evaluation:
    compass_split = allocate_for_profit(world.beliefs, budget)
    splits: dict[Strategy, Split] = {
        "You": split,
        "Compass": compass_split,
        "Max leads": allocate_for_leads(world.beliefs, budget),
    }
    profits = {strategy: world.market.profits(s) for strategy, s in splits.items()}
    duel = compare(profits["You"], profits["Compass"], [a.name for a in TRUE_AREAS])
    by_area = profits["You"] - profits["Compass"]
    differences: Floats = by_area.sum(axis=1)
    area_means: Floats = by_area.mean(axis=0)
    months = world.market.months

    results = []
    for strategy, table in profits.items():
        total = table.sum(axis=1)
        results.append(
            StrategyResult(
                strategy=strategy,
                unspent=budget - sum(splits[strategy]),
                mean=float(total.mean()),
                median=float(np.median(total)),
                worst_5_percent=float(np.quantile(total, 0.05)),
                worst_month=float(total.min()),
            )
        )

    return Evaluation(
        budget=budget,
        months=months,
        verdict=judge(differences),
        explanation=explain_result(area_means),
        results=results,
        head_to_head=HeadToHead(
            mean_difference=duel.mean_difference,
            wins=months - duel.tied_months - duel.losing_months,
            ties=duel.tied_months,
            losses=duel.losing_months,
            worst_difference=duel.worst_difference,
        ),
        histogram=build_histogram(differences),
        areas=[
            AreaResult(
                name=truth.name,
                your_spend=split[i],
                compass_spend=compass_split[i],
                mean_difference=float(area_means[i]),
                estimated_jobs_per_100_leads=_jobs_per_100_leads(belief),
                true_jobs_per_100_leads=_jobs_per_100_leads(truth),
                estimated_job_profit=belief.avg_job_profit,
                true_job_profit=truth.avg_job_profit,
            )
            for i, (truth, belief) in enumerate(zip(TRUE_AREAS, world.beliefs, strict=True))
        ],
    )
