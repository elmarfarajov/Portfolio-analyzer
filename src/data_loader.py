"""
data_loader.py
---------------
Loads holdings and historical price data from local CSV files.

Kept intentionally simple and file-based (no external API keys required)
so the project runs out of the box for anyone who clones it. The CSV
schemas are documented in data/README.md.
"""

from __future__ import annotations

from pathlib import Path

import pandas as pd

DATA_DIR = Path(__file__).resolve().parent.parent / "data"


def load_holdings(filename: str = "holdings.csv") -> pd.DataFrame:
    """
    Load current holdings.

    Expected columns: ticker, name, asset_class, quantity, avg_cost, currency
    """
    path = DATA_DIR / filename
    df = pd.read_csv(path)
    required = {"ticker", "name", "asset_class", "quantity", "avg_cost", "currency"}
    missing = required - set(df.columns)
    if missing:
        raise ValueError(f"holdings file is missing required columns: {missing}")
    return df


def load_price_history(filename: str = "price_history.csv") -> pd.DataFrame:
    """
    Load historical daily prices in wide format.

    Expected columns: date, then one column per ticker.
    Returns a DataFrame indexed by date.
    """
    path = DATA_DIR / filename
    df = pd.read_csv(path, parse_dates=["date"])
    df = df.set_index("date").sort_index()
    return df


def latest_prices(price_history: pd.DataFrame) -> dict[str, float]:
    """Extract the most recent price for each ticker from a price history frame."""
    return price_history.iloc[-1].to_dict()
