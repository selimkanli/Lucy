# Data Sources and Limitations

## Data sources

Lucy currently relies on two external sources through its Python code and dependencies:

1. **Nasdaq Trader symbol directory** — the script downloads the Nasdaq-listed symbol directory from:
   `https://www.nasdaqtrader.com/dynamic/SymDir/nasdaqlisted.txt`
2. **Yahoo Finance data via yfinance** — the script requests daily historical prices through the `yfinance` Python package.

These services are external dependencies. Their availability, coverage, data definitions, rate limits and terms can change independently of Lucy. This project does not control or guarantee their data.

## Survivorship bias

The script starts with companies listed in the Nasdaq directory at the time of execution. It does not reconstruct the complete historical universe of companies that were listed during the entire five-year period.

Companies that delisted, failed, merged or otherwise left the exchange during the period may be absent. As a result, the ranking is affected by **survivorship bias** and should not be interpreted as a complete historical study of all Nasdaq-listed companies.

## Other limitations

- **Provider coverage:** not every symbol has complete price history.
- **Ticker changes:** symbols can change, and provider symbol conventions may differ.
- **Different observation dates:** securities may have different first and last observations within the permitted tolerances.
- **Historical data revisions:** providers may revise or correct historical data.
- **Adjusted-price semantics:** adjustment methodology is controlled by the upstream data provider.
- **No trading-cost model:** brokerage fees, taxes, bid/ask spreads, slippage and market impact are not included.
- **No risk analysis:** the current ranking does not measure volatility, drawdown, liquidity or risk-adjusted return.
- **No benchmark comparison:** returns are not compared with an index or alternative investment.
- **No prediction:** past returns do not establish likely future performance.

## Responsible use

Lucy is an educational and exploratory data-analysis project. It is not financial advice, a portfolio-management system, a trading strategy or a recommendation to buy, hold or sell any security.

Users should independently verify data and consider risk, costs, diversification, investment objectives and applicable regulations before making financial decisions.

## Reproducibility

Because the script retrieves current listings and external historical data at runtime, running it on different dates or with different versions of its dependencies may produce different results. For reproducible research, save the downloaded input data, record the run date and dependency versions, and document any data corrections or exclusions.
