from dataclasses import replace

import numpy as np
import pytest

from profit_compass.config import TRUE_AREAS
from profit_compass.history import AreaHistory, estimate_area, generate_history
from profit_compass.scoring import leads_from_spend

HISTORY = AreaHistory("Test", (1_000.0, 2_000.0), 60, 24, 6, 24_000, 100, 5)


def test_estimates_are_simple_ratios_of_the_record() -> None:
    belief = estimate_area(HISTORY)

    assert belief.appointment_rate == pytest.approx(24 / 60)
    assert belief.close_rate == pytest.approx(6 / 24)
    assert belief.avg_job_profit == pytest.approx(4_000)


def test_fitted_curve_reproduces_the_leads_seen() -> None:
    belief = estimate_area(HISTORY)

    assert sum(leads_from_spend(belief, s) for s in HISTORY.spends) == pytest.approx(60)


def test_beliefs_are_noisy_but_reasonable() -> None:
    history = generate_history(TRUE_AREAS, 6, np.random.default_rng(1))

    for belief, truth in zip(map(estimate_area, history), TRUE_AREAS, strict=True):
        assert belief != truth
        assert belief.close_rate == pytest.approx(truth.close_rate, rel=0.8)


def test_more_history_gives_better_estimates() -> None:
    def error(months: int) -> float:
        history = generate_history(TRUE_AREAS, months, np.random.default_rng(1))
        beliefs = map(estimate_area, history)
        return sum(
            abs(b.close_rate - t.close_rate) for b, t in zip(beliefs, TRUE_AREAS, strict=True)
        )

    assert error(600) < error(6)


def test_history_without_signed_jobs_is_rejected() -> None:
    with pytest.raises(ValueError, match="not enough history"):
        estimate_area(replace(HISTORY, signed_jobs=0))
