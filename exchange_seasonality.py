"""Explore five-year Nasdaq returns and recurring calendar-month patterns."""

from io import StringIO
from pathlib import Path
from urllib.request import urlopen

import pandas as pd
import yfinance as yf

from seasonal_analysis import build_seasonal_analysis


NASDAQ_LIST_URL = "https://www.nasdaqtrader.com/dynamic/SymDir/nasdaqlisted.txt"
DOWNLOAD_BATCH_SIZE = 50
DOWNLOAD_PERIOD = "10y"
TOP_COUNT = 20
OUTPUT_DIR = Path("data")


def load_nasdaq_companies() -> pd.DataFrame:
    with urlopen(NASDAQ_LIST_URL, timeout=30) as response:
        contents = response.read().decode("utf-8-sig")

    listings = pd.read_csv(
        StringIO(contents),
        sep="|",
        dtype=str,
        engine="python",
        skipfooter=1,
    )
    required_columns = {"Symbol", "Security Name", "Test Issue", "ETF", "NextShares"}
    missing_columns = required_columns.difference(listings.columns)
    if missing_columns:
        raise RuntimeError(
            "Nasdaq symbol directory is missing expected columns: "
            + ", ".join(sorted(missing_columns))
        )

    listings = listings.fillna("")
    security_name = listings["Security Name"]
    non_company_security = security_name.str.contains(
        r"\\b(warrants?|rights?|units?|notes?|debentures?|preferred)\\b",
        case=False,
        regex=True,
    )
    companies = listings.loc[
        listings["Test Issue"].eq("N")
        & listings["ETF"].eq("N")
        & listings["NextShares"].ne("Y")
        & ~non_company_security,
        ["Symbol", "Security Name"],
    ].copy()
    companies["Yahoo Symbol"] = companies["Symbol"].str.replace(".", "-", regex=False)
    companies = companies.drop_duplicates(subset="Yahoo Symbol").reset_index(drop=True)
    if companies.empty:
        raise RuntimeError("No Nasdaq-listed company symbols were found in the directory.")
    return companies


def extract_close_prices(data: pd.DataFrame, ticker: str) -> pd.Series | None:
    if data.empty:
        return None

    if isinstance(data.columns, pd.MultiIndex):
        for level in range(data.columns.nlevels):
            if "Close" not in data.columns.get_level_values(level):
                continue
            closes = data.xs("Close", axis=1, level=level)
            if isinstance(closes, pd.Series):
                return closes.dropna()
            if ticker in closes.columns:
                return closes[ticker].dropna()
            if len(closes.columns) == 1:
                return closes.iloc[:, 0].dropna()
            return None
        return None

    if "Close" not in data.columns:
        return None
    close = data["Close"]
    if isinstance(close, pd.DataFrame):
        if ticker in close.columns:
            close = close[ticker]
        elif len(close.columns) == 1:
            close = close.iloc[:, 0]
        else:
            return None
    return close.dropna()


def download_prices(tickers: list[str]) -> tuple[dict[str, pd.Series], dict[str, str]]:
    prices: dict[str, pd.Series] = {}
    unavailable: dict[str, str] = {}

    for offset in range(0, len(tickers), DOWNLOAD_BATCH_SIZE):
        batch = tickers[offset : offset + DOWNLOAD_BATCH_SIZE]
        data = yf.download(
            tickers=batch,
            period=DOWNLOAD_PERIOD,
            interval="1d",
            auto_adjust=True,
            progress=False,
            threads=8,
            timeout=30,
        )
        for ticker in batch:
            close = extract_close_prices(data, ticker)
            if close is None or close.empty:
                unavailable[ticker] = "No price history returned by the data provider."
                continue

            close.index = pd.DatetimeIndex(pd.to_datetime(close.index)).tz_localize(None)
            close = close[~close.index.duplicated(keep="last")].sort_index()
            prices[ticker] = close

    return prices, unavailable


def build_return_ranking(
    companies: pd.DataFrame,
    prices: dict[str, pd.Series],
    as_of: pd.Timestamp,
) -> tuple[pd.DataFrame, dict[str, str]]:
    cutoff = as_of - pd.DateOffset(years=5)
    latest_acceptable_start = cutoff + pd.Timedelta(days=7)
    earliest_acceptable_end = as_of - pd.Timedelta(days=10)
    records = []
    unavailable: dict[str, str] = {}

    for ticker, name, yahoo_symbol in companies[
        ["Symbol", "Security Name", "Yahoo Symbol"]
    ].itertuples(index=False, name=None):
        close = prices.get(yahoo_symbol)
        if close is None or close.empty:
            unavailable.setdefault(yahoo_symbol, "No usable price history returned.")
            continue

        period = close.loc[close.index >= cutoff]
        if period.empty or period.index[0] > latest_acceptable_start:
            unavailable[yahoo_symbol] = "Less than five years of price history."
            continue
        if period.index[-1] < earliest_acceptable_end:
            unavailable[yahoo_symbol] = "Latest price history is more than ten days old."
            continue

        start_price = float(period.iloc[0])
        end_price = float(period.iloc[-1])
        if start_price <= 0:
            unavailable[yahoo_symbol] = "Invalid starting price."
            continue

        records.append(
            {
                "ticker": ticker,
                "company": name,
                "start_date": period.index[0].date().isoformat(),
                "end_date": period.index[-1].date().isoformat(),
                "start_adjusted_price": start_price,
                "end_adjusted_price": end_price,
                "five_year_return": end_price / start_price - 1,
            }
        )

    ranking = pd.DataFrame.from_records(records)
    if ranking.empty:
        raise RuntimeError("No companies had sufficient, recent five-year price history.")
    return ranking.sort_values("five_year_return", ascending=False).reset_index(drop=True), unavailable


def main() -> None:
    companies = load_nasdaq_companies()
    print(f"Found {len(companies):,} currently listed Nasdaq company symbols.")
    prices, unavailable = download_prices(companies["Yahoo Symbol"].tolist())
    as_of = pd.Timestamp.today().normalize()

    ranking, excluded = build_return_ranking(companies, prices, as_of)
    unavailable.update(excluded)
    seasonal = build_seasonal_analysis(companies, prices, as_of)

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    ranking.to_csv(OUTPUT_DIR / "nasdaq_5y_returns.csv", index=False)
    seasonal.to_csv(OUTPUT_DIR / "nasdaq_seasonality.csv", index=False)
    pd.DataFrame(
        sorted(unavailable.items()),
        columns=["ticker", "reason"],
    ).to_csv(OUTPUT_DIR / "unavailable_symbols.csv", index=False)

    print(f"\\nTop {min(TOP_COUNT, len(ranking))} by adjusted-price return:")
    display = ranking.head(TOP_COUNT).copy()
    display["five_year_return"] = display["five_year_return"].map(
        lambda value: f"{value:.2%}"
    )
    print(
        display[
            ["ticker", "company", "start_date", "end_date", "five_year_return"]
        ].to_string(index=False)
    )
    print(
        f"\\nSeasonal statistics generated for {seasonal['ticker'].nunique():,} "
        f"companies across {len(seasonal):,} ticker/month combinations."
    )
    print(
        f"Ranked {len(ranking):,} companies; "
        f"{len(unavailable):,} were excluded or had unavailable data."
    )
    print(
        "Seasonal statistics describe historical calendar-month patterns. "
        "They are not forecasts or buy/sell signals."
    )
    print(
        "The universe contains companies listed now, so it excludes companies "
        "that delisted during the period and has survivorship bias."
    )
    print(f"\\nSaved results in: {OUTPUT_DIR}/")


if __name__ == "__main__":
    main()
