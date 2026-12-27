"""HTTP API for the engine. The web app reaches it through its own /api path."""

import json
from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

from fastapi import FastAPI, HTTPException

from profit_compass import config
from profit_compass.advice import recommend
from profit_compass.game import evaluate, order_split
from profit_compass.schemas import (
    AllocateRequest,
    Allocation,
    AreaEstimate,
    Assumptions,
    EvaluateRequest,
    Evaluation,
    Setup,
)
from profit_compass.world import build_world


@asynccontextmanager
async def lifespan(_: FastAPI) -> AsyncIterator[None]:
    build_world()  # so the first visitor does not wait
    yield


app = FastAPI(
    title="Profit Compass Engine",
    description="Synthetic data only. An independent prototype.",
    lifespan=lifespan,
)


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.get("/areas")
def areas() -> Setup:
    """Everything a player may know before the game: estimates, never the true values."""
    world = build_world()
    return Setup(
        budgets=list(config.BUDGET_CHOICES),
        default_budget=config.BUDGET,
        step=config.STEP,
        history_months=config.HISTORY_MONTHS,
        simulated_months=config.SIMULATED_MONTHS,
        seed=config.SEED,
        areas=[
            AreaEstimate(
                name=belief.name,
                starting_lead_cost=belief.starting_lead_cost,
                appointment_rate=belief.appointment_rate,
                close_rate=belief.close_rate,
                avg_job_profit=belief.avg_job_profit,
                crew_capacity=belief.crew_capacity,
                past_average_spend=past.average_spend,
                past_leads=past.leads,
                past_signed_jobs=past.signed_jobs,
            )
            for belief, past in zip(world.beliefs, world.history, strict=True)
        ],
    )


@app.post("/allocate")
def allocate(request: AllocateRequest) -> Allocation:
    """The Compass's recommended split, with the reason for every number."""
    return recommend(build_world(), request.budget)


@app.post("/evaluate")
def evaluate_split(request: EvaluateRequest) -> Evaluation:
    """Run a player's split and the Compass through the same simulated months."""
    try:
        split = order_split(request.split, request.budget)
    except ValueError as error:
        raise HTTPException(status_code=422, detail=str(error)) from error
    return evaluate(build_world(), request.budget, split)


@app.get("/assumptions")
def assumptions() -> Assumptions:
    return Assumptions(
        history_months=config.HISTORY_MONTHS,
        simulated_months=config.SIMULATED_MONTHS,
        seed=config.SEED,
        step=config.STEP,
        min_return_per_dollar=config.MIN_RETURN_PER_DOLLAR,
        limitations=list(config.LIMITATIONS),
    )


if __name__ == "__main__":  # used by "npm run gen:types"
    print(json.dumps(app.openapi()))
