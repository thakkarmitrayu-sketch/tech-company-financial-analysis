"""
Part 1: Tech Company Financial Analysis
---------------------------------------
Pulls annual revenue and net income for five large tech companies,
calculates profit margins and revenue growth, and charts how they compare.

Usage
    python main.py              # pull live data from Yahoo Finance
    python main.py --from-csv   # rebuild the charts from data/financial_data.csv
"""

import argparse
from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd
from matplotlib.ticker import FuncFormatter, PercentFormatter

from style import COLORS, COMPANY_NAMES, NAVY, add_footnote, apply_style

TICKERS = ["AAPL", "MSFT", "GOOGL", "AMZN", "META"]
DATA_DIR = Path("data")
CHART_DIR = Path("charts")
DATA_FILE = DATA_DIR / "financial_data.csv"


def get_financials(ticker):
    """Pull annual revenue and net income for one ticker."""
    import yfinance as yf

    financials = yf.Ticker(ticker).financials.T.sort_index()  # oldest -> newest
    df = pd.DataFrame({
        "Revenue": financials.get("Total Revenue"),
        "Net Income": financials.get("Net Income"),
    })
    df["Profit Margin (%)"] = df["Net Income"] / df["Revenue"] * 100
    df["Ticker"] = ticker
    return df


def pull_all():
    frames = []
    for t in TICKERS:
        try:
            frames.append(get_financials(t))
            print(f"Pulled data for {t}")
        except Exception as e:  # keep going if one ticker fails
            print(f"Failed for {t}: {e}")
    data = pd.concat(frames)
    DATA_DIR.mkdir(exist_ok=True)
    data.to_csv(DATA_FILE)
    print(f"\nSaved {DATA_FILE}")
    return data


def load_csv():
    data = pd.read_csv(DATA_FILE, index_col=0, parse_dates=True)
    return data.dropna(subset=["Revenue"])


def plot_revenue(data):
    fig, ax = plt.subplots(figsize=(10, 5.8))
    for t in TICKERS:
        s = data[data["Ticker"] == t].dropna(subset=["Revenue"])
        years = s.index.year
        ax.plot(years, s["Revenue"] / 1e9, marker="o", linewidth=2.4,
                color=COLORS[t], label=COMPANY_NAMES[t])
        ax.annotate(f"${s['Revenue'].iloc[-1] / 1e9:,.0f}B", (years[-1], s["Revenue"].iloc[-1] / 1e9),
                    xytext=(8, {"AAPL": 7, "GOOGL": -7}.get(t, 0)), textcoords="offset points", va="center",
                    fontsize=9, color=COLORS[t], fontweight="bold")
    ax.set_title("Annual Revenue, Fiscal 2022 to 2025")
    ax.set_ylabel("Revenue ($ billions)")
    ax.yaxis.set_major_formatter(FuncFormatter(lambda v, _: f"${v:,.0f}B"))
    ax.set_xticks(sorted(set(data.index.year)))
    ax.set_ylim(0, None)
    ax.legend(loc="upper left", ncol=5, bbox_to_anchor=(0, 1.0))
    add_footnote(fig, "Source: Yahoo Finance via yfinance. Fiscal years end in Jun (MSFT), Sep (AAPL) and Dec (others).")
    fig.savefig(CHART_DIR / "revenue_over_time.png")
    plt.close(fig)


def plot_margins(latest):
    latest = latest.sort_values("Profit Margin (%)", ascending=False)
    fig, ax = plt.subplots(figsize=(9, 5.2))
    names = [COMPANY_NAMES[t] for t in latest.index]
    bars = ax.bar(names, latest["Profit Margin (%)"], color=[COLORS[t] for t in latest.index], width=0.6)
    for bar, v in zip(bars, latest["Profit Margin (%)"]):
        ax.text(bar.get_x() + bar.get_width() / 2, v + 0.8, f"{v:.1f}%",
                ha="center", fontweight="bold", color=NAVY)
    ax.set_title("Net Profit Margin, Most Recent Fiscal Year")
    ax.set_ylabel("Net income / revenue")
    ax.yaxis.set_major_formatter(PercentFormatter(decimals=0))
    ax.set_ylim(0, latest["Profit Margin (%)"].max() * 1.15)
    ax.grid(axis="x", visible=False)
    add_footnote(fig)
    fig.savefig(CHART_DIR / "profit_margin_comparison.png")
    plt.close(fig)


def summarize(data, latest):
    growth = data.dropna(subset=["Revenue"]).groupby("Ticker")["Revenue"].apply(
        lambda s: (s.iloc[-1] / s.iloc[0] - 1) * 100
    )
    fastest = growth.idxmax()
    best_margin = latest["Profit Margin (%)"].idxmax()
    print(f"\nTakeaway: {COMPANY_NAMES[fastest]} grew revenue fastest ({growth[fastest]:.0f}%); "
          f"{COMPANY_NAMES[best_margin]} had the highest profit margin "
          f"({latest.loc[best_margin, 'Profit Margin (%)']:.1f}%) in its latest fiscal year.")


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--from-csv", action="store_true", help="rebuild charts from saved data")
    args = parser.parse_args()

    apply_style()
    CHART_DIR.mkdir(exist_ok=True)
    data = load_csv() if args.from_csv else pull_all()
    latest = data.dropna(subset=["Revenue"]).groupby("Ticker").last()

    plot_revenue(data)
    plot_margins(latest)
    print(f"Saved charts to {CHART_DIR}/")
    summarize(data, latest)


if __name__ == "__main__":
    main()
