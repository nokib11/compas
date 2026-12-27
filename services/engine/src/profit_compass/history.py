"""What the Compass is allowed to know: a few noisy months, not the true values."""

from collections.abc import Sequence
from dataclasses import dataclass

import numpy as np

from profit_compass.config import Area
from profit_compass.scoring import leads_from_spend
from profit_compass.simulator import Market

PAST_SPEND_RANGE = (1_000, 2_500)  # dollars per area per month
MARKET_SIZE_ERROR = 0.20  # typical error when guessing how many leads an area can give


@dataclass(frozen=True)
class AreaHistory:
    """One area's past months, plus two facts the contractor supplies."""

    name: str
    spends: tuple[float, ...]
    leads: int
    appointments: int
    signed_jobs: int
    signed_profit: float
    market_size_guess: float
    crew_capacity: int

    @property
    def average_spend(self) -> float:
        return sum(self.spends) / len(self.spends)


def generate_history(
    areas: Sequence[Area], months: int, rng: np.random.Generator
) -> list[AreaHistory]:
    """Create a small synthetic record of past campaigns."""
    spends = rng.uniform(*PAST_SPEND_RANGE, (months, len(areas)))
    leads, appointments, signed, signed_profit = Market(areas, months, rng).funnel(spends)
    guesses = [a.max_leads * rng.lognormal(0, MARKET_SIZE_ERROR) for a in areas]
    return [
        AreaHistory(
            name=area.name,
            spends=tuple(float(s) for s in spends[:, i]),
            leads=int(leads[:, i].sum()),
            appointments=int(appointments[:, i].sum()),
            signed_jobs=int(signed[:, i].sum()),
            signed_profit=float(signed_profit[:, i].sum()),
            market_size_guess=float(guesses[i]),
            crew_capacity=area.crew_capacity,
        )
        for i, area in enumerate(areas)
    ]


def estimate_area(history: AreaHistory) -> Area:
    """Turn past totals into the Compass's beliefs about one area."""
    if history.signed_jobs == 0:
        raise ValueError(f"{history.name}: no signed jobs, so there is not enough history")
    return Area(
        name=history.name,
        max_leads=history.market_size_guess,
        starting_lead_cost=_fit_starting_lead_cost(history),
        appointment_rate=history.appointments / history.leads,
        close_rate=history.signed_jobs / history.appointments,
        avg_job_profit=history.signed_profit / history.signed_jobs,
        crew_capacity=history.crew_capacity,
    )


def _fit_starting_lead_cost(history: AreaHistory) -> float:
    """Find the starting cost whose lead curve reproduces the total leads actually seen."""
    low, high = 1.0, 1_000.0
    for _ in range(60):  # halve the range until it is far below a cent
        cost = (low + high) / 2
        trial = Area(history.name, history.market_size_guess, cost, 0, 0, 0, 0)
        if sum(leads_from_spend(trial, s) for s in history.spends) > history.leads:
            low = cost  # too many leads, so leads must cost more
        else:
            high = cost
    return (low + high) / 2
