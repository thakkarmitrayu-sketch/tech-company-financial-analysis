# Tech Company Financial Analysis

A small Python project that pulls real financial data for 5 major tech
companies, computes key ratios, and visualizes how they compare.

## What it does
- Pulls the last 5 years of **revenue** and **net income** for Apple,
  Microsoft, Google, Amazon, and Meta using the `yfinance` library.
- Calculates **profit margin** for each company, each year.
- Generates two charts:
  - Revenue over time (all 5 companies)
  - Profit margin comparison (most recent fiscal year)
- Prints a one-line takeaway: which company grew revenue fastest, and
  which is most profitable.

## Why
This started as a resume project to show I can go from raw financial
data to a business-relevant insight — the kind of task a data analyst
or FP&A role actually involves, without needing deep IB/quant tooling.

## How to run
**Easiest (no install):** Open [Google Colab](https://colab.research.google.com),
paste in `main.py`, and run it.

**Locally:**
```bash
pip install yfinance pandas matplotlib
python main.py
```

## Output
- `financial_data.csv` — the raw pulled data
- `revenue_over_time.png` — revenue trend chart
- `profit_margin_comparison.png` — margin comparison chart

## Key takeaway
> Meta had the fastest revenue growth of the group, up ~72% from 2022 to
> 2025 ($117B → $201B). Microsoft had the highest profit margin in the
> most recent fiscal year (~36%), narrowly ahead of Google (~33%).
> Amazon posted a negative margin in 2022 but climbed to ~11% by 2025 —
> the clearest turnaround story in the data.

## Tools used
Python, pandas, matplotlib, yfinance

---

## Part 2: Trading Comparable Companies Analysis (`comps.py`)

Values **Meta (META)** against Apple, Microsoft, Alphabet and Amazon using
trading multiples, the way a banker builds a comps table.

### Method
1. Pull price, shares, debt, cash and last-twelve-months (LTM) revenue,
   EBITDA and EPS for each company with `yfinance`.
2. Build **enterprise value** bottom-up: Market Cap + Total Debt − Cash.
3. Calculate **EV/Revenue, EV/EBITDA and P/E** for every company.
4. Take the peers' 25th percentile, median, mean and 75th percentile
   (Meta is left out so it is not compared with itself).
5. Apply peer multiples to Meta's own metrics. For the EV multiples,
   subtract net debt to get equity value, then divide by shares, giving an
   **implied share price** for each method.
6. Plot a **football field** chart of the implied price ranges against the
   current price.

### Run
```bash
pip install yfinance pandas matplotlib
python comps.py          # values META by default
python comps.py MSFT     # or value any of the five instead
```

### Output
- `comps_table.csv`: market data, enterprise value, LTM metrics and multiples
- `implied_valuation.csv`: implied share price by method and percentile
- `comps_football_field.png`: valuation range chart

### Result (run Dec 17, 2026; live market data, so numbers move daily)
> Peer multiples imply META at **$561–$918 per share** (median **$765**)
> vs **$703.80** at the time of the run, about **9% upside**. EV/EBITDA gives the
> tightest and highest range ($727–$918), since Meta trades at 15.8x EBITDA
> vs a peer median of 17.1x despite a 48% EBITDA margin. P/E gives the
> lowest range, because Alphabet's low P/E (14.6x) pulls the peer set down.

### Limitations
- LTM figures only (no forward estimates); Yahoo Finance data is not
  adjusted for one-time items.
- Small peer set (4 companies) with different business models, so the
  ranges are wide.
