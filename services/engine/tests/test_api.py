import pytest
from fastapi.testclient import TestClient

from profit_compass.api import app
from profit_compass.config import TRUE_AREAS

client = TestClient(app)
EQUAL_SPLIT = {area.name: 2_000 for area in TRUE_AREAS}


def test_health_returns_ok() -> None:
    response = client.get("/health")

    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_areas_shows_estimates_and_never_the_true_values() -> None:
    body = client.get("/areas").json()

    assert body["default_budget"] in body["budgets"]
    for shown, truth in zip(body["areas"], TRUE_AREAS, strict=True):
        assert shown["name"] == truth.name
        assert shown["close_rate"] != truth.close_rate
        assert shown["avg_job_profit"] != truth.avg_job_profit


def test_allocate_accounts_for_the_whole_budget() -> None:
    body = client.post("/allocate", json={"budget": 15_000}).json()

    assert sum(a["spend"] for a in body["areas"]) + body["unspent"] == 15_000
    assert [f["strategy"] for f in body["forecasts"]] == ["Compass", "Max leads"]


def test_allocate_handles_a_zero_budget() -> None:
    body = client.post("/allocate", json={"budget": 0}).json()

    assert all(a["spend"] == 0 and a["profit_per_ad_dollar"] is None for a in body["areas"])


def test_evaluate_is_repeatable() -> None:
    request = {"budget": 10_000, "split": EQUAL_SPLIT}

    first = client.post("/evaluate", json=request)

    assert first.status_code == 200
    assert first.json() == client.post("/evaluate", json=request).json()


def test_player_may_keep_money_unspent() -> None:
    response = client.post("/evaluate", json={"budget": 15_000, "split": EQUAL_SPLIT})

    assert response.json()["results"][0]["unspent"] == 5_000


@pytest.mark.parametrize(
    ("split", "message"),
    [
        ({**EQUAL_SPLIT, "Atlantis": 0}, "unknown area: Atlantis"),
        ({"Katy": 100}, "missing area"),
        ({**EQUAL_SPLIT, "Katy": 9_000}, "within the budget"),
        ({**EQUAL_SPLIT, "Katy": -1}, "non-negative"),
    ],
)
def test_bad_splits_get_a_clear_error(split: dict[str, int], message: str) -> None:
    response = client.post("/evaluate", json={"budget": 10_000, "split": split})

    assert response.status_code == 422
    assert message in response.json()["detail"]


@pytest.mark.parametrize("budget", [-1, 1_000_000, "lots"])
def test_bad_budgets_are_rejected(budget: object) -> None:
    assert client.post("/allocate", json={"budget": budget}).status_code == 422
    body = {"budget": budget, "split": EQUAL_SPLIT}
    assert client.post("/evaluate", json=body).status_code == 422


def test_assumptions_state_that_data_is_synthetic() -> None:
    body = client.get("/assumptions").json()

    assert "synthetic" in body["limitations"][0]
    assert body["min_return_per_dollar"] == 1.2
