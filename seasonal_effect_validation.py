"""Validate the Santa Claus Rally against same-year control windows.

This module tests a seasonal hypothesis; it does not assume that a rally occurs.
Each control is a seven-session close-to-close window beginning in a calendar
month, using the same return convention as the Santa window. January controls
are excluded because they can overlap the preceding Santa window.
"""
from __future__ import annotations

import pandas as pd

from santa_claus_rally import analyse_santa_claus_rally


def _clean_daily_prices(prices: pd.Series, as_of=None) -> pd.Series:
    if prices is None or prices.empty:
        return pd.Series(dtype=float)
    series = prices.copy()
    series.index = pd.DatetimeIndex(pd.to_datetime(series.index))
    if series.index.tz is not None:
        series.index = series.index.tz_localize(None)
    series = pd.to_numeric(series, errors="coerce").dropna()
    series = series[series > 0]
    series = series[~series.index.duplicated(keep="last")].sort_index()
    if as_of is not None:
        cutoff = pd.Timestamp(as_of)
        if cutoff.tzinfo is not None:
            cutoff = cutoff.tz_localize(None)
        series = series.loc[series.index <= cutoff.normalize()]
    return series.astype(float)


def build_control_windows(prices: pd.Series, *, as_of=None) -> pd.DataFrame:
    """Build one non-overlapping seven-session control per Feb-Dec month.

    Each control starts at the first trading session of its month and measures
    the close-to-close return from the preceding session through session seven.
    January is omitted to avoid overlap with the prior Santa window.
    """
    columns = ["control_year", "control_month", "start_date", "end_date", "control_return"]
    series = _clean_daily_prices(prices, as_of)
    if len(series) < 8:
        return pd.DataFrame(columns=columns)

    rows = []
    for (year, month), month_prices in series.groupby(
        [series.index.year, series.index.month], sort=True
    ):
        if month == 1 or len(month_prices) < 7:
            continue
        first_date = month_prices.index[0]
        first_position = int(series.index.get_loc(first_date))
        if first_position == 0:
            continue
        end_date = month_prices.index[6]
        end_position = int(series.index.get_loc(end_date))
        baseline = float(series.iloc[first_position - 1])
        end_price = float(series.iloc[end_position])
        rows.append({
            "control_year": int(year),
            "control_month": int(month),
            "start_date": first_date.date().isoformat(),
            "end_date": end_date.date().isoformat(),
            "control_return": end_price / baseline - 1.0,
        })
    return pd.DataFrame(rows, columns=columns)


def validate_santa_claus_effect(
    prices: pd.Series,
    *,
    start_year=None,
    end_year=None,
    as_of=None,
    minimum_years: int = 10,
) -> dict:
    """Compare each Santa window with same-year non-January controls.

    A positive difference means the Santa return exceeded that year's average
    control return. The result is descriptive and does not claim causation or
    statistical significance.
    """
    if minimum_years < 1:
        raise ValueError("minimum_years must be positive.")

    santa = analyse_santa_claus_rally(
        prices, start_year=start_year, end_year=end_year, as_of=as_of
    )
    controls = build_control_windows(prices, as_of=as_of)
    if controls.empty or santa.empty:
        paired = pd.DataFrame(columns=[
            "santa_year", "santa_return", "control_average_return", "excess_return"
        ])
    else:
        control_by_year = controls.groupby("control_year")["control_return"].mean()
        paired = santa[["santa_year", "window_return"]].copy()
        paired["control_average_return"] = paired["santa_year"].map(control_by_year)
        paired = paired.dropna(subset=["control_average_return"])
        paired = paired.rename(columns={"window_return": "santa_return"})
        paired["excess_return"] = (
            paired["santa_return"] - paired["control_average_return"]
        )
        if start_year is not None:
            paired = paired.loc[paired.santa_year >= int(start_year)]
        if end_year is not None:
            paired = paired.loc[paired.santa_year <= int(end_year)]
        paired = paired.reset_index(drop=True)

    count = int(len(paired))
    mean_excess = float(paired.excess_return.mean()) if count else float("nan")
    positive_frequency = (
        float((paired.excess_return > 0).mean()) if count else float("nan")
    )
    if count < minimum_years:
        conclusion = "insufficient_history"
    elif mean_excess > 0 and positive_frequency > 0.5:
        conclusion = "historical_outperformance_observed"
    else:
        conclusion = "outperformance_not_established"

    return {
        "observations": count,
        "minimum_years": int(minimum_years),
        "mean_santa_return": (
            float(paired.santa_return.mean()) if count else float("nan")
        ),
        "mean_control_return": (
            float(paired.control_average_return.mean()) if count else float("nan")
        ),
        "mean_excess_return": mean_excess,
        "median_excess_return": (
            float(paired.excess_return.median()) if count else float("nan")
        ),
        "positive_excess_frequency": positive_frequency,
        "worst_excess_return": (
            float(paired.excess_return.min()) if count else float("nan")
        ),
        "conclusion": conclusion,
        "annual_comparison": paired,
        "control_windows": controls,
        "limitations": [
            "The comparison is descriptive, not a statistical significance test.",
            "Control windows are monthly samples and may still share broader market conditions.",
            "Results depend on the selected asset, price history and return convention.",
            "Historical outperformance does not predict future performance.",
        ],
    }
