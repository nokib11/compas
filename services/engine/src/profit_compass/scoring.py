"""The Compass's planning formulas. Explained in docs/formulas.md."""

import math

from profit_compass.config import Area


def leads_from_spend(area: Area, spend: float) -> float:
    """Expected leads. Each extra dollar brings fewer leads than the one before."""
    if spend < 0:
        raise ValueError("spend cannot be negative")
    k = area.max_leads * area.starting_lead_cost
    return area.max_leads * (1 - math.exp(-spend / k))


def expected_jobs(leads: float, appointment_rate: float, close_rate: float) -> float:
    return leads * appointment_rate * close_rate


def profit(jobs: float, avg_job_profit: float, spend: float) -> float:
    return jobs * avg_job_profit - spend


def area_profit(area: Area, spend: float) -> float:
    """Expected profit after ad spend. Jobs above crew capacity earn nothing."""
    leads = leads_from_spend(area, spend)
    jobs = expected_jobs(leads, area.appointment_rate, area.close_rate)
    return profit(min(jobs, area.crew_capacity), area.avg_job_profit, spend)
