"""
Part 2: Trading Comparable Companies Analysis
---------------------------------------------
Values one target company against its peers using trading multiples.

Steps
1. Pull market data and last-twelve-months (LTM) financials for each company.
2. Build enterprise value bottom-up: Market Cap + Total Debt - Cash.
3. Calculate EV/Revenue, EV/EBITDA and P/E for every company.
4. Take the peers' 25th percentile, median, mean and 75th percentile multiples
   (the target is left out, so it is not compared with itself).
5. Apply the peer multiples to the target's own metrics to get an implied
   share price range, and compare it with the current share price.
6. Re-run the valuation with each peer removed (peer sensitivity).

Usage
    python comps.py              # value META with live data
    python comps.py MSFT         # value any of the five instead
    python comps.py --from-csv   # rebuild outputs from data/comps_table.csv
"""

import argparse
from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd
from matplotlib.ticker import FuncFormatter

from style import ACCENT, COMPANY_NAMES, NAVY, add_footnote, apply_style

TICKERS = ["AAPL", "MSFT", "GOOGL", "AMZN", "META"]
MULTIPLES = ["EV/Revenue", "EV/EBITDA", "P/E"]
DATA_DIR = Path("data")
CHART_DIR = Path("charts")
COMPS_FILE = DATA_DIR / "comps_table.csv"
IMPLIED_FILE = DATA_DIR / "implied_valuation.csv"
SENSITIVITY_FILE = DATA_DIR / "peer_sensitivity.csv"


def get_market_data(ticker):
    """Pull price, share count, capital structure and LTM metrics for one ticker."""
    import yfinance as yf

    info = yf.Ticker(ticker).info
    price = info.get("currentPrice") or info.get("regularMarketPrice")
    shares = info.get("sharesOutstanding")
    market_cap = info.get("marketCap") or price * shares
    debt = info.get("totalDebt") or 0
    cash = info.get("totalCash") or 0
    return {
        "Ticker": ticker,
        "Price": price,
        "Diluted Shares (B)": market_cap / price / 1e9,
        "Market Cap ($B)": market_cap / 1e9,
        "Total Debt ($B)": debt / 1e9,
        "Cash ($B)": cash / 1e9,
        "Enterprise Value ($B)": (market_cap + debt - cash) / 1e9,
        "LTM Revenue ($B)": info["totalRevenue"] / 1e9,
        "LTM EBITDA ($B)": info["ebitda"] / 1e9,
        "LTM EPS": info["trailingEps"],
    }


def build_comps():
    rows = []
    for t in TICKERS:
        try:
            rows.append(get_market_data(t))
            print(f"Pulled market data for {t}")
        except Exception as e:  # keep going if one ticker fails
            print(f"Failed for {t}: {e}")
    comps = pd.DataFrame(rows).set_index("Ticker")
    comps["EV/Revenue"] = comps["Enterprise Value ($B)"] / comps["LTM Revenue ($B)"]
    comps["EV/EBITDA"] = comps["Enterprise Value ($B)"] / comps["LTM EBITDA ($B)"]
    comps["P/E"] = comps["Price"] / comps["LTM EPS"]
    comps["EBITDA Margin (%)"] = comps["LTM EBITDA ($B)"] / comps["LTM Revenue ($B)"] * 100
    return comps


def value_target(comps, target):
    """Apply peer multiples to the target and return (peer stats, implied prices)."""
    peers = comps.drop(index=target)
    stats = pd.DataFrame({
        "25th Pct": peers[MULTIPLES].quantile(0.25),
        "Median": peers[MULTIPLES].median(),
        "Mean": peers[MULTIPLES].mean(),
        "75th Pct": peers[MULTIPLES].quantile(0.75),
    }).T

    t = comps.loc[target]
    net_debt = t["Total Debt ($B)"] - t["Cash ($B)"]
    shares = t["Diluted Shares (B)"]

    def implied_price(multiple, value):
        if multiple == "EV/Revenue":
            return (value * t["LTM Revenue ($B)"] - net_debt) / shares
        if multiple == "EV/EBITDA":
            return (value * t["LTM EBITDA ($B)"] - net_debt) / shares
        return value * t["LTM EPS"]  # P/E

    implied = pd.DataFrame(
        {m: [implied_price(m, stats.loc[s, m]) for s in stats.index] for m in MULTIPLES},
        index=stats.index,
    ).T
    return stats, implied


def peer_sensitivity(comps, target):
    """Re-run the valuation with each peer removed to show how much peer choice matters."""
    rows = {}
    scenarios = [("All peers", None)] + [
        (f"Without {COMPANY_NAMES.get(p, p)}", p) for p in comps.index if p != target
    ]
    for label, drop in scenarios:
        subset = comps if drop is None else comps.drop(index=drop)
        _, implied = value_target(subset, target)
        rows[label] = {
            f"{m} {stat}": implied.loc[m, stat]
            for m in MULTIPLES for stat in ["25th Pct", "Median", "75th Pct"]
        }
    return pd.DataFrame(rows).T


