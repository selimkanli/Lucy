# Lucy — Nasdaq Historical Return Explorer

Lucy is a Python command-line analysis tool that retrieves the current Nasdaq-listed company universe, downloads up to five years of daily adjusted share-price history, calculates historical price returns, and exports ranked CSV reports.

> **What Lucy does:** historical market-data analysis.
>
> **What Lucy does not do:** forecast future returns, recommend securities, or provide investment advice.

## Current status

This repository currently contains the first working analysis script. The documentation and release-readiness work is being prepared on the `docs/v2-preparation` branch. A Version 2 release has **not** been published.

## Features

- Retrieves the Nasdaq Trader symbol directory.
- Filters test issues, ETFs, NextShares and selected non-common-stock security types.
- Converts Nasdaq symbols to Yahoo Finance-compatible symbols where needed.
- Downloads daily price data in batches using `yfinance`.
- Uses automatically adjusted prices returned by Yahoo Finance.
- Calculates the observed-period return for each eligible symbol.
- Ranks eligible symbols from highest to lowest historical return.
- Exports a full ranking and a separate list of unavailable or excluded symbols.

## Requirements

- Python 3.10 or newer.
- An internet connection.
- The packages listed in `requirements.txt`.

## Installation

Clone the repository and enter its directory:

```bash
git clone https://github.com/selimkanli/Lucy.git
cd Lucy
```

Create and activate a virtual environment:

**macOS / Linux**

```bash
python3 -m venv .venv
source .venv/bin/activate
```

**Windows PowerShell**

```powershell
py -m venv .venv
.venv\Scripts\Activate.ps1
```

Install dependencies:

```bash
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

## Run

From the repository root:

```bash
python exchange_seasonality.py
```

The script downloads current Nasdaq listings and price history. Depending on the number of symbols, network speed and data-provider response, execution may take some time.

## Output files

The script creates a `data/` directory containing:

| File | Contents |
|---|---|
| `nasdaq_5y_returns.csv` | Ranked eligible symbols and their observed five-year adjusted-price returns |
| `unavailable_symbols.csv` | Symbols that could not be analysed, with an explanatory reason |

The ranking CSV includes ticker, company name, observed start and end dates, start and end adjusted prices, and the calculated return.

## Methodology

For each eligible symbol, Lucy identifies the available adjusted-price observations within the five-year measurement window and calculates:

```text
observed-period return = (end adjusted price / start adjusted price) - 1
```

This is a cumulative return over the observations used. It is **not** an annualised return (CAGR). The precise observation dates can differ between securities because of trading calendars and data availability.

See [Methodology](docs/METHODOLOGY.md) for implementation details and [Data sources and limitations](docs/DATA_SOURCES_AND_LIMITATIONS.md) for important interpretation limits.

## Help

See the [User Guide](docs/USER_GUIDE.md) for setup, execution, outputs and troubleshooting.

## Project structure

```text
Lucy/
├── exchange_seasonality.py
├── requirements.txt
├── README.md
├── CHANGELOG.md
└── docs/
    ├── USER_GUIDE.md
    ├── METHODOLOGY.md
    └── DATA_SOURCES_AND_LIMITATIONS.md
```

## Important limitations

- The universe is based on companies listed **now**, not every company that was listed throughout the historical period. This creates survivorship bias.
- Historical performance does not predict future performance.
- Price history may be missing, delayed, revised or unavailable.
- Results do not include brokerage fees, taxes, slippage or an investor-specific trading strategy.
- The project is an exploratory analysis tool, not a substitute for independent financial research.

Read the limitations document before interpreting or sharing results.

## Contributing

Bug reports, reproducible examples and suggestions are welcome through GitHub Issues. Changes should include tests for modified calculations or data-handling behaviour.

## Licence

No open-source licence is currently included in this repository. Until a licence is added, users should not assume that they have permission to reuse, modify or redistribute the code. See [Choose a License](https://choosealicense.com/) before selecting one.

## Author

Created by [selimkanli](https://github.com/selimkanli).
