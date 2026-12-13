# Lucy User Guide

This guide explains how to install and run the current Lucy script and how to interpret its output files.

## 1. Before you start

You need:

- Python 3.10 or newer.
- Internet access.
- A terminal (Terminal on macOS, PowerShell on Windows, or a Linux shell).

The script retrieves live/current symbol-directory data and historical market data. It cannot run fully offline.

## 2. Set up the project

Clone the repository:

```bash
git clone https://github.com/selimkanli/Lucy.git
cd Lucy
```

Create a virtual environment:

```bash
python3 -m venv .venv
```

Activate it on macOS or Linux:

```bash
source .venv/bin/activate
```

Activate it in Windows PowerShell:

```powershell
.venv\Scripts\Activate.ps1
```

Install the required packages:

```bash
python -m pip install -r requirements.txt
```

## 3. Execute Lucy

Run this command from the project root:

```bash
python exchange_seasonality.py
```

The script:

1. Downloads the Nasdaq Trader symbol directory.
2. Filters the directory according to the rules implemented in the script.
3. Downloads daily price data in batches.
4. extracts adjusted closing-price series for each symbol.
5. Applies the five-year history and data-recency checks.
6. Calculates and sorts observed-period returns.
7. Writes the ranking and unavailable-symbol reports to `data/`.

The first run may take several minutes. The number of symbols and the response speed of external services affect execution time.

## 4. Understand the output

### `data/nasdaq_5y_returns.csv`

Contains the symbols with sufficient usable price data, ranked by calculated return. Columns are:

| Column | Description |
|---|---|
| `ticker` | Nasdaq symbol |
| `company` | Security name from the Nasdaq directory |
| `start_date` | First price observation used in the measurement window |
| `end_date` | Last price observation used |
| `start_adjusted_price` | First adjusted price used |
| `end_adjusted_price` | Last adjusted price used |
| `five_year_return` | Cumulative return as a decimal; for example, 0.25 represents 25% |

### `data/unavailable_symbols.csv`

Contains symbols that were not included in the ranking and a reason recorded by the script. Reasons can include missing price history, insufficient history, stale observations or invalid starting prices.

An unavailable symbol is not necessarily a failed or poor-performing company. It means the script could not calculate a result under its current data checks.

## 5. Troubleshooting

### Package import error

Activate the virtual environment and run:

```bash
python -m pip install -r requirements.txt
```

### Network or timeout error

Check your internet connection and try again later. The script depends on external data services and does not currently provide an offline cache or automatic retry strategy.

### No companies had sufficient, recent history

The script could not find any symbols meeting its current history and recency checks. Check the external data providers and try again later.

### Some symbols are missing

Review `unavailable_symbols.csv`. Symbols can be unavailable because of ticker changes, provider coverage, limited listing history or missing observations.

## 6. Responsible interpretation

The ranking is a historical screen, not a forecast or buy/sell signal. The universe includes companies listed at the time the script runs, which introduces survivorship bias. Read [Data Sources and Limitations](DATA_SOURCES_AND_LIMITATIONS.md) before using the results in analysis or presentations.
