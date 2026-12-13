# Lucy Methodology

## 1. Purpose

Lucy ranks the currently listed Nasdaq company universe by cumulative adjusted-price return over an approximately five-year observation window. It is a historical screening and exploratory data-analysis tool.

It does not estimate future returns or produce investment recommendations.

## 2. Data pipeline

The current script implements the following sequence:

1. **Universe retrieval** — downloads the Nasdaq Trader Nasdaq-listed symbol directory.
2. **Directory validation** — checks that expected columns are present.
3. **Universe filtering** — excludes test issues, ETFs, NextShares and security names matching selected non-company instruments (warrants, rights, units, notes, debentures and preferred securities).
4. **Symbol conversion** — replaces periods in Nasdaq symbols with hyphens for Yahoo Finance symbol compatibility.
5. **Price retrieval** — requests five years of daily data in batches of 50 symbols using `yfinance`, with `auto_adjust=True`.
6. **Price extraction** — handles both single-level and MultiIndex column layouts returned by the data library.
7. **Data cleaning** — removes missing observations, duplicate dates and timezone information, then sorts observations chronologically.
8. **Eligibility checks** — checks that the first observation is within seven days after the five-year cutoff and that the last observation is no more than ten days before the analysis date.
9. **Return calculation** — calculates cumulative return using the first and last eligible adjusted-price observations.
10. **Ranking and export** — sorts returns descending and writes CSV reports.

## 3. Return calculation

For a symbol with eligible start and end adjusted prices:

```text
R = (P_end / P_start) - 1
```

Where:

- `P_start` is the first eligible adjusted-price observation in the measurement window.
- `P_end` is the last eligible adjusted-price observation.
- `R` is the cumulative observed-period return.

Example: if the starting adjusted price is 40 and the ending adjusted price is 50:

```text
R = (50 / 40) - 1 = 0.25 = 25%
```

This is a cumulative return, not a compound annual growth rate (CAGR). The actual start and end dates are written to the output so users can inspect the observation period.

## 4. Adjusted prices

The downloader sets `auto_adjust=True` and the script extracts the `Close` field returned by yfinance. The intention is to use automatically adjusted historical prices rather than unadjusted nominal closing prices. The exact adjustment and data semantics are determined by the upstream provider and library version.

## 5. Data quality checks

The script currently:

- Validates required columns in the Nasdaq symbol directory.
- Rejects an empty filtered universe.
- Drops missing price observations.
- Removes duplicate dates, retaining the last occurrence.
- Requires a usable starting price greater than zero.
- Excludes symbols without sufficient history.
- Excludes symbols whose latest available observation is more than ten days old.
- Records reasons for unavailable or excluded symbols.

These checks improve consistency but do not guarantee that every downloaded price series is correct or complete.

## 6. Ranking

Eligible securities are sorted by `five_year_return` in descending order. The console displays up to 20 rows, while the CSV contains the full eligible ranking.

The rank is based only on the calculated historical return. It does not account for volatility, drawdowns, liquidity, valuation, risk, investor objectives or portfolio diversification.

## 7. Implementation map

| Function | Responsibility |
|---|---|
| `load_nasdaq_companies()` | Retrieve, validate and filter the Nasdaq symbol directory |
| `extract_close_prices()` | Extract a symbol's close-price series from provider output |
| `download_prices()` | Download price data in batches and record unavailable symbols |
| `build_return_ranking()` | Apply eligibility checks and calculate/sort returns |
| `main()` | Orchestrate the workflow, print a summary and export CSV files |

## 8. Known methodological limitations

The current implementation uses a current listing universe, a fixed five-year lookback, daily data, a seven-day start tolerance and a ten-day end-recency threshold. These are implementation choices, not universal financial standards.

The current script does not calculate CAGR, volatility, maximum drawdown, benchmark-relative performance or risk-adjusted returns. These may be considered as future enhancements, but should be added with explicit definitions and tests.
