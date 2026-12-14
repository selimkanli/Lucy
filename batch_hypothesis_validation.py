"""Batch validation of historical investment-entry hypotheses.

Each row of the input represents one completed historical forward-return
observation for an asset, entry month and holding horizon. The complete set of
asset/month/horizon groups supplied to this function is treated as one
pre-defined multiple-testing family.
"""
from __future__ import annotations

import numpy as np
import pandas as pd
from scipy import stats

from seasonal_effect_validation import benjamini_hochberg, benjamini_yekutieli

REQUIRED_COLUMNS = {"asset", "entry_month", "holding_months", "forward_return"}
RESULT_COLUMNS = [
    "asset", "entry_month", "holding_months", "observations",
    "mean_forward_return", "median_forward_return", "positive_frequency",
    "return_std_dev", "worst_forward_return", "raw_p_value",
    "bh_adjusted_p_value", "by_adjusted_p_value", "bh_significant",
    "by_significant", "minimum_observations_met",
]


def validate_hypothesis_batch(
    observations: pd.DataFrame,
    *,
    minimum_observations: int = 8,
    false_discovery_rate: float = 0.05,
) -> pd.DataFrame:
    """Test whether each asset/month/horizon group has mean return > 0.

    The p-value for each eligible group comes from a one-sided one-sample
    t-test against zero. BH and BY corrections are applied across every
    eligible group in this call. Groups below the minimum sample size remain
    in the report but receive NaN p-values and are excluded from the family.

    The caller is responsible for defining the family before examining
    results and for supplying observations sampled to avoid treating heavily
    overlapping daily holding periods as independent.
    """
    if minimum_observations < 2:
        raise ValueError("minimum_observations must be at least 2.")
    if not 0 < false_discovery_rate < 1:
        raise ValueError("false_discovery_rate must be between 0 and 1.")
    if not isinstance(observations, pd.DataFrame):
        raise TypeError("observations must be a pandas DataFrame.")
    missing = REQUIRED_COLUMNS.difference(observations.columns)
    if missing:
        raise ValueError(f"Missing required columns: {sorted(missing)}.")

    frame = observations[["asset", "entry_month", "holding_months", "forward_return"]].copy()
    if frame[["asset", "entry_month", "holding_months"]].isna().any().any():
        raise ValueError("Asset, entry_month and holding_months cannot be missing.")
    frame["asset"] = frame["asset"].astype(str).str.strip()
    frame["entry_month"] = frame["entry_month"].astype(str).str.strip()
    if (frame["asset"] == "").any() or (frame["entry_month"] == "").any():
        raise ValueError("Asset and entry_month values cannot be blank.")

    frame["holding_months"] = pd.to_numeric(frame["holding_months"], errors="coerce")
    if (frame["holding_months"].isna().any()
            or (frame["holding_months"] <= 0).any()
            or not np.equal(frame["holding_months"], np.floor(frame["holding_months"])).all()):
        raise ValueError("holding_months must contain positive whole numbers.")
    frame["forward_return"] = pd.to_numeric(frame["forward_return"], errors="coerce")
    if frame["forward_return"].isna().any() or not np.isfinite(frame["forward_return"]).all():
        raise ValueError("forward_return must contain finite numeric values.")

    keys = ["asset", "entry_month", "holding_months"]
    if frame.empty:
        return pd.DataFrame(columns=RESULT_COLUMNS)

    records = []
    for (asset, entry_month, holding_months), group in frame.groupby(keys, sort=True):
        values = group["forward_return"].to_numpy(dtype=float)
        n = len(values)
        eligible = n >= minimum_observations
        p_value = float("nan")
        if eligible:
            # A constant positive sample is evidence against a zero mean;
            # a constant non-positive sample cannot support mean > 0.
            if not np.all(values == values[0]):
                p_value = float(
                    stats.ttest_1samp(values, popmean=0.0, alternative="greater").pvalue
                )
        records.append({
            "asset": asset,
            "entry_month": entry_month,
            "holding_months": int(holding_months),
            "observations": int(n),
            "mean_forward_return": float(np.mean(values)),
            "median_forward_return": float(np.median(values)),
            "positive_frequency": float(np.mean(values > 0)),
            "return_std_dev": float(np.std(values, ddof=1)) if n > 1 else float("nan"),
            "worst_forward_return": float(np.min(values)),
            "raw_p_value": p_value,
            "minimum_observations_met": bool(eligible),
        })

    result = pd.DataFrame.from_records(records)
    raw = result["raw_p_value"].to_numpy(dtype=float)
    result["bh_adjusted_p_value"] = benjamini_hochberg(raw)
    result["by_adjusted_p_value"] = benjamini_yekutieli(raw)
    result["bh_significant"] = (
        result["bh_adjusted_p_value"] <= false_discovery_rate
    )
    result["by_significant"] = (
        result["by_adjusted_p_value"] <= false_discovery_rate
    )
    return result[RESULT_COLUMNS].sort_values(
        ["by_adjusted_p_value", "bh_adjusted_p_value", "asset", "entry_month", "holding_months"],
        na_position="last",
    ).reset_index(drop=True)
