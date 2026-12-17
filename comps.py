"""
Trading Comparable Companies Analysis
-------------------------------------
Values one target company against its peers using trading multiples.

Steps
1. Pull market data and last-twelve-months (LTM) financials for each company.
2. Build enterprise value bottom-up: Market Cap + Total Debt - Cash.
3. Calculate EV/Revenue, EV/EBITDA and P/E for every company.
4. Take the peers' 25th percentile, median, mean and 75th percentile multiples
   (the target is left out, so it is not compared with itself).
5. Apply the peer multiples to the target's own metrics to get an implied
   share price range, and compare it with the current share price.

Run: pip install yfinance pandas matplotlib && python comps.py [TARGET]
"""

import sys
import yfinance as yf
import pandas as pd
import matplotlib.pyplot as plt

TICKERS = ["AAPL", "MSFT", "GOOGL", "AMZN", "META"]
TARGET = sys.argv[1].upper() if len(sys.argv) > 1 else "META"
MULTIPLES = ["EV/Revenue", "EV/EBITDA", "P/E"]


def get_market_data(ticker):
    """Pull price, share count, capital structure and LTM metrics for one ticker."""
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


def main():
    rows = []
    for t in TICKERS:
        try:
            rows.append(get_market_data(t))
            print(f"Pulled market data for {t}")
        except Exception as e:
            print(f"Failed for {t}: {e}")
    comps = pd.DataFrame(rows).set_index("Ticker")

    # Trading multiples
    comps["EV/Revenue"] = comps["Enterprise Value ($B)"] / comps["LTM Revenue ($B)"]
    comps["EV/EBITDA"] = comps["Enterprise Value ($B)"] / comps["LTM EBITDA ($B)"]
    comps["P/E"] = comps["Price"] / comps["LTM EPS"]
    comps["EBITDA Margin (%)"] = comps["LTM EBITDA ($B)"] / comps["LTM Revenue ($B)"] * 100

    peers = comps.drop(index=TARGET)
    stats = pd.DataFrame({
        "25th Pct": peers[MULTIPLES].quantile(0.25),
        "Median": peers[MULTIPLES].median(),
        "Mean": peers[MULTIPLES].mean(),
        "75th Pct": peers[MULTIPLES].quantile(0.75),
    }).T

    # Implied share price for the target at each peer multiple
    t = comps.loc[TARGET]
    net_debt = t["Total Debt ($B)"] - t["Cash ($B)"]

    def implied_price(multiple, value):
        if multiple == "P/E":
            return value * t["LTM EPS"]
        metric = t["LTM Revenue ($B)"] if multiple == "EV/Revenue" else t["LTM EBITDA ($B)"]
        equity_value = value * metric - net_debt
        return equity_value / t["Diluted Shares (B)"]

    implied = pd.DataFrame(
        {m: [implied_price(m, stats.loc[s, m]) for s in stats.index] for m in MULTIPLES},
        index=stats.index,
    ).T

    pd.set_option("display.width", 200, "display.max_columns", None, "display.float_format", "{:,.1f}".format)
    print("\nComparable companies (LTM):\n")
    print(comps[["Price", "Market Cap ($B)", "Enterprise Value ($B)", "LTM Revenue ($B)",
                 "LTM EBITDA ($B)", "EBITDA Margin (%)"] + MULTIPLES])
    print(f"\nPeer multiples (excluding {TARGET}):\n")
    print(stats)
    print(f"\nImplied {TARGET} share price by method (current price ${t['Price']:,.2f}):\n")
    print(implied)

    low, high = implied["25th Pct"].min(), implied["75th Pct"].max()
    mid = implied["Median"].median()
    updown = (mid / t["Price"] - 1) * 100
    print(f"\nTakeaway: peer multiples imply {TARGET} at ${low:,.0f}-${high:,.0f} per share, "
          f"median ${mid:,.0f}, vs ${t['Price']:,.2f} today ({updown:+.0f}%).")

    comps.to_csv("comps_table.csv")
    implied.to_csv("implied_valuation.csv")

    # Football field: implied price range (25th-75th pct) per method vs current price
    fig, ax = plt.subplots(figsize=(9, 4.5))
    for i, m in enumerate(MULTIPLES):
        lo, hi = implied.loc[m, "25th Pct"], implied.loc[m, "75th Pct"]
        ax.barh(i, hi - lo, left=lo, color="#2a6bb8")
        ax.plot(implied.loc[m, "Median"], i, "k|", markersize=18)
    ax.axvline(t["Price"], color="#c0392b", linestyle="--", label=f"Current price ${t['Price']:,.0f}")
    ax.set_yticks(range(len(MULTIPLES)), [f"{m} (peer 25th-75th pct)" for m in MULTIPLES])
    ax.set_xlabel("Implied share price ($)")
    ax.set_title(f"{TARGET} Valuation: Trading Comps Football Field")
    ax.legend(loc="upper center", bbox_to_anchor=(0.5, -0.18), frameon=False)
    plt.tight_layout()
    plt.savefig("comps_football_field.png")
    plt.close()
    print("\nSaved comps_table.csv, implied_valuation.csv, comps_football_field.png")


if __name__ == "__main__":
    main()
