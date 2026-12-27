"""Settings and the five synthetic areas.

The area numbers were chosen once, before any strategy was compared, and must not be tuned to
change who wins. docs/formulas.md gives the reason for each one.
"""

from dataclasses import dataclass

SEED = 2027
BUDGET = 10_000
BUDGET_CHOICES = (5_000, 10_000, 15_000)
MAX_BUDGET = 100_000
STEP = 100

# Fund the next step only if each extra dollar is expected to bring back at least this much job
# profit. 1.00 is break-even; the extra 0.20 is a buffer because the estimates are uncertain.
MIN_RETURN_PER_DOLLAR = 1.20

HISTORY_MONTHS = 6
SIMULATED_MONTHS = 1_000


@dataclass(frozen=True)
class Area:
    """One service area. Used both for the true values and for the Compass's estimates."""

    name: str
    max_leads: float  # most leads the area can give in a month (L_max)
    starting_lead_cost: float  # cost of the very first lead, in dollars
    appointment_rate: float  # share of leads that become appointments
    close_rate: float  # share of appointments that become signed jobs
    avg_job_profit: float  # dollars per job, before ad spend
    crew_capacity: int  # jobs the crews can finish in a month

    def __post_init__(self) -> None:
        for rate in (self.appointment_rate, self.close_rate):
            if not 0 <= rate <= 1:
                raise ValueError(f"{self.name}: rates must be between 0 and 1")
        if self.max_leads <= 0 or self.starting_lead_cost <= 0:
            raise ValueError(f"{self.name}: max_leads and starting_lead_cost must be positive")
        if self.crew_capacity < 0:
            raise ValueError(f"{self.name}: crew_capacity cannot be negative")


# The true values. Only the simulated world may use these; the Compass never sees them.
TRUE_AREAS = (
    Area("Houston North", 110, 38, 0.36, 0.30, 4_500, 8),
    Area("Sugar Land", 160, 32, 0.35, 0.28, 1_700, 3),
    Area("Katy", 90, 40, 0.35, 0.30, 3_900, 5),
    Area("The Woodlands", 60, 50, 0.33, 0.32, 5_000, 4),
    Area("Pearland", 100, 35, 0.34, 0.27, 3_100, 5),
)

LIMITATIONS = (
    "All data is synthetic. The results show that the method works in this simulation, not that it "
    "would earn the same for a real contractor.",
    "The five areas were designed so that the most leads and the most profit are in different "
    "places. That favours the Compass, so its win rate here is not typical.",
    "The Compass learns from only six noisy months. Its estimates can be well off, and its "
    "predictions are usually too high.",
    "The Compass plans for an average month. Real months go up and down, so it can stop spending "
    "too early. With a large budget, a simple equal split can earn more.",
    "The simulator uses a different lead curve and true rates the Compass never sees. Both still "
    "assume that extra spend brings fewer and fewer leads, and that crew capacity is a hard limit.",
    "Real use would need verified job costs and crew capacity, and a controlled test across areas "
    "before moving any budget.",
)
