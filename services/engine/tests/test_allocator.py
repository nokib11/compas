from dataclasses import replace
from itertools import product

import pytest

from profit_compass.allocator import allocate_for_leads, allocate_for_profit
from profit_compass.config import MIN_RETURN_PER_DOLLAR, STEP, TRUE_AREAS
from profit_compass.scoring import area_profit, leads_from_spend


def test_compass_matches_the_best_split_found_by_trying_them_all() -> None:
    areas, budget = TRUE_AREAS[:3], 3_000
    every_split = [s for s in product(range(0, budget + 1, STEP), repeat=3) if sum(s) <= budget]

    def total(split: tuple[int, ...]) -> float:
        return sum(area_profit(a, s) for a, s in zip(areas, split, strict=True))

    assert total(allocate_for_profit(areas, budget)) == pytest.approx(max(map(total, every_split)))


def test_compass_keeps_money_that_would_not_earn_enough() -> None:
    split = allocate_for_profit(TRUE_AREAS, 100_000)

    assert sum(split) < 100_000
    for area, spend in zip(TRUE_AREAS, split, strict=True):
        gain = (area_profit(area, spend + STEP) - area_profit(area, spend)) / STEP
        assert gain < MIN_RETURN_PER_DOLLAR - 1


def test_compass_gives_nothing_to_an_area_without_crews() -> None:
    areas = [replace(TRUE_AREAS[0], crew_capacity=0), TRUE_AREAS[1]]

    assert allocate_for_profit(areas, 1_000) == (0, 1_000)


def test_lead_strategy_spends_everything_and_gets_the_most_leads() -> None:
    def total(split: tuple[int, ...]) -> float:
        return sum(leads_from_spend(a, s) for a, s in zip(TRUE_AREAS, split, strict=True))

    split = allocate_for_leads(TRUE_AREAS, 10_000)

    assert sum(split) == 10_000
    assert total(split) > total(allocate_for_profit(TRUE_AREAS, 10_000))
    assert total(split) > total((2_000,) * 5)


def test_negative_budget_is_rejected() -> None:
    with pytest.raises(ValueError):
        allocate_for_profit(TRUE_AREAS, -100)
