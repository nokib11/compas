import numpy as np
import pytest

from profit_compass.config import TRUE_AREAS, Area
from profit_compass.scoring import leads_from_spend
from profit_compass.simulator import Market, true_mean_leads

SPLIT = [2_000.0] * 5


def make_market(areas: tuple[Area, ...] = TRUE_AREAS, months: int = 1_000) -> Market:
    return Market(areas, months, np.random.default_rng(1))


def test_true_curve_differs_from_the_planning_curve() -> None:
    area = TRUE_AREAS[0]
    spend = 10_000

    true_leads = true_mean_leads(area, np.array([spend]))[0]

    assert abs(true_leads - leads_from_spend(area, spend)) > 5


def test_same_seed_gives_the_same_profits() -> None:
    assert np.array_equal(make_market().profits(SPLIT), make_market().profits(SPLIT))


def test_average_leads_and_jobs_match_the_true_values() -> None:
    leads, appointments, jobs, signed_profit = make_market().funnel(np.array(SPLIT))

    for i, area in enumerate(TRUE_AREAS):
        expected = true_mean_leads(area, np.array([2_000.0]))[0]
        assert leads[:, i].mean() == pytest.approx(expected, rel=0.05)
        assert appointments[:, i].sum() / leads[:, i].sum() == pytest.approx(
            area.appointment_rate, rel=0.05
        )
        assert jobs[:, i].sum() / appointments[:, i].sum() == pytest.approx(
            area.close_rate, rel=0.08
        )
        assert signed_profit[:, i].sum() / jobs[:, i].sum() == pytest.approx(
            area.avg_job_profit, rel=0.05
        )


def test_more_spend_never_loses_a_lead_in_any_month() -> None:
    market = make_market(months=100)

    fewer, *_ = market.funnel(np.array(SPLIT))
    more, *_ = market.funnel(np.array(SPLIT) + 500)

    assert np.all(more >= fewer)


def test_area_without_crews_only_loses_the_ad_spend() -> None:
    area = Area("No crews", 100, 40, 0.4, 0.25, 4_000, 0)

    assert np.all(make_market((area,)).profits([1_000]) == -1_000)


def test_no_spend_means_no_profit() -> None:
    assert np.all(make_market().profits([0] * 5) == 0)


@pytest.mark.parametrize("spends", [[-1.0, 0, 0, 0, 0], [1_000.0]])
def test_bad_spends_are_rejected(spends: list[float]) -> None:
    with pytest.raises(ValueError):
        make_market(months=1).profits(spends)
    with pytest.raises(ValueError):
        make_market(months=1).funnel(np.array([-1.0] * 5))
