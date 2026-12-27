"""The simulated world that judges every strategy.

It shares no formulas with scoring.py: it uses a different lead curve and follows individual leads
through the funnel with random luck. Run every strategy on the same Market object, so all of them
face exactly the same months.
"""

from collections.abc import Sequence

import numpy as np
from numpy.typing import NDArray

from profit_compass.config import Area

Floats = NDArray[np.float64]
Ints = NDArray[np.int64]

DEMAND_NOISE = 0.20  # monthly swing in lead volume, and so in cost per lead
RATE_NOISE = 0.15  # monthly swing in appointment and close rates
JOB_PROFIT_NOISE = 0.25  # job-to-job swing in profit


def true_mean_leads(area: Area, spend: Floats) -> Floats:
    """A saturating (Hill) curve: starts like the Compass's curve but flattens more slowly."""
    leads_at_first_price = spend / area.starting_lead_cost
    return leads_at_first_price / (1 + leads_at_first_price / (2 * area.max_leads))


class Market:
    """Many random months in every area, fixed before any strategy spends money."""

    def __init__(self, areas: Sequence[Area], months: int, rng: np.random.Generator) -> None:
        self.areas = tuple(areas)
        self.months = months
        monthly = (months, len(areas))
        # Far more possible leads than any budget can reach (the true ceiling is 2 x max_leads).
        per_lead = (*monthly, int(4 * max(a.max_leads for a in areas)) + 50)

        def swing(size: float) -> Floats:
            """Random multiplier that averages 1."""
            return rng.lognormal(-(size**2) / 2, size, monthly)

        self._demand = swing(DEMAND_NOISE)
        appointment = np.array([a.appointment_rate for a in areas]) * swing(RATE_NOISE)
        close = np.array([a.close_rate for a in areas]) * swing(RATE_NOISE)

        # Leads arrive in a fixed order; spending more only reaches further down the same queue.
        self._arrival = rng.exponential(size=per_lead).cumsum(axis=2)
        self._books = rng.random(per_lead) < appointment[:, :, None]
        self._signs = self._books & (rng.random(per_lead) < close[:, :, None])
        average = np.array([a.avg_job_profit for a in areas])[None, :, None]
        self._job_profit = average * rng.normal(1, JOB_PROFIT_NOISE, per_lead)

    def funnel(self, spends: Floats) -> tuple[Ints, Ints, Ints, Floats]:
        """Leads, appointments, signed jobs and total signed profit, per month and area.

        `spends` is dollars per area, or per month and area.
        """
        if np.any(spends < 0):
            raise ValueError("spend cannot be negative")
        reached, signed = self._outcomes(spends)
        return (
            reached.sum(axis=2),
            (reached & self._books).sum(axis=2),
            signed.sum(axis=2),
            np.where(signed, self._job_profit, 0.0).sum(axis=2),
        )

    def profits(self, spends: Sequence[float]) -> Floats:
        """Profit after ad spend, per month and area. Signed jobs beyond capacity earn nothing."""
        spend = np.asarray(spends, dtype=np.float64)
        if spend.shape != (len(self.areas),) or np.any(spend < 0):
            raise ValueError("give one non-negative spend per area")
        _, signed = self._outcomes(spend)
        capacity = np.array([a.crew_capacity for a in self.areas])[None, :, None]
        done = signed & (signed.cumsum(axis=2) <= capacity)
        earned: Floats = np.where(done, self._job_profit, 0.0).sum(axis=2)
        return earned - spend

    def _outcomes(self, spends: Floats) -> tuple[NDArray[np.bool_], NDArray[np.bool_]]:
        by_month = np.broadcast_to(spends, (self.months, len(self.areas)))
        mean = np.stack([true_mean_leads(a, by_month[:, i]) for i, a in enumerate(self.areas)], 1)
        reached = self._arrival <= (mean * self._demand)[:, :, None]
        return reached, reached & self._signs
