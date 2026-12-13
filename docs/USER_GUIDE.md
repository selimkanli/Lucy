# Lucy User Guide

This guide explains how to install and run Lucy and how to interpret its historical-return and seasonal-analysis reports.

## 1. Before you start

You need:
- Python 3.10 or newer.
- Internet access.
- A terminal (Terminal on macOS, PowerShell on Windows or a Linux shell).

Lucy retrieves current symbol-directory data and historical prices from external services. It cannot run fully offline.

## 2. Set up the project

```bash
git clone https://github.com/selimkanli/Lucy.git
cd Lucy
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
```

For Windows PowerShell:

```powershell
py -m venv .venv
.venv\Scripts\Activate.ps1
```

## 3. Run Lucy

From the repository root:

```bash
python exchange_seasonality.py
```

The script retrieves the Nasdaq symbol directory, downloads up to ten years of daily adjusted prices in batches, calculates the five-year ranking and seasonal statistics, then writes CSV files to `data/`.

The first run may take several minutes. Runtime depends on the number of symbols, network speed and provider responses.

## 4. Understand the output

### `data/nasdaq_5y_returns.csv`

Contains eligible symbols ranked by cumulative adjusted-price return over the five-year measurement window.

| Column | Description |
|---|---|
| `ticker` | Nasdaq symbol |
| `company` | Security name from the Nasdaq directory |
| `start_date` / `end_date` | First and last observations used |
| `start_adjusted_price` / `end_adjusted_price` | Adjusted prices used |
| `five_year_return` | Cumulative return as a decimal (0.25 means 25%) |

### `data/nasdaq_seasonality.csv`

Contains one row for each ticker/calendar-month combination with at least one valid monthly return.

| Column | Description |
|---|---|
| `ticker` / `company` | Symbol and company name |
| `calendar_month` | Month name (January–December) |
| `month_number` | Calendar month number (1–12) |
| `observations` | Number of valid monthly returns |
| `positive_years` | Number of returns greater than zero |
| `positive_year_frequency` | Fraction of observations greater than zero |
| `average_return` / `median_return` | Mean and median monthly return |
| `return_std_dev` | Sample standard deviation |
| `best_return` / `worst_return` | Highest and lowest observed return |

Returns are decimals: 0.03 means 3%, and -0.04 means -4%. A standard deviation is undefined when there is only one observation.

### Reading a seasonal row responsibly

Do not interpret positive-return frequency in isolation. Check:
- how many observations support the statistic;
- whether average and median returns tell a similar story;
- the worst observed month and the return dispersion;
- whether the pattern persists across different periods;
- whether later forward-return tests support the candidate window.

The report is descriptive historical analysis, not a forecast or buy/sell signal.

### `data/unavailable_symbols.csv`

Contains symbols that could not be analysed or were excluded, with a recorded reason. An unavailable symbol is not necessarily a failed or poor-performing company; it means Lucy could not calculate a result under the current data checks.

## 5. Tests

The seasonal calculation tests use synthetic data and do not require a live market-data download. From the repository root, run:

```bash
python -m unittest discover -s tests -v
```

## 6. Troubleshooting

### Package import error

Activate the virtual environment and run:

```bash
python -m pip install -r requirements.txt
```

### Network or timeout error

Check the internet connection and try again later. Lucy depends on external data services and does not currently provide an offline cache or automatic retry strategy.

### No companies had sufficient, recent history

The script could not find symbols meeting the current five-year history and recency checks. Check the external providers and try again later.

### Some symbols are missing

Review `unavailable_symbols.csv`. Causes can include ticker changes, provider coverage, limited listing history or missing observations.

## 7. Responsible interpretation

The current Nasdaq universe is based on listings at the time Lucy runs, so survivorship bias is present. Historical seasonal tendencies do not establish future performance. Read [Data Sources and Limitations](DATA_SOURCES_AND_LIMITATIONS.md) before interpreting results.
