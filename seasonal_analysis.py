"""Calculate calendar-month return statistics from adjusted daily prices."""

from __future__ import annotations

import pandas as pd


SEASONAL_COLUMNS = [
    "ticker",
    "company",
    "calendar_month",
    "month_number",
    "observations",
    "positive_years",
    "positive_year_frequency",
    "average_return",
    "median_return",
    "return_std_dev",
    "best_return",
    "worst_return",
]


def build_seasonal_analysis(
    companies: pd.DataFrame,
    prices: dict[str, pd.Series],
    as_of: pd.Timestamp,
) -> pd.DataFrame:
    """Summarise historical returns by calendar month for each company.

    Monthly returns are calculated from consecutive month-end adjusted closes.
    The current calendar month is excluded because it may be incomplete.
    """
    as_of = pd.Timestamp(as_of).normalize()
    current_month = as_of.to_period("M")
    company_names = companies.set_index("Yahoo Symbol")["Security Name"].to_dict()
    records: list[dict] = []

    for ticker, close in prices.items():
        if close is None or close.empty:
            continue

        series = close.copy()
        series.index = pd.DatetimeIndex(pd.to_datetime(series.index))
        if series.index.tz is not None:
            series.index = series.index.tz_localize(None)
        series = series[~series.index.duplicated(keep="last")].sort_index()
        series = pd.to_numeric(series, errors="coerce").dropna()
        series = series[series > 0]
        if series.empty:
            continue

        month_end_prices = series.resample("M").last().dropna()
        monthly_returns = month_end_prices.pct_change(fill_method=None).dropna()
        monthly_returns = monthly_returns[
            monthly_returns.index.to_period("M") < current_month
        ]
        if monthly_returns.empty:
            continue

        frame = pd.DataFrame({"return": monthly_returns})
        frame["month_number"] = frame.index.month
        grouped = frame.groupby("month_number")["return"]

        for month_number, values in grouped:
            records.append(
                {
                    "ticker": ticker,
                    "company": company_names.get(ticker, ""),
                    "calendar_month": pd.Timestamp(
                        year=2000, month=int(month_number), day=1
                    ).strftime("%B"),
                    "month_number": int(month_number),
                    "observations": int(values.count()),
                    "positive_years": int((values > 0).sum()),
                    "positive_year_frequency": float((values > 0).mean()),
                    "average_return": float(values.mean()),
                    "median_return": float(values.median()),
                    "return_std_dev": (
                        float(values.std(ddof=1)) if values.count() > 1 else float("nan")
                    ),
                    "best_return": float(values.max()),
                    "worst_return": float(values.min()),
                }
            )

    if not records:
        return pd.DataFrame(columns=SEASONAL_COLUMNS)

    return (
        pd.DataFrame.from_records(records, columns=SEASONAL_COLUMNS)
        .sort_values(["ticker", "month_number"])
        .reset_index(drop=True)
    )
