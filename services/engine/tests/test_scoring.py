import pytest

from profit_compass.config import TRUE_AREAS, Area
from profit_compass.scoring import area_profit, expected_jobs, leads_from_spend, profit

AREA = Area("Test", 100, 40, 0.4, 0.25, 4_000, 2)


def test_hand_calculated_example() -> None:
    jobs = expected_jobs(100, 0.40, 0.25)

    assert jobs == pytest.approx(10)
    assert profit(jobs, 4_000, spend=0) == pytest.approx(40_000)
    assert profit(jobs, 4_000, spend=5_000) == pytest.approx(35_000)


def test_leads_start_at_zero_and_never_pass_the_maximum() -> None:
    assert leads_from_spend(AREA, 0) == 0
    assert leads_from_spend(AREA, 1_000_000) == pytest.approx(100)


def test_first_lead_costs_the_starting_lead_cost() -> None:
    assert 1 / leads_from_spend(AREA, 1) == pytest.approx(40, rel=0.001)


def test_each_extra_step_brings_fewer_leads() -> None:
    totals = [leads_from_spend(AREA, spend) for spend in range(0, 5_000, 500)]
    gains = [b - a for a, b in zip(totals, totals[1:], strict=False)]

    assert gains == sorted(gains, reverse=True)


@pytest.mark.parametrize("area", TRUE_AREAS, ids=lambda a: a.name)
@pytest.mark.parametrize("spend", [500, 1_000, 2_000, 3_000])
def test_average_lead_cost_stays_in_published_range(area: Area, spend: int) -> None:
    assert 30 <= spend / leads_from_spend(area, spend) <= 80


def test_jobs_above_capacity_earn_nothing() -> None:
    # A huge spend would sign about 10 jobs, but the crews can only do 2.
    assert area_profit(AREA, 100_000) == pytest.approx(2 * 4_000 - 100_000)


def test_negative_spend_is_rejected() -> None:
    with pytest.raises(ValueError):
        leads_from_spend(AREA, -1)
