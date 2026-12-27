import pytest

from profit_compass.advice import (
    classify_change,
    explain_area,
    explain_forecast,
    explain_steps,
    next_dollar_return,
    predicted_profit,
    recommend,
)
from profit_compass.config import MIN_RETURN_PER_DOLLAR, Area
from profit_compass.scoring import area_profit
from profit_compass.world import build_world

AREA = Area("Test", 100, 40, 0.4, 0.25, 4_000, 2)


def test_predicted_profit_adds_up_the_areas() -> None:
    expected = area_profit(AREA, 500) + area_profit(AREA, 700)

    assert predicted_profit([AREA, AREA], (500, 700)) == pytest.approx(expected)


def test_next_dollar_brings_back_nothing_once_crews_are_full() -> None:
    assert next_dollar_return(AREA, 0) > MIN_RETURN_PER_DOLLAR
    assert next_dollar_return(AREA, 5_000) == pytest.approx(0)


@pytest.mark.parametrize(
    ("spend", "change"), [(1_200, "increase"), (1_050, "maintain"), (800, "reduce")]
)
def test_change_is_measured_against_past_spend(spend: int, change: str) -> None:
    assert classify_change(spend, past=1_000) == change


def test_steps_show_the_numbers_the_formulas_give() -> None:
    # 100 x (1 - e^(-4000/4000)) = 63.2 leads; x 40% x 25% = 6.32 jobs; crews can do 2.
    steps = explain_steps(AREA, 4_000)

    assert [s.result for s in steps[:4]] == ["63.2 leads", "6.32 jobs", "2.00 jobs", "$4,000"]


def test_area_text_covers_every_case() -> None:
    assert "No spend" in explain_area(AREA, 0)
    assert "crews are full" in explain_area(AREA, 4_000)
    assert "next dollar" in explain_area(AREA, 100)


def test_forecast_text_names_the_direction_of_each_error() -> None:
    notes = explain_forecast(predicted=100, with_true_values=120, simulated=90)

    assert "$10 too high" in notes[0]
    assert "$20 too low" in notes[1]
    assert "$30 too high" in notes[2]


def test_recommendation_keeps_money_at_15000_but_not_at_10000() -> None:
    world = build_world()
    small, large = recommend(world, 10_000), recommend(world, 15_000)

    assert small.unspent == 0
    assert large.unspent == 3_000
    assert "stops" in large.stop_reason
    assert all(a.next_dollar_return < MIN_RETURN_PER_DOLLAR for a in large.areas)
