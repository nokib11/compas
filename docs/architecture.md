# Architecture

```mermaid
flowchart LR
  Player --> Web[apps/web<br/>Next.js]
  Web -->|JSON over HTTP| Engine[services/engine<br/>FastAPI]
  Engine --> Data[(Synthetic data)]
```

## Rules

1. All business logic lives in the engine. The web app only displays results.
2. All data is synthetic and generated with a fixed random seed, so a demo always shows the same numbers.
3. The demo runs on one laptop without internet.
4. No "AI" or "self-learning" claims. The method is rules and statistics.
