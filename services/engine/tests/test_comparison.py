import numpy as np
import pytest

from profit_compass.comparison import check_split, compare, report
from profit_compass.config import TRUE_AREAS


def test_compare_on_a_hand_calculated_table() -> None:
    compass = np.array([[10.0, 0.0], [10.0, 0.0], [5.0, 5.0], [0.0, 0.0]])
    rival = np.array([[4.0, 0.0], [10.0, 8.0], [5.0, 5.0], [0.0, 2.0]])

    result = compare(compass, rival, ["A", "B"])  # differences: 6, -8, 0, -2

    assert result.mean_difference == -1
    assert result.win_rate == 0.25
    assert result.tied_months == 1
    assert result.losing_months == 2
    assert result.average_loss == -5
    assert result.worst_difference == -8
    assert result.loss_causes == {"B": 2}


def test_strategy_against_itself_is_always_a_tie() -> None:
    profits = np.ones((3, 2))

    result = compare(profits, profits, ["A", "B"])

    assert (result.tied_months, result.losing_months, result.average_loss) == (3, 0, 0)


def test_compare_rejects_different_shapes() -> None:
    with pytest.raises(ValueError):
        compare(np.ones((3, 2)), np.ones((4, 2)), ["A", "B"])


@pytest.mark.parametrize("split", [[1_000], [-100, 0, 0, 0, 0], [9_000, 9_000, 0, 0, 0]])
def test_bad_user_splits_are_rejected(split: list[int]) -> None:
    with pytest.raises(ValueError):
        check_split(split, TRUE_AREAS, 10_000)


def test_report_is_repeatable_and_labelled_synthetic() -> None:
    first = report([2_000] * 5, 10_000)

    assert first == report([2_000] * 5, 10_000)
    assert first.startswith("SYNTHETIC DATA")
