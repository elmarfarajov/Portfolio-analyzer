# Portfolio Analyzer

[![CI](https://github.com/elmarfarajov/Portfolio-analyzer/actions/workflows/ci.yml/badge.svg)](https://github.com/elmarfarajov/Portfolio-analyzer/actions/workflows/ci.yml)

A lightweight Python toolkit for analyzing a multi-asset investment portfolio:
position-level performance, risk metrics (volatility, Sharpe, Sortino,
drawdown), and a from-scratch fixed-income yield-to-maturity (YTM) solver
for evaluating corporate bonds.

Built as a personal project to apply portfolio theory and fixed-income
concepts (Newton-Raphson YTM solving, risk-adjusted return metrics) to a
realistic, BFB-style multi-currency portfolio — motivated by hands-on
experience analyzing corporate bonds and equities on the Baku Stock
Exchange.

![tests](https://github.com/YOUR-USERNAME/portfolio-analyzer/actions/workflows/tests.yml/badge.svg)
![python](https://img.shields.io/badge/python-3.10%2B-blue)
![license](https://img.shields.io/badge/license-MIT-green)

## Features

- **Portfolio summary** — market value, weight, and unrealized P&L per
  holding, aggregated across equities, bonds, ETFs, and cash.
- **Risk metrics** — annualized return, volatility, Sharpe ratio, Sortino
  ratio, and maximum drawdown, computed per instrument.
- **Bond YTM solver** — a from-scratch Newton-Raphson implementation that
  prices a bond from its coupon, face value, and maturity, then solves for
  the yield implied by its current market price. No external
  fixed-income library — the math is transparent and testable.
- **Charts** — allocation pie chart, allocation by asset class, rebased
  cumulative performance, and per-instrument drawdown, all saved as PNGs.
- **CSV-based, no API keys required** — runs immediately on the included
  sample data; swap in your own broker exports to analyze a real
  portfolio.

## Sample output

**Allocation**

![allocation](reports/allocation.png)

**Cumulative performance (rebased to 100)**

![performance](reports/performance.png)

## Installation

```bash
git clone https://github.com/YOUR-USERNAME/portfolio-analyzer.git
cd portfolio-analyzer
pip install -r requirements.txt
```

## Usage

```bash
python src/generate_report.py
```

This prints a portfolio summary and risk-metrics table to the terminal,
computes the YTM of the sample corporate bond position, and writes charts
to `reports/`.

To analyze your own portfolio, edit `data/holdings.csv` and
`data/price_history.csv` — see [`data/README.md`](data/README.md) for the
expected schema.

## Methodology

**Bond YTM** is solved by finding the discount rate that equates the
present value of a bond's remaining coupons and face value to its current
market price:

```
Price = Σ [Coupon / (1 + y/k)^t]  +  FaceValue / (1 + y/k)^n
```

where `y` is the yield to maturity, `k` is the number of coupon periods
per year, and `n` is the number of periods remaining. The solver
(`analytics.yield_to_maturity`) uses Newton-Raphson with a numerical
derivative, starting from an 8% guess and converging to `1e-6` tolerance.

**Sharpe / Sortino ratios** use a configurable annual risk-free rate
(defaulting to a local AZN deposit benchmark) converted to a per-period
rate, so returns from instruments with different volatility profiles are
compared on a consistent, risk-adjusted basis.

## Project structure

```
portfolio-analyzer/
├── data/                  # Input CSVs (holdings, price history)
├── src/
│   ├── models.py          # Holding / Transaction dataclasses
│   ├── analytics.py       # Returns, risk metrics, bond YTM solver
│   ├── data_loader.py     # CSV loading utilities
│   ├── visualize.py       # Chart generation
│   └── generate_report.py # Entry point
├── tests/
│   └── test_analytics.py  # Unit tests (pytest)
├── reports/                # Generated charts
└── .github/workflows/     # CI: runs tests on every push
```

## Testing

```bash
pytest tests/ -v
```

10 unit tests cover return calculations, risk metrics, and the YTM
solver (including a round-trip check: pricing a bond at a known yield,
then solving back to that yield).

## Possible extensions

- Pull live prices from the BFB daily bulletin or `yfinance` instead of
  static CSVs
- Add correlation / covariance matrix and a simple mean-variance
  optimizer
- Multi-currency consolidation (AZN/USD) with FX rate handling
- Export the report as a PDF/HTML tearsheet

## License

MIT — see [LICENSE](LICENSE).

## Author

Elmar Farajov — Finance student (MBA, UNEC) | CFA Level I candidate |
[LinkedIn](#) · [GitHub](#)
