"""Builds the one shared experiment: past months, the Compass's beliefs, and the future months."""

from dataclasses import dataclass
from functools import lru_cache

import numpy as np

from profit_compass.config import HISTORY_MONTHS, SEED, SIMULATED_MONTHS, TRUE_AREAS, Area
from profit_compass.history import AreaHistory, estimate_area, generate_history
from profit_compass.simulator import Market


@dataclass(frozen=True)
class World:
    history: tuple[AreaHistory, ...]
    beliefs: tuple[Area, ...]
    market: Market


@lru_cache(maxsize=1)  # the same seed always gives the same world, so build it once
def build_world(seed: int = SEED) -> World:
    history_rng, market_rng = np.random.default_rng(seed).spawn(2)
    history = tuple(generate_history(TRUE_AREAS, HISTORY_MONTHS, history_rng))
    return World(
        history=history,
        beliefs=tuple(estimate_area(h) for h in history),
        market=Market(TRUE_AREAS, SIMULATED_MONTHS, market_rng),
    )
