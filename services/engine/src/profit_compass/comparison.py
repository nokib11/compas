"""Runs strategies through the same simulated months and reports who earned more.

Run it with: npm run compare
"""

from collections import Counter
from collections.abc import Sequence
from dataclasses import dataclass

import numpy as np

from profit_compass.allocator import Split, allocate_for_leads, allocate_for_profit
from profit_compass.config import BUDGET, HISTORY_MONTHS, SEED, SIMULATED_MONTHS, TRUE_AREAS, Area
from profit_compass.history import estimate_area, generate_history
from profit_compass.scoring import area_profit
from profit_compass.simulator import Floats, Market


@dataclass(frozen=True)
class Comparison:
    """The Compass against one rival. Differences are Compass profit minus rival profit."""

    mean_difference: float
    win_rate: float
    tied_months: int
    losing_months: int
    average_loss: float  # average difference in the losing months, 0 if there are none
    worst_difference: float
    loss_causes: dict[str, int]  # losing months, by the area where the Compass fell furthest behind


def compare(compass: Floats, rival: Floats, area_names: Sequence[str]) -> Comparison:
    """Compare two profit tables (month by area) from the same Market."""
    if compass.shape != rival.shape:
        raise ValueError("both strategies must be run on the same months and areas")
    by_area = compass - rival
    difference = by_area.sum(axis=1)
    lost = difference < 0
    causes = Counter(area_names[i] for i in by_area[lost].argmin(axis=1))
    return Comparison(
        mean_difference=float(difference.mean()),
        win_rate=float((difference > 0).mean()),
        tied_months=int((difference == 0).sum()),
        losing_months=int(lost.sum()),
        average_loss=float(difference[lost].mean()) if lost.any() else 0.0,
        worst_difference=float(difference.min()),
        loss_causes=dict(causes.most_common()),
    )


def check_split(split: Sequence[int], areas: Sequence[Area], budget: int) -> Split:
    """Validate a user-chosen split."""
    if len(split) != len(areas):
        raise ValueError("give one amount per area")
    if any(amount < 0 for amount in split) or sum(split) > budget:
        raise ValueError("amounts must be non-negative and stay within the budget")
    return tuple(split)


def report(user_split: Sequence[int], budget: int = BUDGET, seed: int = SEED) -> str:
    """Run the full experiment and return a plain-text report."""
    history_rng, market_rng = np.random.default_rng(seed).spawn(2)
    history = generate_history(TRUE_AREAS, HISTORY_MONTHS, history_rng)
    beliefs = [estimate_area(h) for h in history]
    market = Market(TRUE_AREAS, SIMULATED_MONTHS, market_rng)
    names = [a.name for a in TRUE_AREAS]
    splits = {
        "Compass": allocate_for_profit(beliefs, budget),
        "Max leads": allocate_for_leads(beliefs, budget),
        "User": check_split(user_split, TRUE_AREAS, budget),
    }
    profits = {name: market.profits(split) for name, split in splits.items()}

    lines = [f"SYNTHETIC DATA. Budget ${budget:,}, {market.months:,} months, seed {seed}", ""]
    lines.append(f"{'Spend per area':<16}" + "".join(f"{n:>15}" for n in [*names, "Unspent"]))
    for name, split in splits.items():
        amounts = [*split, budget - sum(split)]
        lines.append(f"{name:<16}" + "".join(f"{f'${a:,}':>15}" for a in amounts))

    lines += ["", f"{'Monthly profit':<16}{'predicted':>15}{'simulated':>15}{'worst 5%':>15}"]
    for name, split in splits.items():
        predicted = sum(area_profit(a, s) for a, s in zip(beliefs, split, strict=True))
        total = profits[name].sum(axis=1)
        figures = (predicted, total.mean(), np.quantile(total, 0.05))
        lines.append(f"{name:<16}" + "".join(f"{f'${f:,.0f}':>15}" for f in figures))

    for rival in ("Max leads", "User"):
        result = compare(profits["Compass"], profits[rival], names)
        causes = ", ".join(f"{area} {count}" for area, count in result.loss_causes.items())
        lines += [
            "",
            f"Compass vs {rival}",
            f"  Mean difference   ${result.mean_difference:,.0f} per month",
            f"  Win rate          {result.win_rate:.1%}",
            f"  Tied months       {result.tied_months}",
            f"  Losing months     {result.losing_months} (average ${result.average_loss:,.0f})",
            f"  Worst month       ${result.worst_difference:,.0f}",
            f"  Fell behind in    {causes or 'none'}",
        ]
    return "\n".join(lines)


if __name__ == "__main__":
    print(report(user_split=[BUDGET // len(TRUE_AREAS)] * len(TRUE_AREAS)))
