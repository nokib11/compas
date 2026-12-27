import numpy as np
import pytest

from profit_compass.allocator import allocate_for_profit
from profit_compass.config import TRUE_AREAS
from profit_compass.game import build_histogram, evaluate, explain_result, judge, order_split
from profit_compass.world import build_world

NAMES = [a.name for a in TRUE_AREAS]


def test_split_is_put_in_engine_order() -> None:
    split = {name: i * 100 for i, name in enumerate(NAMES)}

    assert order_split(dict(reversed(split.items())), 10_000) == (0, 100, 200, 300, 400)


def test_histogram_counts_every_decided_month_and_splits_at_zero() -> None:
    differences = np.array([-250.0, -50.0, 0.0, 30.0, 120.0])

    bins = build_histogram(differences)

    assert sum(b.months for b in bins) == 4
    assert sum(b.months for b in bins if b.high <= 0) == 2
    assert all(b.high <= 0 or b.low >= 0 for b in bins)


def test_histogram_of_a_perfect_tie_is_empty() -> None:
    assert build_histogram(np.zeros(3)) == []


@pytest.mark.parametrize(
    ("differences", "verdict"),
    [
        ([0, 0], "A perfect tie"),
        ([-100, 101], "Too close to call"),
        ([100, 101], "You beat the Compass"),
        ([-100, -101], "The Compass earned more"),
    ],
)
def test_verdict_is_honest(differences: list[float], verdict: str) -> None:
    assert judge(np.array(differences, dtype=np.float64)) == verdict


def test_explanation_names_the_best_and_worst_area() -> None:
    text = explain_result(np.array([500.0, -900.0, 0.0, 0.0, 0.0]))

    assert "gained most in Houston North: $500" in text
    assert "fell behind most in Sugar Land: $900" in text
    assert "same" in explain_result(np.zeros(5))


def test_copying_the_compass_ties_every_month() -> None:
    world = build_world()
    result = evaluate(world, 10_000, allocate_for_profit(world.beliefs, 10_000))

    assert result.verdict == "A perfect tie"
    assert result.head_to_head.ties == result.months


def test_counts_and_differences_agree_with_the_strategy_averages() -> None:
    result = evaluate(build_world(), 10_000, (2_000,) * 5)
    you, compass, _ = result.results
    duel = result.head_to_head

    assert duel.wins + duel.ties + duel.losses == result.months
    assert duel.mean_difference == pytest.approx(you.mean - compass.mean)
    assert sum(a.mean_difference for a in result.areas) == pytest.approx(duel.mean_difference)
    assert sum(b.months for b in result.histogram) == duel.wins + duel.losses
