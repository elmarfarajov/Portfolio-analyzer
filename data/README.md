# Data

This folder holds the input data for the analyzer. Sample data is included
so the project runs immediately after cloning — replace it with your own
brokerage exports to analyze a real portfolio.

## `holdings.csv`

Current positions.

| column       | type   | description                                   |
|--------------|--------|------------------------------------------------|
| ticker       | str    | Instrument symbol                              |
| name         | str    | Human-readable name                            |
| asset_class  | str    | `equity`, `bond`, `etf`, `cash`, or `other`     |
| quantity     | float  | Units held                                     |
| avg_cost     | float  | Average cost per unit                          |
| currency     | str    | Settlement currency                            |

## `price_history.csv`

Daily prices in wide format: one `date` column plus one column per ticker.
The sample file contains 252 business days of synthetic-but-realistic
prices (bonds are modeled with low volatility, equities with higher
volatility, matching typical BFB-style instrument behavior).

## Swapping in real data

To use your own portfolio:

1. Export your holdings from your broker (or fill in `holdings.csv` by hand).
2. Populate `price_history.csv` from a data source of your choice — e.g.
   the Baku Stock Exchange (BFB) daily bulletins, or `yfinance` for
   internationally listed tickers like `CMCT`.
3. Re-run `python src/generate_report.py`.
