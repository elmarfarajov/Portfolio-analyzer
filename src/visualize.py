"""
visualize.py
------------
Chart generation for the portfolio report: asset allocation, cumulative
performance, and drawdown. Saves PNGs into reports/ so they can be
embedded directly in the README or a written report.
"""

from __future__ import annotations

from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd

REPORTS_DIR = Path(__file__).resolve().parent.parent / "reports"


def plot_allocation(summary_df: pd.DataFrame, out_name: str = "allocation.png") -> Path:
    """Pie chart of portfolio weight by holding."""
    fig, ax = plt.subplots(figsize=(7, 7))
    ax.pie(
        summary_df["weight"],
        labels=summary_df["ticker"],
        autopct="%1.1f%%",
        startangle=90,
    )
    ax.set_title("Portfolio Allocation by Weight")
    ax.axis("equal")
    out_path = REPORTS_DIR / out_name
    fig.savefig(out_path, dpi=150, bbox_inches="tight")
    plt.close(fig)
    return out_path


def plot_allocation_by_asset_class(summary_df: pd.DataFrame, out_name: str = "allocation_by_class.png") -> Path:
    """Bar chart of portfolio weight grouped by asset class."""
    grouped = summary_df.groupby("asset_class")["weight"].sum().sort_values(ascending=False)
    fig, ax = plt.subplots(figsize=(7, 4))
    grouped.plot(kind="bar", ax=ax, color="#2b6cb0")
    ax.set_ylabel("Weight")
    ax.set_title("Allocation by Asset Class")
    ax.set_xlabel("")
    plt.xticks(rotation=0)
    out_path = REPORTS_DIR / out_name
    fig.savefig(out_path, dpi=150, bbox_inches="tight")
    plt.close(fig)
    return out_path


def plot_cumulative_performance(price_history: pd.DataFrame, out_name: str = "performance.png") -> Path:
    """Line chart of normalized (rebased to 100) cumulative performance per ticker."""
    normalized = price_history / price_history.iloc[0] * 100
    fig, ax = plt.subplots(figsize=(9, 5))
    for col in normalized.columns:
        ax.plot(normalized.index, normalized[col], label=col)
    ax.set_ylabel("Value (rebased to 100)")
    ax.set_title("Cumulative Performance")
    ax.legend(loc="upper left", fontsize=8)
    ax.grid(alpha=0.3)
    out_path = REPORTS_DIR / out_name
    fig.savefig(out_path, dpi=150, bbox_inches="tight")
    plt.close(fig)
    return out_path


def plot_drawdown(prices: pd.Series, ticker: str, out_name: str | None = None) -> Path:
    """Underwater (drawdown) chart for a single instrument."""
    running_max = prices.cummax()
    drawdown = prices / running_max - 1
    fig, ax = plt.subplots(figsize=(9, 3.5))
    ax.fill_between(drawdown.index, drawdown.values, 0, color="#c53030", alpha=0.5)
    ax.set_title(f"Drawdown — {ticker}")
    ax.set_ylabel("Drawdown")
    ax.grid(alpha=0.3)
    out_path = REPORTS_DIR / (out_name or f"drawdown_{ticker}.png")
    fig.savefig(out_path, dpi=150, bbox_inches="tight")
    plt.close(fig)
    return out_path
