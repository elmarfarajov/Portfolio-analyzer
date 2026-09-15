"""
test_analytics.py
------------------
Unit tests for the core quant functions. Run with:
    pytest tests/
"""

import sys
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))

import analytics


def test_simple_returns_basic():
    prices = pd.Series([100, 110, 121])
    returns = analytics.simple_returns(prices)
    assert len(returns) == 2
    assert returns.iloc[0] == pytest.approx(0.10)
    assert returns.iloc[1] == pytest.approx(0.10)


def test_cumulative_return():
    prices = pd.Series([100, 150])
    assert analytics.cumulative_return(prices) == pytest.approx(0.5)


def test_cumulative_return_single_price_returns_zero():
    prices = pd.Series([100])
    assert analytics.cumulative_return(prices) == 0.0


def test_max_drawdown_detects_known_decline():
    prices = pd.Series([100, 120, 90, 95, 130])
    # Peak at 120, trough at 90 -> drawdown of -25%
    assert analytics.max_drawdown(prices) == pytest.approx(-0.25)


def test_sharpe_ratio_zero_volatility_returns_zero():
    returns = pd.Series([0.0, 0.0, 0.0])
    assert analytics.sharpe_ratio(returns) == 0.0


def test_sharpe_ratio_positive_for_consistently_positive_excess_returns():
    returns = pd.Series([0.01, 0.012, 0.009, 0.011] * 10)
    sharpe = analytics.sharpe_ratio(returns, risk_free_rate=0.0)
    assert sharpe > 0


def test_bond_price_at_par_when_coupon_equals_ytm():
    # If coupon rate == YTM, a bond should price at exactly face value.
    price = analytics.bond_price(
        face_value=100, coupon_rate=0.08, ytm=0.08,
        periods_remaining=10, coupons_per_year=2,
    )
    assert price == pytest.approx(100, abs=1e-6)


def test_yield_to_maturity_recovers_known_rate():
    # Price a bond at a known YTM, then solve for it and confirm round-trip.
    true_ytm = 0.095
    price = analytics.bond_price(
        face_value=100, coupon_rate=0.095, ytm=true_ytm,
        periods_remaining=6, coupons_per_year=2,
    )
    solved_ytm = analytics.yield_to_maturity(
        market_price=price, face_value=100, coupon_rate=0.095,
        periods_remaining=6, coupons_per_year=2,
    )
    assert solved_ytm == pytest.approx(true_ytm, abs=1e-4)


def test_yield_to_maturity_above_par_price_gives_lower_ytm_than_coupon():
    # A bond trading above par should have YTM below its coupon rate.
    ytm = analytics.yield_to_maturity(
        market_price=105, face_value=100, coupon_rate=0.09,
        periods_remaining=6, coupons_per_year=2,
    )
    assert ytm < 0.09


def test_portfolio_summary_weights_sum_to_one():
    holdings = pd.DataFrame({
        "ticker": ["A", "B"],
        "asset_class": ["equity", "bond"],
        "quantity": [10, 20],
        "avg_cost": [5, 10],
    })
    prices = {"A": 6, "B": 11}
    summary = analytics.portfolio_summary(holdings, prices)
    assert summary["weight"].sum() == pytest.approx(1.0)
