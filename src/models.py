"""
models.py
---------
Core data structures for the portfolio analyzer.

Defines the Holding and Transaction dataclasses used throughout the
project, plus lightweight validation so bad input fails fast and
loudly rather than silently corrupting downstream calculations.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import date
from enum import Enum
from typing import Optional


class AssetClass(str, Enum):
    EQUITY = "equity"
    BOND = "bond"
    CASH = "cash"
    ETF = "etf"
    OTHER = "other"


class TransactionType(str, Enum):
    BUY = "buy"
    SELL = "sell"
    DIVIDEND = "dividend"
    COUPON = "coupon"


@dataclass
class Transaction:
    """A single buy/sell/income event for one instrument."""

    ticker: str
    date: date
    tx_type: TransactionType
    quantity: float
    price: float
    fees: float = 0.0
    currency: str = "AZN"

    @property
    def gross_amount(self) -> float:
        return self.quantity * self.price

    @property
    def net_amount(self) -> float:
        """Cash impact including fees (negative for buys, positive for sells)."""
        signed_qty = -self.quantity if self.tx_type == TransactionType.BUY else self.quantity
        return signed_qty * self.price - self.fees


@dataclass
class Holding:
    """A current position in one instrument, aggregated from transactions."""

    ticker: str
    name: str
    asset_class: AssetClass
    quantity: float
    avg_cost: float
    currency: str = "AZN"

    # Bond-specific fields (optional — only relevant when asset_class == BOND)
    coupon_rate: Optional[float] = None      # annual coupon rate, e.g. 0.09 for 9%
    face_value: Optional[float] = None       # per-unit face/par value
    maturity_date: Optional[date] = None

    @property
    def book_value(self) -> float:
        """Total amount invested at average cost."""
        return self.quantity * self.avg_cost

    def market_value(self, current_price: float) -> float:
        return self.quantity * current_price

    def unrealized_pnl(self, current_price: float) -> float:
        return self.market_value(current_price) - self.book_value

    def unrealized_pnl_pct(self, current_price: float) -> float:
        if self.book_value == 0:
            return 0.0
        return self.unrealized_pnl(current_price) / self.book_value
