"""
analytics.py
------------
Quantitative core of the portfolio analyzer.

Implements:
  - Return calculations (simple, log, time-weighted)
  - Risk metrics (volatility, Sharpe ratio, max drawdown)
  - Bond yield-to-maturity (YTM) via Newton-Raphson, for fixed-income
    holdings such as BFB-listed corporate bonds.

Kept dependency-light (numpy/pandas only) so it's easy to read, test,
and extend — the point of this project is to demonstrate understanding
of the mechanics, not to wrap a black-box library.
"""

from __future__ import annotations

from typing import Sequence

import numpy as np
import pandas as pd


# ---------------------------------------------------------------------------
# Return calculations
# ---------------------------------------------------------------------------

def simple_returns(prices: pd.Series) -> pd.Series:
    """Period-over-period simple returns: (P_t / P_t-1) - 1."""
    return prices.pct_change().dropna()


def log_returns(prices: pd.Series) -> pd.Series:
    """Log returns: ln(P_t / P_t-1). Additive across time, useful for stats."""
    return np.log(prices / prices.shift(1)).dropna()


def cumulative_return(prices: pd.Series) -> float:
    """Total return over the full price series."""
    if len(prices) < 2:
        return 0.0
    return prices.iloc[-1] / prices.iloc[0] - 1


def annualized_return(prices: pd.Series, periods_per_year: int = 252) -> float:
    """Geometric annualized return (CAGR-style) from a price series."""
    n_periods = len(prices) - 1
    if n_periods <= 0:
        return 0.0
    total_return = prices.iloc[-1] / prices.iloc[0]
    years = n_periods / periods_per_year
    if years <= 0:
        return 0.0
    return total_return ** (1 / years) - 1


# ---------------------------------------------------------------------------
# Risk metrics
# ---------------------------------------------------------------------------

def annualized_volatility(returns: pd.Series, periods_per_year: int = 252) -> float:
    """Standard deviation of returns, annualized by sqrt(time)."""
    return returns.std() * np.sqrt(periods_per_year)


def sharpe_ratio(
    returns: pd.Series,
    risk_free_rate: float = 0.0,
    periods_per_year: int = 252,
) -> float:
    """
    Annualized Sharpe ratio.

    risk_free_rate is an ANNUAL rate (e.g. 0.08 for an 8% AZN deposit rate,
    a reasonable local benchmark when comparing against BFB instruments).
    """
    period_rf = (1 + risk_free_rate) ** (1 / periods_per_year) - 1
    excess_returns = returns - period_rf
    vol = returns.std()
    if vol == 0 or np.isnan(vol):
        return 0.0
    return (excess_returns.mean() / vol) * np.sqrt(periods_per_year)


def max_drawdown(prices: pd.Series) -> float:
    """Largest peak-to-trough decline over the series, as a negative fraction."""
    running_max = prices.cummax()
    drawdown = prices / running_max - 1
    return drawdown.min()


def sortino_ratio(
    returns: pd.Series,
    risk_free_rate: float = 0.0,
    periods_per_year: int = 252,
) -> float:
    """Like Sharpe, but only penalizes downside volatility."""
    period_rf = (1 + risk_free_rate) ** (1 / periods_per_year) - 1
    excess_returns = returns - period_rf
    downside = excess_returns[excess_returns < 0]
    downside_std = downside.std()
    if downside_std == 0 or np.isnan(downside_std):
        return 0.0
    return (excess_returns.mean() / downside_std) * np.sqrt(periods_per_year)


# ---------------------------------------------------------------------------
# Fixed income: Yield to Maturity
# ---------------------------------------------------------------------------

def bond_price(
    face_value: float,
    coupon_rate: float,
    ytm: float,
    periods_remaining: int,
    coupons_per_year: int = 2,
) -> float:
    """
    Present value (dirty price, no accrued-interest adjustment) of a
    plain-vanilla bond given a candidate YTM. Used as the objective
    function inside the YTM solver below.
    """
    coupon = face_value * coupon_rate / coupons_per_year
    period_rate = ytm / coupons_per_year
    periods = np.arange(1, periods_remaining + 1)
    discount_factors = (1 + period_rate) ** periods
    pv_coupons = np.sum(coupon / discount_factors)
    pv_face = face_value / (1 + period_rate) ** periods_remaining
    return pv_coupons + pv_face


def yield_to_maturity(
    market_price: float,
    face_value: float,
    coupon_rate: float,
    periods_remaining: int,
    coupons_per_year: int = 2,
    guess: float = 0.08,
    tolerance: float = 1e-6,
    max_iterations: int = 100,
) -> float:
    """
    Solve for YTM using Newton-Raphson on the bond pricing equation:
    find ytm such that bond_price(..., ytm) == market_price.

    This mirrors the manual YTM analysis workflow used when evaluating
    BFB-listed corporate bonds (e.g. comparing yield against AZN
    deposit benchmarks before deciding whether secondary-market pricing
    is attractive).
    """
    ytm = guess
    for _ in range(max_iterations):
        price_at_ytm = bond_price(face_value, coupon_rate, ytm, periods_remaining, coupons_per_year)
        diff = price_at_ytm - market_price

        if abs(diff) < tolerance:
            return ytm

        # Numerical derivative (central difference) — avoids deriving the
        # closed-form derivative by hand, at negligible accuracy cost.
        eps = 1e-6
        price_up = bond_price(face_value, coupon_rate, ytm + eps, periods_remaining, coupons_per_year)
        price_down = bond_price(face_value, coupon_rate, ytm - eps, periods_remaining, coupons_per_year)
        derivative = (price_up - price_down) / (2 * eps)

        if derivative == 0:
            break

        ytm = ytm - diff / derivative

    return ytm


# ---------------------------------------------------------------------------
# Portfolio-level aggregation
# ---------------------------------------------------------------------------

def portfolio_summary(holdings_df: pd.DataFrame, prices: dict[str, float]) -> pd.DataFrame:
    """
    Given a holdings dataframe (ticker, quantity, avg_cost, asset_class)
    and a dict of current prices, compute per-position market value,
    weight, and unrealized P&L.
    """
    df = holdings_df.copy()
    df["current_price"] = df["ticker"].map(prices)
    df["market_value"] = df["quantity"] * df["current_price"]
    df["book_value"] = df["quantity"] * df["avg_cost"]
    df["unrealized_pnl"] = df["market_value"] - df["book_value"]
    df["unrealized_pnl_pct"] = df["unrealized_pnl"] / df["book_value"]
    total_mv = df["market_value"].sum()
    df["weight"] = df["market_value"] / total_mv if total_mv else 0.0
    return df
