# Lucy Methodology

## 1. Purpose

Lucy currently provides two descriptive views of the current Nasdaq-listed company universe:

1. A ranking by cumulative adjusted-price return over an approximately five-year observation window.
2. Historical calendar-month return statistics based on up to ten years of downloaded daily adjusted prices.

The seasonal analysis is intended as a research foundation for investigating recurring market patterns and, in a later layer, candidate entry windows. It does not estimate future returns or produce investment recommendations.

## 2. Data pipeline

The current workflow:

1. Downloads the Nasdaq Trader Nasdaq-listed symbol directory.
2. Validates the expected directory columns.
3. Excludes test issues, ETFs, NextShares and selected security names matching warrants, rights, units, notes, debentures and preferred securities.
4. Converts periods in Nasdaq symbols to hyphens for Yahoo Finance compatibility.
5. Downloads up to ten years of daily data in batches of 50 symbols using `yfinance` with `auto_adjust=True`.
6. Extracts the adjusted `Close` series from single-level or MultiIndex provider output.
7. Removes missing observations, duplicate dates and timezone information, then sorts observations chronologically.
8. Uses the available history for the seasonal analysis and applies the existing five-year eligibility checks to the ranking.
9. Exports the ranking, seasonal statistics and unavailable-symbol reports.

## 3. Five-year cumulative return

For a symbol with eligible start and end adjusted prices:

```text
R = (P_end / P_start) - 1
```

Where `P_start` and `P_end` are the first and last eligible adjusted-price observations in the five-year measurement window. This is cumulative observed-period return, not CAGR. Exact observation dates are included in the CSV.

## 4. Calendar-month seasonal returns

### 4.1 Month-end prices

For each ticker, daily adjusted prices are grouped by calendar month. The last available adjusted-price observation in each month is used as that month's observed month-end price.

### 4.2 Monthly return

A monthly return is calculated from consecutive calendar-month observations:

```text
monthly return = (current month-end adjusted price /
                  previous month-end adjusted price) - 1
```

A missing calendar month remains a gap. Lucy does not calculate a return across that gap and label it as if it were a single-month return. This avoids mixing multi-month holding periods into a calendar-month seasonal statistic.

Only observations dated on or before the analysis date are considered. The current calendar month is excluded because its final monthly observation may not yet exist.

### 4.3 Grouping and statistics

Returns are grouped by ticker and calendar month (January through December). For each group, Lucy reports:

| Field | Meaning |
|---|---|
| `observations` | Number of valid monthly returns in the group |
| `positive_years` | Number of observations with a return greater than zero |
| `positive_year_frequency` | Positive observations divided by all observations |
| `average_return` | Arithmetic mean of the observed monthly returns |
| `median_return` | Median observed monthly return |
| `return_std_dev` | Sample standard deviation; undefined for one observation |
| `best_return` | Highest observed monthly return |
| `worst_return` | Lowest observed monthly return |

The positive-return frequency is descriptive. For example, a month that was positive in eight of ten observations is not automatically a dependable entry window. The size of returns, downside outcomes, dispersion, sample size and the broader market regime also matter.

## 5. Interpretation and research boundaries

Seasonality and bull-market detection are different questions. A calendar month may have a positive historical tendency without the market being in a broader bull regime. Conversely, a bull market may persist through seasonally weak months.

The current Layer 2 implementation describes calendar-month history. It does not yet:
- classify bull or bear market regimes;
- measure returns after a candidate entry month;
- compare candidate entry windows with buy-and-hold or a benchmark;
- estimate transaction costs or investor-specific outcomes;
- establish statistical significance or a tradable seasonal effect;
- validate a candidate strategy on data not used to discover it.

Any later entry-window research should examine forward returns, downside risk, sample size, multiple-testing risk and out-of-sample performance. It should avoid selecting a pattern solely because it looks attractive in the same historical data used to discover it.

## 6. Implementation map

| Function | Responsibility |
|---|---|
| `load_nasdaq_companies()` | Retrieve, validate and filter the Nasdaq symbol directory |
| `extract_close_prices()` | Extract a symbol's adjusted close series |
| `download_prices()` | Download price data in batches and record unavailable symbols |
| `build_return_ranking()` | Apply five-year eligibility checks and calculate/sort cumulative returns |
| `build_seasonal_analysis()` | Calculate consecutive month-end returns and calendar-month statistics |
| `main()` | Orchestrate downloads, analysis, console output and CSV exports |

## 7. Known limitations

The universe consists of companies listed at the time of execution. Delisted companies may be absent, creating survivorship bias. Price history, corporate-action adjustments, ticker mappings and data availability depend on external providers. The current implementation does not guarantee a complete historical universe or fully reproducible data snapshot.
