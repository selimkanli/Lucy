import unittest

import numpy as np
import pandas as pd

from seasonal_effect_validation import (
    benjamini_hochberg,
    benjamini_yekutieli,
    build_control_windows,
    validate_santa_claus_effect,
)


class SeasonalEffectValidationTests(unittest.TestCase):
    def setUp(self):
        self.dates = pd.bdate_range("2019-01-01", "2023-02-15")
        self.prices = pd.Series(
            [100.0 * (1.01 ** i) for i in range(len(self.dates))],
            index=self.dates,
        )

    def test_control_windows_use_seven_sessions_and_exclude_january(self):
        controls = build_control_windows(self.prices)
        self.assertFalse(controls.empty)
        self.assertNotIn(1, controls.control_month.tolist())
        row = controls.iloc[0]
        start = pd.Timestamp(row.start_date)
        end = pd.Timestamp(row.end_date)
        self.assertEqual(len(self.prices.loc[start:end]), 7)
        self.assertAlmostEqual(row.control_return, 1.01 ** 7 - 1)

    def test_equal_daily_growth_does_not_show_santa_outperformance(self):
        result = validate_santa_claus_effect(
            self.prices, start_year=2020, end_year=2022, minimum_years=2,
            bootstrap_samples=500,
        )
        self.assertEqual(result["observations"], 3)
        self.assertAlmostEqual(result["mean_excess_return"], 0.0, places=10)
        self.assertEqual(result["conclusion"], "outperformance_not_established")
        self.assertFalse(np.isnan(result["bootstrap_mean_ci_low"]))

    def test_short_history_is_not_mistaken_for_confirmation(self):
        result = validate_santa_claus_effect(
            self.prices, start_year=2020, end_year=2022, minimum_years=20,
            bootstrap_samples=200,
        )
        self.assertEqual(result["conclusion"], "insufficient_history")

    def test_empty_history_returns_insufficient_history(self):
        result = validate_santa_claus_effect(
            pd.Series(dtype=float), minimum_years=2
        )
        self.assertEqual(result["observations"], 0)
        self.assertEqual(result["conclusion"], "insufficient_history")
        self.assertTrue(np.isnan(result["one_sample_t_p_value"]))

    def test_minimum_years_must_be_at_least_two(self):
        with self.assertRaises(ValueError):
            validate_santa_claus_effect(self.prices, minimum_years=1)

    def test_bootstrap_is_reproducible(self):
        first = validate_santa_claus_effect(
            self.prices, start_year=2020, end_year=2022, minimum_years=2,
            bootstrap_samples=500, random_state=7,
        )
        second = validate_santa_claus_effect(
            self.prices, start_year=2020, end_year=2022, minimum_years=2,
            bootstrap_samples=500, random_state=7,
        )
        self.assertEqual(
            first["bootstrap_mean_ci_low"], second["bootstrap_mean_ci_low"]
        )

    def test_benjamini_hochberg_preserves_order_and_nan(self):
        adjusted = benjamini_hochberg([0.01, 0.04, 0.03, float("nan")])
        self.assertAlmostEqual(adjusted[0], 0.03)
        self.assertAlmostEqual(adjusted[1], 0.04)
        self.assertAlmostEqual(adjusted[2], 0.04)
        self.assertTrue(np.isnan(adjusted[3]))

    def test_benjamini_yekutieli_is_more_conservative_than_bh(self):
        p_values = [0.01, 0.04, 0.03, float("nan")]
        bh = benjamini_hochberg(p_values)
        by = benjamini_yekutieli(p_values)
        harmonic_factor = 1 + 1 / 2 + 1 / 3
        for bh_value, by_value in zip(bh[:3], by[:3]):
            self.assertAlmostEqual(by_value, min(bh_value * harmonic_factor, 1.0))
            self.assertGreaterEqual(by_value, bh_value)
        self.assertTrue(np.isnan(by[3]))

    def test_benjamini_yekutieli_handles_empty_and_all_nan(self):
        self.assertEqual(benjamini_yekutieli([]), [])
        self.assertTrue(np.isnan(benjamini_yekutieli([float("nan")])[0]))

    def test_benjamini_yekutieli_rejects_invalid_p_values(self):
        with self.assertRaises(ValueError):
            benjamini_yekutieli([0.2, 1.1])
        with self.assertRaises(ValueError):
            benjamini_yekutieli([0.2, float("inf")])

    def test_benjamini_hochberg_rejects_invalid_p_values(self):
        with self.assertRaises(ValueError):
            benjamini_hochberg([0.2, 1.1])


if __name__ == "__main__":
    unittest.main()
