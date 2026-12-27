# Profit Compass

> All data is synthetic. Independent prototype. Not affiliated with or built by JWeis.

**Where should a contractor's next ad dollar go to earn the most profit, on jobs the crews can actually do?**

**[Try the live demo](https://profit-compass-smoky.vercel.app)**

Profit Compass splits a monthly ad budget across five areas using statistics, diminishing returns and crew capacity limits. In **Beat the Compass**, you split the same budget yourself, and 1,000 simulated months show who earns more.

![The game: five areas with sliders](docs/screenshots/play.png)

![The result of a game](docs/screenshots/result.png)

![The dashboard at $15,000](docs/screenshots/dashboard.png)

## Quick start

Requires Node.js 22+ and Python 3.12+. After setup, it runs without internet.

```bash
npm run setup   # install everything, once
npm run demo    # build and start: open http://localhost:4310
```

| Command             | What it does                                               |
| ------------------- | ---------------------------------------------------------- |
| `npm run dev`       | Start both apps and reload when code changes               |
| `npm run compare`   | Print the full strategy report                             |
| `npm run check`     | Format, lint, types and all tests                          |
| `npm run test:e2e`  | Browser test. First run `npx playwright install chromium`  |
| `npm run gen:types` | Update the web app's types after changing the engine's API |

The engine's API documentation is at http://localhost:8310/docs.

## Results

Simulated average profit per month after ad spend, over 1,000 months with seed 2027. The equal split stands in for a sensible person.

| Budget  | Compass | Max leads | Equal split | Compass beats max leads | Compass beats equal split |
| ------- | ------- | --------- | ----------- | ----------------------- | ------------------------- |
| $10,000 | $56,826 | $49,735   | $52,716     | 82.6% of months         | 68.9% of months           |
| $15,000 | $59,923 | $58,786   | $60,354     | 54.7% of months         | 49.2% of months           |

**The Compass does not always win.** At $15,000 it keeps $3,000 unspent, and an equal split that spends everything earns $432 a month more. The Compass plans for an average month, so it stops too early. In slow months the extra leads would still have helped.

**Its predictions are too high.** At $10,000 it predicts $82,957 and the simulation gives $56,826.

## How it is built

```mermaid
flowchart LR
  Player --> Web[apps/web<br/>Next.js]
  Web -->|/api| Engine[services/engine<br/>FastAPI]
  Engine --> Planner[Compass<br/>plans with estimates]
  Engine --> Simulator[Simulator<br/>judges with true values]
```

```text
apps/web/           Next.js and TypeScript. Displays results only.
services/engine/    Python and FastAPI. Holds all business logic.
docs/               Formulas, architecture and design.
scripts/            Runs engine commands on any operating system.
```

Read next: [formulas](docs/formulas.md) and [architecture](docs/architecture.md).

## Limits

- The results show that the method works in this simulation, not that a real contractor would earn the same.
- The five areas were designed so that the most leads and the most profit are in different places. That favours the Compass, so its win rate is not typical.
- Real use would need verified job costs and crew capacity, and a controlled test across areas.
