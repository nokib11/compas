from dataclasses import replace

import pytest

from profit_compass.config import BUDGET, STEP, TRUE_AREAS


def test_there_are_five_areas_with_roofing_lead_costs() -> None:
    assert len({a.name for a in TRUE_AREAS}) == 5
    assert all(30 <= a.starting_lead_cost <= 80 for a in TRUE_AREAS)


def test_budget_is_a_whole_number_of_steps() -> None:
    assert BUDGET % STEP == 0


@pytest.mark.parametrize(
    "change",
    [{"appointment_rate": 1.1}, {"close_rate": -0.1}, {"max_leads": 0}, {"crew_capacity": -1}],
)
def test_impossible_values_are_rejected(change: dict[str, float]) -> None:
    with pytest.raises(ValueError):
        replace(TRUE_AREAS[0], **change)  # type: ignore[arg-type]
