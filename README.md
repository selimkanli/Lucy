# Lucy — Seasonal Market Analysis & Entry-Window Research

Lucy is a Python research project for exploring historical stock-market behaviour. Its current workflow combines a five-year adjusted-price ranking with calendar-month seasonal statistics for currently listed Nasdaq companies.

The longer-term research objective is to investigate whether recurring seasonal patterns can help identify historically favourable periods for further entry-window analysis. A historical pattern is not a forecast, a trading signal or proof that a future entry will be profitable.

## Current status

**Version 2 is under development on the `docs/v2-preparation` branch.** The seasonal-analysis calculation and its unit tests have been added. The full live-data workflow and release checks still need verification; Version 2 has not been released.

## Current features

- Retrieves the current Nasdaq Trader symbol directory.
- Filters test issues, ETFs, NextShares and selected non-company security types.
- Converts Nasdaq symbols to Yahoo Finance-compatible symbols where needed.
- Downloads up to ten years of daily adjusted-price history in batches using `yfinance`.
- Preserves the existing five-year cumulative adjusted-price return ranking.
- Calculates historical calendar-month return statistics from consecutive month-end adjusted prices.
- Excludes the current, potentially incomplete calendar month.
- Does not treat a multi-month price move as a one-month return when a calendar month is missing.
- Exports CSV reports for five-year returns, seasonal statistics and unavailable symbols.

## Requirements

- Python 3.10 or newer.
- An internet connection.
- Packages listed in `requirements.txt`.

## Installation

Clone the repository and enter its directory:

```bash
git clone https://github.com/selimkanli/Lucy.git
cd Lucy
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

On Windows PowerShell, create and activate the environment with:

```powershell
py -m venv .venv
.venv\Scripts\Activate.ps1
```

## Run

From the repository root:

```bash
python exchange_seasonality.py
```

The script retrieves current listings and historical prices from external services. Runtime and data availability depend on network conditions and provider responses.

## Output files

The script creates a `data/` directory:

| File | Contents |
|---|---|
| `nasdaq_5y_returns.csv` | Eligible symbols ranked by observed five-year cumulative adjusted-price return |
| `nasdaq_seasonality.csv` | Per-ticker, per-calendar-month historical return statistics |
| `unavailable_symbols.csv` | Symbols that could not be analysed or were excluded, with a recorded reason |

The seasonal report includes the number of observations, positive-return frequency, average and median return, standard deviation, best return and worst return for each ticker and calendar month. Returns are represented as decimal values; for example, 0.05 represents 5%.

## Seasonal methodology in brief

Lucy uses adjusted daily prices to identify the last available observation in each calendar month. It calculates a monthly return only when the preceding calendar month also has an observed month-end price. The current calendar month is excluded.

For each ticker and calendar month, Lucy summarises the historical observations. A high positive-return frequency alone is not enough to establish a reliable seasonal effect. Sample size, average and median returns, dispersion, downside outcomes, data quality and out-of-sample validation all matter.

See [Methodology](docs/METHODOLOGY.md), [User Guide](docs/USER_GUIDE.md) and [Data Sources and Limitations](docs/DATA_SOURCES_AND_LIMITATIONS.md).

## What Lucy does not yet do

The current seasonal layer is descriptive. It does not yet detect broader bull-market regimes, test future returns after candidate entry months, compare candidate entry windows with buy-and-hold, or validate a strategy out of sample. Those are separate research steps and must not be implied by the current CSV output.

## Important limitations

- The universe is based on companies listed now, not every company listed throughout the historical period. This creates survivorship bias.
- Yahoo Finance data coverage and historical adjustments are external dependencies.
- Missing observations can reduce the number of usable monthly returns.
- Historical performance does not predict future performance.
- Brokerage fees, taxes, spreads, slippage and market impact are not modelled.
- Lucy is an exploratory research tool, not investment advice or a buy/sell recommendation.

## Project structure

```text
Lucy/
├── exchange_seasonality.py
├── seasonal_analysis.py
├── requirements.txt
├── tests/
│   └── test_seasonal_analysis.py
├── README.md
├── CHANGELOG.md
└── docs/
    ├── USER_GUIDE.md
    ├── METHODOLOGY.md
    └── DATA_SOURCES_AND_LIMITATIONS.md
```

## Licence

No open-source licence is currently included. Until one is added, users should not assume permission to reuse, modify or redistribute the code.
