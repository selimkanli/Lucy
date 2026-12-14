# Batch hypothesis validation

Lucy can test many historical entry-window hypotheses in one pre-defined family.
A hypothesis is one combination of:

- asset;
- calendar entry month;
- forward holding period.

The input to `validate_hypothesis_batch` contains one row per completed historical
forward-return observation, with columns `asset`, `entry_month`,
`holding_months` and `forward_return`.

For each group, Lucy tests the one-sided hypothesis that the mean forward return
is greater than zero. Groups below the configured minimum observation count are
reported descriptively but do not receive a p-value. BH and BY adjusted p-values
are then calculated across all eligible groups in that call.

## Choosing the correction

- **BH** controls the false discovery rate under independence and certain
  positive-dependence conditions.
- **BY** controls the false discovery rate under arbitrary dependence and is
  generally more conservative.
- Neither method measures portfolio risk or expected investment profit.

The family must be defined before looking at results. For example, if the
research question covers 30 assets, 12 entry months and 4 holding periods, the
intended family contains up to 1,440 asset/month/horizon hypotheses. Do not run
separate corrections by asset or month if the actual research question is to
discover opportunities across the full universe; doing so would understate the
number of tests.

## Important sampling limitation

The t-test assumes observations within each group are independent and drawn
from a suitable population. Daily entry dates with overlapping holding periods
are not independent. Lucy should use a documented non-overlapping sampling
scheme (for example, one entry observation per asset/month/year) or later add
dependence-aware inference such as block resampling. Multiple-testing
correction does not repair dependence within each individual test.

## Interpretation

An adjusted p-value below the chosen false-discovery-rate threshold indicates
that the hypothesis survives the selected multiple-testing procedure. It does
not prove the pattern will recur, guarantee positive future returns, or
establish that the asset is suitable for a portfolio.

Use the results as an evidence filter. Then assess effect size, positive-return
frequency, drawdowns, volatility, liquidity, transaction costs, correlations,
out-of-sample performance and portfolio-level risk separately.

## Current scope

This module is a batch validation layer, not yet connected to the live market
data downloader, agent, API or portfolio allocator. It does not fetch prices
or decide which hypotheses belong in a research family automatically.
