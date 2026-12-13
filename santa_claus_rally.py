"""Historical Santa Claus Rally analysis."""
import pandas as pd

def analyse_santa_claus_rally(prices, *, start_year=None, end_year=None, as_of=None):
    """Measure last 5 December sessions plus first 2 January sessions.

    Return is close-to-close from the session before the window to the
    second January session. Incomplete windows are excluded.
    """
    columns = ["santa_year", "window_start", "window_end", "baseline_date",
               "window_return", "positive_window", "maximum_drawdown"]
    if prices is None or prices.empty:
        return pd.DataFrame(columns=columns)
    s = prices.copy()
    s.index = pd.DatetimeIndex(pd.to_datetime(s.index))
    if s.index.tz is not None:
        s.index = s.index.tz_localize(None)
    s = pd.to_numeric(s, errors="coerce").dropna()
    s = s[s > 0]
    s = s[~s.index.duplicated(keep="last")].sort_index()
    if as_of is not None:
        cutoff = pd.Timestamp(as_of)
        if cutoff.tzinfo is not None:
            cutoff = cutoff.tz_localize(None)
        s = s.loc[s.index <= cutoff.normalize()]

    rows = []
    for year in sorted(set(s.index.year[s.index.month == 12])):
        dec = s.loc[(s.index.year == year) & (s.index.month == 12)]
        jan = s.loc[(s.index.year == year + 1) & (s.index.month == 1)]
        if len(dec) < 5 or len(jan) < 2:
            continue
        dec5, jan2 = dec.iloc[-5:], jan.iloc[:2]
        pos = s.index.get_loc(dec5.index[0])
        if not isinstance(pos, int) or pos == 0:
            continue
        baseline_date = s.index[pos - 1]
        baseline = float(s.iloc[pos - 1])
        end = float(jan2.iloc[-1])
        path = s.iloc[pos - 1:s.index.get_loc(jan2.index[-1]) + 1]
        ret = end / baseline - 1.0
        rows.append({
            "santa_year": int(year),
            "window_start": dec5.index[0].date().isoformat(),
            "window_end": jan2.index[-1].date().isoformat(),
            "baseline_date": baseline_date.date().isoformat(),
            "window_return": float(ret),
            "positive_window": bool(ret > 0),
            "maximum_drawdown": float((path / path.cummax() - 1).min()),
        })
    result = pd.DataFrame(rows, columns=columns)
    if start_year is not None:
        result = result.loc[result.santa_year >= int(start_year)]
    if end_year is not None:
        result = result.loc[result.santa_year <= int(end_year)]
    return result.reset_index(drop=True)

def rank_santa_claus_rallies(rallies, *, top_n=10):
    """Return the highest-return completed Santa windows."""
    if top_n <= 0:
        raise ValueError("top_n must be positive.")
    if rallies is None or rallies.empty:
        return rallies.copy() if rallies is not None else pd.DataFrame()
    return rallies.sort_values(
        ["window_return", "maximum_drawdown"], ascending=[False, False]
    ).head(top_n).reset_index(drop=True)

def summarise_santa_claus_rallies(rallies):
    """Summarise the observed historical windows."""
    if rallies is None or rallies.empty:
        return {"observations": 0, "positive_frequency": float("nan"),
                "average_return": float("nan"), "median_return": float("nan"),
                "best_return": float("nan"), "worst_return": float("nan")}
    r = rallies["window_return"]
    return {"observations": int(r.count()),
            "positive_frequency": float((r > 0).mean()),
            "average_return": float(r.mean()),
            "median_return": float(r.median()),
            "best_return": float(r.max()),
            "worst_return": float(r.min())}
