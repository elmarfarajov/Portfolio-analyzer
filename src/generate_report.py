"""
generate_report.py
-------------------
Entry point: loads holdings + price history, computes portfolio-level
and per-instrument metrics, generates charts, and prints/exports a
summary report.

Run from the project root:
    python src/generate_report.py
"""

from __future__ import annotations

import sys
from pathlib import Path

# Allow running as `python src/generate_report.py` from the project root.
sys.path.insert(0, str(Path(__file__).resolve().parent))

import pandas as pd

import analytics
import data_loader
import visualize


def main() -> None:
    holdings = data_loader.load_holdings()
    price_history = data_loader.load_price_history()
    prices = data_loader.latest_prices(price_history)

    summary = analytics.portfolio_summary(holdings, prices)

    print("=" * 70)
    print("PORTFOLIO SUMMARY")
    print("=" * 70)
    display_cols = ["ticker", "name", "asset_class", "quantity", "current_price",
                     "market_value", "weight", "unrealized_pnl_pct"]
    print(summary[display_cols].to_string(index=False, formatters={
        "current_price": "{:.3f}".format,
        "market_value": "{:,.2f}".format,
        "weight": "{:.1%}".format,
        "unrealized_pnl_pct": "{:+.1%}".format,
    }))

    total_market_value = summary["market_value"].sum()
    total_book_value = summary["book_value"].sum()
    total_pnl = total_market_value - total_book_value
    print("-" * 70)
    print(f"Total market value : {total_market_value:,.2f}")
    print(f"Total book value    : {total_book_value:,.2f}")
    print(f"Unrealized P&L      : {total_pnl:,.2f} ({total_pnl / total_book_value:+.1%})")

    # --- Per-instrument risk metrics (skip cash) ---
    print("\n" + "=" * 70)
    print("RISK METRICS (annualized, 252 trading days)")
    print("=" * 70)
    risk_rows = []
    for ticker in price_history.columns:
        if ticker == "CASH":
            continue
        prices_series = price_history[ticker]
        rets = analytics.simple_returns(prices_series)
        risk_rows.append({
            "ticker": ticker,
            "ann_return": analytics.annualized_return(prices_series),
            "ann_volatility": analytics.annualized_volatility(rets),
            "sharpe": analytics.sharpe_ratio(rets, risk_free_rate=0.08),  # 0.08 ~ AZN deposit benchmark
            "max_drawdown": analytics.max_drawdown(prices_series),
        })
    risk_df = pd.DataFrame(risk_rows)
    print(risk_df.to_string(index=False, formatters={
        "ann_return": "{:+.1%}".format,
        "ann_volatility": "{:.1%}".format,
        "sharpe": "{:.2f}".format,
        "max_drawdown": "{:.1%}".format,
    }))

    # --- Bond YTM example (Bank of Baku-style corporate bond) ---
    print("\n" + "=" * 70)
    print("FIXED INCOME — YIELD TO MATURITY")
    print("=" * 70)
    ytm = analytics.yield_to_maturity(
        market_price=prices["BOB25"],
        face_value=100,
        coupon_rate=0.095,       # 9.5% annual coupon, semi-annual pay
        periods_remaining=6,     # 3 years remaining, semi-annual
        coupons_per_year=2,
    )
    print(f"BOB25 current price: {prices['BOB25']:.2f}")
    print(f"Estimated YTM      : {ytm:.2%}")
    print("(compare against the 8% AZN deposit benchmark used above)")

    # --- Charts ---
    print("\nGenerating charts into reports/ ...")
    visualize.plot_allocation(summary)
    visualize.plot_allocation_by_asset_class(summary)
    visualize.plot_cumulative_performance(price_history.drop(columns=["CASH"]))
    for ticker in ["PSHBK", "CMCT"]:
        visualize.plot_drawdown(price_history[ticker], ticker)
    print("Done. See reports/*.png")


if __name__ == "__main__":
    main()
