# Architecture

One request, from the player to the answer:

```mermaid
sequenceDiagram
  Player->>Web app: Moves sliders, presses Run
  Web app->>Engine: POST /evaluate {budget, split}
  Engine->>Engine: Compass and max leads split the same budget
  Engine->>Engine: Same 1,000 months for all three
  Engine-->>Web app: Averages, wins, histogram, true values
```

## The engine, file by file

| File            | Job                                                       |
| --------------- | --------------------------------------------------------- |
| `config.py`     | Settings, the five areas and the limitations text         |
| `scoring.py`    | The planning formulas                                     |
| `allocator.py`  | Splits a budget in $100 steps                             |
| `simulator.py`  | The random months that judge every strategy               |
| `history.py`    | Creates six past months and turns them into estimates     |
| `world.py`      | Builds the past, the estimates and the future months once |
| `comparison.py` | Compares two strategies and prints the report             |
| `advice.py`     | The recommendation and the reason behind each number      |
| `game.py`       | Judges a player's split                                   |
| `schemas.py`    | The shape of every request and response                   |
| `api.py`        | The web addresses                                         |

## Rules

1. **All business logic lives in the engine.** The web app formats and displays. Its types are generated from the engine's API, so the two cannot drift apart unnoticed.
2. **The Compass never sees the true values.** The API shows them only in the result of a game.
3. **Every strategy faces the same random months.** The seed is fixed, so a demo always shows the same numbers.
4. **It runs on one laptop without internet.** There is no database, because nothing needs to be stored.
5. **Rules and statistics first.** Six months of data is far too little to train a model, and these formulas can be checked by hand.
