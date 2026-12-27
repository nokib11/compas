"""Splits a budget between areas, one small step at a time."""

from collections.abc import Callable, Sequence

from profit_compass.config import MIN_RETURN_PER_DOLLAR, STEP, Area
from profit_compass.scoring import area_profit, leads_from_spend

Split = tuple[int, ...]  # dollars per area, in the same order as the areas


def _greedy(
    areas: Sequence[Area],
    budget: int,
    value: Callable[[Area, float], float],
    min_gain_per_dollar: float,
) -> Split:
    """Give each step to the area that gains most; stop when no area gains enough."""
    if budget < 0:
        raise ValueError("budget cannot be negative")
    spends = [0] * len(areas)
    for _ in range(budget // STEP):
        gains = [
            (value(area, spend + STEP) - value(area, spend)) / STEP
            for area, spend in zip(areas, spends, strict=True)
        ]
        best = max(range(len(areas)), key=gains.__getitem__)
        if gains[best] < min_gain_per_dollar:
            break
        spends[best] += STEP
    return tuple(spends)


def allocate_for_profit(areas: Sequence[Area], budget: int) -> Split:
    """The Compass. It may leave part of the budget unspent."""
    # area_profit already subtracts the spend, so a return of 1.20 is a net gain of 0.20.
    return _greedy(areas, budget, area_profit, MIN_RETURN_PER_DOLLAR - 1)


def allocate_for_leads(areas: Sequence[Area], budget: int) -> Split:
    """The baseline: as many leads as possible, using the whole budget."""
    return _greedy(areas, budget, leads_from_spend, 0)
