"""Statistically validate the Santa Claus Rally against same-year controls.

Inference uses one paired annual excess return per year. Daily observations and
monthly control windows are not treated as independent inferential samples.
"""
from __future__ import annotations

import numpy as np
import pandas as pd
from scipy import stats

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
    """Build one seven-session control per Feb-Dec month.

    Return runs from the close before the month's first trading session through
    the close of its seventh trading session. January is omitted to avoid
    overlap with the preceding Santa window.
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
        baseline = float(series.iloc[first_position - 1])
        end_price = float(series.loc[end_date])
        rows.append({
            "control_year": int(year),
            "control_month": int(month),
            "start_date": first_date.date().isoformat(),
            "end_date": end_date.date().isoformat(),
            "control_return": end_price / baseline - 1.0,
        })
    return pd.DataFrame(rows, columns=columns)


def benjamini_hochberg(p_values) -> list[float]:
    """Return Benjamini-Hochberg adjusted p-values, preserving input order.

    NaN values remain NaN and are excluded from the correction family.
    """
    values = np.asarray(list(p_values), dtype=float)
    if np.any(np.isinf(values)) or np.any(
        (values[np.isfinite(values)] < 0) | (values[np.isfinite(values)] > 1)
    ):
        raise ValueError("p-values must be between 0 and 1; infinity is invalid.")
    adjusted = np.full(values.shape, np.nan, dtype=float)
    valid = np.flatnonzero(np.isfinite(values))
    if not len(valid):
        return adjusted.tolist()

    order = valid[np.argsort(values[valid])]
    ranked = values[order]
    m = len(ranked)
    raw = ranked * m / np.arange(1, m + 1)
    monotone = np.minimum.accumulate(raw[::-1])[::-1]
    adjusted[order] = np.minimum(monotone, 1.0)
    return adjusted.tolist()


def benjamini_yekutieli(p_values) -> list[float]:
    """Return Benjamini-Yekutieli adjusted p-values, preserving input order.

    BY controls the false discovery rate under arbitrary dependence by
    multiplying the BH adjusted p-values by the harmonic factor
    c_m = sum(1 / i for i in 1..m), capped at 1. NaN values remain NaN
    and are excluded from the correction family.
    """
    values = np.asarray(list(p_values), dtype=float)
    if np.any(np.isinf(values)) or np.any(
        (values[np.isfinite(values)] < 0) | (values[np.isfinite(values)] > 1)
    ):
        raise ValueError("p-values must be between 0 and 1; infinity is invalid.")

    adjusted_bh = np.asarray(benjamini_hochberg(values), dtype=float)
    valid_count = int(np.isfinite(values).sum())
    if valid_count == 0:
        return adjusted_bh.tolist()

    harmonic_factor = float(np.sum(1.0 / np.arange(1, valid_count + 1)))
    valid = np.isfinite(values)
    adjusted_bh[valid] = np.minimum(adjusted_bh[valid] * harmonic_factor, 1.0)
    return adjusted_bh.tolist()


def _infer_annual_excess(excess: pd.Series, *, bootstrap_samples: int, random_state: int):
    """Calculate annual-level t inference, sign test and bootstrap CI."""
    values = excess.to_numpy(dtype=float)
    n = len(values)
    result = {
        "mean_excess_ci_low": float("nan"),
        "mean_excess_ci_high": float("nan"),
        "one_sample_t_statistic": float("nan"),
        "one_sample_t_p_value": float("nan"),
        "positive_excess_sign_p_value": float("nan"),
        "bootstrap_mean_ci_low": float("nan"),
        "bootstrap_mean_ci_high": float("nan"),
    }
    if n == 0:
        return result
    positives = int(np.sum(values > 0))
    result["positive_excess_sign_p_value"] = float(
        stats.binomtest(positives, n, p=0.5, alternative="greater").pvalue
    )
    if n < 2:
        return result

    mean = float(np.mean(values))
    sem = float(stats.sem(values))
    critical = float(stats.t.ppf(0.975, df=n - 1))
    result["mean_excess_ci_low"] = mean - critical * sem
    result["mean_excess_ci_high"] = mean + critical * sem
    test = stats.ttest_1samp(values, popmean=0.0, alternative="greater")
    result["one_sample_t_statistic"] = float(test.statistic)
    result["one_sample_t_p_value"] = float(test.pvalue)

    rng = np.random.default_rng(random_state)
    draws = rng.choice(values, size=(bootstrap_samples, n), replace=True).mean(axis=1)
    low, high = np.quantile(draws, [0.025, 0.975])
    result["bootstrap_mean_ci_low"] = float(low)
    result["bootstrap_mean_ci_high"] = float(high)
    return result


def validate_santa_claus_effect(
    prices: pd.Series,
    *,
    start_year=None,
    end_year=None,
    as_of=None,
    minimum_years: int = 20,
    bootstrap_samples: int = 10_000,
    random_state: int = 42,
) -> dict:
    """Compare Santa windows with same-year controls and quantify uncertainty.

    A positive annual excess return means the Santa window beat that year's
    average Feb-Dec control window. Inferential observations are paired years,
    not individual trading days or monthly controls.
    """
    if minimum_years < 2:
        raise ValueError("minimum_years must be at least 2.")
    if bootstrap_samples < 1:
        raise ValueError("bootstrap_samples must be positive.")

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
        paired["excess_return"] = paired["santa_return"] - paired["control_average_return"]
        if start_year is not None:
            paired = paired.loc[paired.santa_year >= int(start_year)]
        if end_year is not None:
            paired = paired.loc[paired.santa_year <= int(end_year)]
        paired = paired.reset_index(drop=True)

    count = int(len(paired))
    excess = paired["excess_return"] if count else pd.Series(dtype=float)
    inference = _infer_annual_excess(
        excess, bootstrap_samples=bootstrap_samples, random_state=random_state
    )
    mean_excess = float(excess.mean()) if count else float("nan")
    positive_frequency = float((excess > 0).mean()) if count else float("nan")

    statistically_supported = (
        count >= minimum_years
        and inference["mean_excess_ci_low"] > 0
        and inference["one_sample_t_p_value"] < 0.05
        and inference["positive_excess_sign_p_value"] < 0.05
    )
    if count < minimum_years:
        conclusion = "insufficient_history"
    elif statistically_supported:
        conclusion = "evidence_of_santa_window_outperformance"
    else:
        conclusion = "outperformance_not_established"

    return {
        "observations": count,
        "minimum_years": int(minimum_years),
        "mean_santa_return": float(paired.santa_return.mean()) if count else float("nan"),
        "mean_control_return": (
            float(paired.control_average_return.mean()) if count else float("nan")
        ),
        "mean_excess_return": mean_excess,
        "median_excess_return": float(excess.median()) if count else float("nan"),
        "positive_excess_frequency": positive_frequency,
        "worst_excess_return": float(excess.min()) if count else float("nan"),
        **inference,
        "conclusion": conclusion,
        "annual_comparison": paired,
        "control_windows": controls,
        "limitations": [
            "Inference uses one paired annual observation per year to reduce overlap-related pseudoreplication.",
            "The t-test assumes annual paired excess returns are independent and sufficiently well behaved; this may not hold.",
            "The bootstrap resamples years and can be unstable with small samples.",
            "The sign test evaluates whether positive excess returns occur more often than half the time; it does not measure effect size.",
            "The control is the average of first-seven-session windows in February through December, not a randomised control.",
            "Testing many assets or windows requires correcting p-values across the full pre-defined test family.",
            "Historical results do not predict future performance.",
        ],
    }
