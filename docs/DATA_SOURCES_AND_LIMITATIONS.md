# Data Sources and Limitations

## Data sources

Lucy currently relies on two external sources:

1. **Nasdaq Trader symbol directory** — the script downloads the Nasdaq-listed symbol directory from `https://www.nasdaqtrader.com/dynamic/SymDir/nasdaqlisted.txt`.
2. **Yahoo Finance through yfinance** — the script requests daily historical prices through the `yfinance` Python package.

Availability, coverage, data definitions, rate limits and terms can change independently of Lucy. The project does not control or guarantee the external data.

## Seasonal-analysis assumptions

- Daily adjusted prices are grouped by calendar month.
- The last available observation in each month is treated as the observed month-end price.
- A monthly return is calculated only when the preceding calendar month also has an observed month-end price.
- Missing months remain gaps; returns are not calculated across them as if they were one-month returns.
- Prices dated after the analysis date are ignored.
- The current calendar month is excluded because it may be incomplete.
- The report describes the available observations; it does not imply that every calendar month has the same number of observations.

These rules reduce some avoidable calculation errors but do not guarantee that provider data is complete or accurate.

## Survivorship bias

The script starts with companies listed in the Nasdaq directory at execution time. It does not reconstruct the complete historical universe of companies listed throughout the measurement period.

Companies that delisted, failed, merged or otherwise left the exchange may be absent. This creates survivorship bias and means the report is not a complete historical study of all Nasdaq-listed companies.

## Other limitations

- **Provider coverage:** not every symbol has complete price history.
- **Ticker changes:** symbols and provider conventions can differ over time.
- **Adjusted-price semantics:** adjustment methodology is controlled by the upstream provider.
- **Unequal sample sizes:** missing history can result in different observation counts across tickers and calendar months.
- **Descriptive statistics:** averages and positive-return frequencies can be unstable with small samples and do not establish a repeatable seasonal effect.
- **Data mining:** searching many tickers and months increases the chance of finding apparently attractive patterns by chance.
- **No forward validation:** the current seasonal layer does not test what happened after candidate entry months.
- **No trading-cost model:** brokerage fees, taxes, bid/ask spreads, slippage and market impact are not included.
- **No market-regime classification:** seasonal statistics do not identify bull or bear markets.
- **No prediction:** past returns do not establish likely future performance.

## Responsible use

Lucy is an educational and exploratory data-analysis project. It is not financial advice, a portfolio-management system, a trading strategy or a recommendation to buy, hold or sell any security.

Any future entry-window research should evaluate forward returns, downside risk, benchmark comparisons, transaction costs, multiple-testing risk and out-of-sample performance before drawing conclusions.

## Reproducibility

Because Lucy retrieves current listings and external price history at runtime, results can differ between runs. For reproducible research, save the downloaded input data, record the run date and dependency versions, and document corrections or exclusions.