def plot_football_field(implied, target, price):
    labels = {"EV/Revenue": "EV / LTM Revenue", "EV/EBITDA": "EV / LTM EBITDA", "P/E": "Price / LTM EPS"}
    fig, ax = plt.subplots(figsize=(10, 4.8))
    for i, m in enumerate(MULTIPLES):
        lo, med, hi = implied.loc[m, ["25th Pct", "Median", "75th Pct"]]
        ax.barh(i, hi - lo, left=lo, height=0.5, color=NAVY, alpha=0.9)
        ax.plot([med, med], [i - 0.25, i + 0.25], color="white", linewidth=2.5)
        ax.text(lo + 4, i, f"${lo:,.0f}", ha="left", va="center", fontsize=9.5, color="white", fontweight="bold", zorder=5)
        ax.text(hi - 4, i, f"${hi:,.0f}", ha="right", va="center", fontsize=9.5, color="white", fontweight="bold", zorder=5)
        ax.text(med, i + 0.36, f"Median ${med:,.0f}", ha="center", va="bottom", fontsize=8.5, color=NAVY)
    ax.axvline(price, color=ACCENT, linestyle="--", linewidth=1.8, zorder=3)
    ax.text(price + 6, len(MULTIPLES) - 0.3, f"Current price ${price:,.2f}", color=ACCENT,
            ha="left", va="center", fontsize=9.5, fontweight="bold",
            bbox=dict(facecolor="white", edgecolor="none", pad=2), zorder=5)
    ax.set_yticks(range(len(MULTIPLES)), [labels[m] for m in MULTIPLES])
    ax.set_ylim(-0.6, len(MULTIPLES) - 0.05)
    lo_all, hi_all = implied["25th Pct"].min(), implied["75th Pct"].max()
    pad = (hi_all - lo_all) * 0.18
    ax.set_xlim(min(lo_all, price) - pad, max(hi_all, price) + pad)
    ax.xaxis.set_major_formatter(FuncFormatter(lambda v, _: f"${v:,.0f}"))
    ax.set_xlabel("Implied share price (bars span peer 25th to 75th percentile)")
    ax.grid(axis="y", visible=False)
    ax.set_title(f"{COMPANY_NAMES.get(target, target)} ({target}) Valuation: Trading Comps Football Field")
    add_footnote(fig, "Peers: Apple, Microsoft, Alphabet, Amazon. LTM figures from Yahoo Finance via yfinance.")
    fig.savefig(CHART_DIR / "comps_football_field.png")
    plt.close(fig)


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("target", nargs="?", default="META", help="ticker to value (default META)")
    parser.add_argument("--from-csv", action="store_true", help="rebuild outputs from saved comps table")
    args = parser.parse_args()
    target = args.target.upper()

    apply_style()
    DATA_DIR.mkdir(exist_ok=True)
    CHART_DIR.mkdir(exist_ok=True)

    comps = pd.read_csv(COMPS_FILE, index_col=0) if args.from_csv else build_comps()
    stats, implied = value_target(comps, target)
    price = comps.loc[target, "Price"]

    pd.set_option("display.width", 200, "display.max_columns", None, "display.float_format", "{:,.1f}".format)
    print("\nComparable companies (LTM):\n")
    print(comps[["Price", "Market Cap ($B)", "Enterprise Value ($B)", "LTM Revenue ($B)",
                 "LTM EBITDA ($B)", "EBITDA Margin (%)"] + MULTIPLES])
    print(f"\nPeer multiples (excluding {target}):\n")
    print(stats)
    print(f"\nImplied {target} share price by method (current price ${price:,.2f}):\n")
    print(implied)

    low, high = implied["25th Pct"].min(), implied["75th Pct"].max()
    mid = implied["Median"].median()
    print(f"\nTakeaway: peer multiples imply {target} at ${low:,.0f}-${high:,.0f} per share, "
          f"median ${mid:,.0f}, vs ${price:,.2f} today ({(mid / price - 1) * 100:+.0f}%).")

    sensitivity = peer_sensitivity(comps, target)
    print(f"\nPeer sensitivity: implied {target} price with each peer removed:\n")
    print(sensitivity)

    if not args.from_csv:
        comps.to_csv(COMPS_FILE)
    implied.to_csv(IMPLIED_FILE)
    sensitivity.to_csv(SENSITIVITY_FILE)
    plot_football_field(implied, target, price)
    print(f"\nSaved {COMPS_FILE}, {IMPLIED_FILE}, {SENSITIVITY_FILE}, {CHART_DIR}/comps_football_field.png")


if __name__ == "__main__":
    main()
