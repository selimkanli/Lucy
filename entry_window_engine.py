"""Evaluate historical investment entry windows by calendar month."""
from __future__ import annotations

from collections.abc import Iterable
from numbers import Integral

import pandas as pd

RESULT_COLUMNS = [
    "calendar_month", "month_number", "holding_months", "observations",
    "positive_outcomes", "positive_frequency", "average_forward_return",
    "median_forward_return", "return_std_dev", "best_forward_return",
    "worst_forward_return", "average_max_drawdown", "worst_max_drawdown",
]
OBSERVATION_COLUMNS = [
    "calendar_month",
    "month_number",
    "holding_months",
    "entry_date",
    "exit_date",
    "forward_return",
    "maximum_drawdown",
]


def _clean_prices(prices: pd.Series, as_of: pd.Timestamp | None) -> pd.Series:
    if prices is None or prices.empty:
        return pd.Series(dtype=float)
    cleaned = prices.copy()
    cleaned.index = pd.DatetimeIndex(pd.to_datetime(cleaned.index))
    if cleaned.index.tz is not None:
        cleaned.index = cleaned.index.tz_localize(None)
    cleaned = pd.to_numeric(cleaned, errors="coerce").dropna()
    cleaned = cleaned[cleaned > 0]
    cleaned = cleaned[~cleaned.index.duplicated(keep="last")].sort_index()
    if as_of is not None:
        cutoff = pd.Timestamp(as_of)
        if cutoff.tzinfo is not None:
            cutoff = cutoff.tz_localize(None)
        cleaned = cleaned.loc[cleaned.index <= cutoff.normalize()]
    return cleaned.astype(float)


def _maximum_drawdown(path: pd.Series) -> float:
    running_peak = path.cummax()
    return float((path / running_peak - 1.0).min())

def _validate_holding_periods(
    holding_periods: Iterable[int],
) -> tuple[int, ...]:
    periods = tuple(holding_periods)

    if not periods:
        raise ValueError("Provide at least one holding period.")

    if any(
        isinstance(value, bool)
        or not isinstance(value, Integral)
        or value <= 0
        for value in periods
    ):
        raise ValueError(
            "Holding periods must be positive whole numbers of months, "
            "such as 1, 3, 6, or 12."
        )

    return tuple(dict.fromkeys(periods))

def historical_entry_observations(
    prices: pd.Series,
    holding_periods: Iterable[int] = (1, 3, 6, 12),
    *,
    as_of: pd.Timestamp | None = None,
    max_exit_delay_days: int = 7,
) -> pd.DataFrame:
    """Return individual historical entry observations."""

    periods = _validate_holding_periods(holding_periods)

    if (
        isinstance(max_exit_delay_days, bool)
        or not isinstance(max_exit_delay_days, Integral)
        or max_exit_delay_days < 0
    ):
        raise ValueError(
            "max_exit_delay_days must be a non-negative whole number."
        )

    series = _clean_prices(prices, as_of)

    if series.empty:
        return pd.DataFrame(columns=OBSERVATION_COLUMNS)

    dates = series.index
    records = []

    entry_dates = series.groupby(series.index.to_period("M")).apply(
        lambda month: month.index[0]
    )

    for entry_date in entry_dates:
        entry_date = pd.Timestamp(entry_date)
        entry_price = float(series.loc[entry_date])

        for holding_months in periods:
            target_date = entry_date + pd.DateOffset(months=holding_months)
            exit_position = int(dates.searchsorted(target_date, side="left"))

            if exit_position >= len(dates):
                continue

            exit_date = dates[exit_position]
            delay_days = (
                exit_date.normalize() - target_date.normalize()
            ).days

            if delay_days < 0 or delay_days > max_exit_delay_days:
                continue

            exit_price = float(series.iloc[exit_position])
            forward_return = exit_price / entry_price - 1.0

            path_start = int(dates.searchsorted(entry_date))
            drawdown = _maximum_drawdown(
                series.iloc[path_start:exit_position + 1]
            )

            records.append({
                "calendar_month": entry_date.strftime("%B"),
                "month_number": int(entry_date.month),
                "holding_months": holding_months,
                "entry_date": entry_date.date().isoformat(),
                "exit_date": exit_date.date().isoformat(),
                "forward_return": float(forward_return),
                "maximum_drawdown": drawdown,
            })

    return pd.DataFrame.from_records(
        records,
        columns=OBSERVATION_COLUMNS,
    )





def analyse_entry_windows(
    prices: pd.Series,
    holding_periods: Iterable[int] = (1, 3, 6, 12),
    *,
    as_of: pd.Timestamp | None = None,
    max_exit_delay_days: int = 7,
) -> pd.DataFrame:
    """Summarise historical entry observations by month and holding period."""

    observations = historical_entry_observations(
        prices,
        holding_periods,
        as_of=as_of,
        max_exit_delay_days=max_exit_delay_days,
    )

    if observations.empty:
        return pd.DataFrame(columns=RESULT_COLUMNS)

    grouped = observations.groupby(
        ["month_number", "holding_months"],
        sort=True,
    )

    summaries = []

    for (month_number, holding_months), group in grouped:
        returns = group["forward_return"]
        drawdowns = group["maximum_drawdown"]

        summaries.append({
            "calendar_month": pd.Timestamp(
                year=2000,
                month=int(month_number),
                day=1,
            ).strftime("%B"),
            "month_number": int(month_number),
            "holding_months": int(holding_months),
            "observations": int(returns.count()),
            "positive_outcomes": int((returns > 0).sum()),
            "positive_frequency": float((returns > 0).mean()),
            "average_forward_return": float(returns.mean()),
            "median_forward_return": float(returns.median()),
            "return_std_dev": (
                float(returns.std(ddof=1))
                if returns.count() > 1
                else float("nan")
            ),
            "best_forward_return": float(returns.max()),
            "worst_forward_return": float(returns.min()),
            "average_max_drawdown": float(drawdowns.mean()),
            "worst_max_drawdown": float(drawdowns.min()),
        })

    return (
        pd.DataFrame.from_records(summaries, columns=RESULT_COLUMNS)
        .sort_values(["holding_months", "month_number"])
        .reset_index(drop=True)
    )
