# Big Tech Financial Analysis and Trading Comps Valuation

![Python](https://img.shields.io/badge/Python-3.9%2B-3776AB?logo=python&logoColor=white)
![pandas](https://img.shields.io/badge/pandas-data%20analysis-150458?logo=pandas&logoColor=white)
![matplotlib](https://img.shields.io/badge/matplotlib-charts-11557c)
![Data](https://img.shields.io/badge/data-Yahoo%20Finance-6001d2)

A two-part Python project that pulls real financial data for Apple, Microsoft, Alphabet, Amazon and Meta, compares their growth and profitability, and then values **Meta** with a **trading comparable companies analysis**, the same relative valuation method used in investment banking.

**Author:** Mitrayu (Mitch) Thakkar, Finance, University of Illinois Chicago

---

## Key Results

| | |
|---|---|
| **Implied META value** | **$561 to $918 per share** (peer 25th to 75th percentile) |
| **Median implied price** | **$765**, vs **$703.80** at the time of the run (about 9% upside) |
| **Tightest range** | EV/EBITDA, $727 to $918. Meta trades at 15.8x EBITDA vs a 17.1x peer median despite a 48% EBITDA margin |
| **Lowest range** | P/E, $561 to $772. Alphabet's low P/E (14.6x) pulls the peer P/E range down; without Alphabet the floor rises to $638 |
| **Fastest grower** | Meta, revenue up 72% from fiscal 2022 to 2025 ($117B to $201B) |
| **Most profitable** | Microsoft, 36.1% net margin in its latest fiscal year |

<p align="center">
  <img src="charts/comps_football_field.png" alt="Meta trading comps football field" width="850">
</p>

> Valuation data as of December 17, 2026. Market prices change daily, so a fresh run will give different numbers.

---

## Part 1: Financial Performance Comparison (`main.py`)

Pulls four fiscal years of revenue and net income for each company, calculates net profit margins and revenue growth, and charts the results.

<p align="center">
  <img src="charts/revenue_over_time.png" alt="Annual revenue by company" width="49%">
  <img src="charts/profit_margin_comparison.png" alt="Net profit margin by company" width="49%">
</p>

**Findings**
- **Meta grew fastest:** revenue rose about 72% from 2022 to 2025, the strongest growth in the group.
- **Microsoft is the most profitable:** a 36.1% net margin, ahead of Alphabet (32.8%) and Meta (30.1%).
- **Amazon is the turnaround story:** a net loss in 2022 (margin of -0.5%) became a 10.8% margin by 2025.
- **Apple is the slowest grower:** revenue was roughly flat from 2022 to 2024 before picking up in fiscal 2025.

---

## Part 2: Trading Comparable Companies Analysis (`comps.py`)

Values Meta against Apple, Microsoft, Alphabet and Amazon using last-twelve-months (LTM) trading multiples.

### Methodology
1. **Gather inputs:** share price, diluted shares, total debt, cash, and LTM revenue, EBITDA and EPS for each company.
2. **Build enterprise value:** Market Cap + Total Debt − Cash.
3. **Calculate multiples:** EV/Revenue, EV/EBITDA and P/E for every company.
4. **Benchmark the peers:** take the 25th percentile, median, mean and 75th percentile of each multiple, leaving Meta out so it is not compared with itself.
5. **Back into share price:** apply the peer multiples to Meta's own metrics. For EV multiples, subtract net debt to get equity value, then divide by diluted shares.
6. **Visualize:** plot the implied ranges against the current price in a football field chart.
7. **Stress-test the peer set:** re-run the whole valuation with each peer removed, one at a time.

### Comparable Companies (LTM, $ billions except per-share data)

| Company | Price | Market Cap | Enterprise Value | Revenue | EBITDA | EBITDA Margin | EV/Revenue | EV/EBITDA | P/E |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Apple | $328.73 | $4,777 | $4,815 | $478.8 | $171.5 | 35.8% | 10.1x | 28.1x | 36.6x |
| Microsoft | $439.20 | $3,262 | $3,331 | $346.4 | $205.7 | 59.4% | 9.6x | 16.2x | 22.9x |
| Alphabet | $279.92 | $3,441 | $3,327 | $471.1 | $185.5 | 39.4% | 7.1x | 17.9x | 14.6x |
| Amazon | $259.43 | $2,805 | $2,996 | $797.5 | $183.7 | 23.0% | 3.8x | 16.3x | 20.6x |
| **Peer median** | | | | | | | **8.3x** | **17.1x** | **21.8x** |
| **Meta (target)** | **$703.80** | **$1,799** | **$1,831** | **$241.6** | **$116.2** | **48.1%** | **7.6x** | **15.8x** | **24.0x** |

### Implied Meta Share Price

| Method | 25th Pct | Median | Mean | 75th Pct |
|---|---:|---:|---:|---:|
| EV / LTM Revenue | $577 | $775 | $708 | $906 |
| EV / LTM EBITDA | $727 | $765 | $879 | $918 |
| Price / LTM EPS | $561 | $638 | $695 | $772 |

### Interpretation
- **Upside on most methods.** Two of the three median values sit above the current price, and the median across methods ($765) implies about 9% upside.
- **EV/EBITDA is the strongest signal.** Meta's EBITDA margin (48%) is well above the peer average, yet it trades at a lower EV/EBITDA multiple than the peer median, so even the 25th percentile implies a price above today's.
- **P/E is held down by Alphabet.** At 14.6x, Alphabet's P/E pulls the low end of the peer range down, which is why P/E produces the lowest range of the three methods.

### Peer Sensitivity: How Much Does Peer Choice Matter?

Implied Meta share price (peer 25th to 75th percentile) with each peer removed:

| Peer set | EV / Revenue | EV / EBITDA | P / E |
|---|---:|---:|---:|
| **All four peers** | **$577 – $906** | **$727 – $918** | **$561 – $772** |
| Without Apple | $499 – $775 | $726 – $765 | $517 – $638 |
| Without Microsoft | $499 – $796 | $765 – $1,033 | $517 – $839 |
| Without Alphabet | $619 – $917 | $726 – $996 | $638 – $872 |
| Without Amazon | $775 – $917 | $763 – $1,033 | $550 – $872 |

- **Alphabet drives the low P/E range.** Removing it lifts the P/E floor by $77 (from $561 to $638), and P/E no longer has the lowest floor of the three methods.
- **Every peer matters.** Dropping any one company moves at least one end of a range by roughly $100 or more, which is why a real comps analysis spends so much time defending the peer set.

### Limitations
- Uses LTM figures only, with no forward estimates. Most bankers would also look at NTM (next twelve months) multiples.
- Yahoo Finance data is not adjusted for one-time items, so EBITDA and EPS are not "clean."
- The peer set is small (four companies) and the business models differ a lot (hardware, cloud, retail, advertising), so the ranges are wide.

---

## Project Structure

```
.
├── main.py            # Part 1: revenue, net income and margin comparison
├── comps.py           # Part 2: trading comps, football field, peer sensitivity
├── style.py           # shared chart styling
├── requirements.txt
├── data/
│   ├── financial_data.csv      # annual revenue, net income, margins
│   ├── comps_table.csv         # market data, EV, LTM metrics, multiples
│   ├── implied_valuation.csv   # implied share price by method
│   └── peer_sensitivity.csv    # implied prices with each peer removed
└── charts/
    ├── revenue_over_time.png
    ├── profit_margin_comparison.png
    └── comps_football_field.png
```

## How to Run

```bash
git clone https://github.com/thakkarmitrayu-sketch/tech-company-financial-analysis.git
cd tech-company-financial-analysis
pip install -r requirements.txt

python main.py              # Part 1 with live data
python comps.py             # Part 2, values META by default
python comps.py MSFT        # value any of the five companies instead
```

To rebuild the charts from the saved data in `data/` without pulling new prices, add `--from-csv`:

```bash
python main.py --from-csv
python comps.py --from-csv
```

**No install option:** open [Google Colab](https://colab.research.google.com), upload the `.py` files, and run them there.

## Tools

Python, pandas, matplotlib, yfinance

---

*This project is for educational purposes and is not investment advice.*
