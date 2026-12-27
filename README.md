# Profit Compass

> All data is synthetic. This is an independent prototype, not a JWeis product.

Profit Compass asks one question for a home service contractor: **where should the next ad dollar go to earn the most profit, on jobs the crews can actually take?**

**Status:** the profit engine works and is tested. The "Beat the Compass" game is not built yet.

## Structure

```text
apps/web/           Next.js and TypeScript. Displays results only.
services/engine/    Python and FastAPI. Holds all business logic.
docs/               Architecture and design decisions.
scripts/            Runs engine commands on any operating system.
.github/workflows/  Checks every pull request.
```

## Quick start

Requires Node.js 22+ and Python 3.12+.

```bash
npm run setup   # install everything
npm run dev     # web on http://localhost:3000, engine on http://localhost:8000
npm run compare # run the strategy comparison
npm run check   # format, lint, types and tests
```
