# Formulas

Everything here runs on synthetic data. `npm run compare` prints the experiment, and the **Why?** buttons on the dashboard show these formulas with real numbers filled in.

## Planning (`scoring.py`)

**Leads.** Each extra dollar brings fewer leads than the one before.

```text
leads = L_max × (1 − e^(−spend / k))        k = L_max × starting lead cost
```

`L_max` is the most leads an area can give in a month. Setting `k` this way makes the first lead cost exactly the starting lead cost. The average cost per lead then rises with spend.

**Jobs.** `expected jobs = leads × appointment rate × close rate`

**Profit.** `profit = jobs × average job profit − ad spend`

Example: 100 leads × 40% × 25% = 10 jobs. At $4,000 per job that is $40,000 with no ad spend, or $35,000 after spending $5,000.

**Capacity.** Jobs above what the crews can finish in a month earn $0. They are not moved to the next month.

## Splitting the budget (`allocator.py`)

The Compass hands out the budget in $100 steps. Each step goes to the area where it adds the most profit. Because extra dollars never become more valuable within an area, this finds the best split possible in $100 steps. A test confirms it by trying every split.

**When it stops.** It stops when $1 more is expected to bring back less than $1.20 of job profit. $1.00 is break-even, and $0.20 is a buffer for uncertain estimates. The rest stays unspent.

This rule plans for an average month. In slow months crews have room, so leads beyond the "full" point would still have earned something. That is why the Compass can stop too early: at $15,000 an equal split earns more.

**Max leads strategy.** The same method and the same estimates, but each step goes where it adds the most leads, and the whole budget is spent.

## What the Compass knows (`history.py`)

The Compass never sees the true values. It gets six noisy past months per area and estimates:

- **Appointment rate, close rate and job profit:** simple ratios of the past totals.
- **`L_max`:** a guess that is typically about 20% wrong.
- **Starting lead cost:** the value that makes the lead formula match the total leads actually seen.
- **Crew capacity:** known exactly, because the contractor can count crews.

## The simulated world (`simulator.py`)

The judge does not use the planning formulas. It has a different lead curve:

```text
true leads = n / (1 + n / (2 × L_max))        n = spend / starting lead cost
```

Both curves start alike, but this one flattens more slowly. The simulator then follows individual leads through the funnel. Each month, demand swings by about 20% and the rates by about 15%. Each job's profit swings by about 25%.

All strategies face the same 1,000 months. They meet the same leads in the same order, and more spend only reaches further down the queue.

**What the two sides still share:** both assume that leads turn into appointments and then jobs, that lead curves flatten, and that capacity is a hard limit. A real market could break any of these.

## Comparing strategies (`comparison.py`)

- **Mean difference:** average Compass profit minus rival profit per month.
- **Win rate:** share of months where the Compass earned more. Ties are counted separately.
- **Losing months and worst month:** how often and how badly the Compass lost.
- **Fell behind in:** for each losing month, the area where the Compass trailed most.

## Why the prediction is too high

1. **Capacity limits good months but not bad ones.** Average capped jobs are therefore fewer than the cap applied to average jobs (Jensen's inequality).
2. **The estimates are uncertain.** With six months of data the rates can be well off, and the Compass prefers areas that happen to look better than they are.

## Why these area numbers

They were chosen once, before any comparison was run, and were not changed afterwards. They are assumptions, not JWeis data.

| Area          | Reasoning                                                           |
| ------------- | ------------------------------------------------------------------- |
| Houston North | Healthy margin: about 32% of a $14,000 roof. Largest crew capacity. |
| Sugar Land    | Most and cheapest leads, but about a 12% margin and few crews.      |
| Katy          | About a 28% margin with medium capacity.                            |
| The Woodlands | Small, expensive market with larger jobs.                           |
| Pearland      | Cheaper leads with about a 22% margin.                              |

Starting lead costs sit inside the $30 to $80 roofing range in [JWeis's published benchmarks](https://jweis.com/blog/cost-per-lead-benchmarks-contractors-2026). Tests check that the average cost also stays there from $500 to $3,000 per area.

Sugar Land deliberately creates a conflict between lead volume and profit. That favours the Compass, so its lead over the max leads strategy here should not be read as typical.
