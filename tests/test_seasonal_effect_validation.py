import unittest

import pandas as pd

from seasonal_effect_validation import (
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
            self.prices, start_year=2020, end_year=2022, minimum_years=1
        )
        self.assertEqual(result["observations"], 3)
        self.assertAlmostEqual(result["mean_excess_return"], 0.0, places=10)
        self.assertEqual(result["conclusion"], "outperformance_not_established")

    def test_short_history_is_not_mistaken_for_confirmation(self):
        result = validate_santa_claus_effect(
            self.prices, start_year=2020, end_year=2022, minimum_years=10
        )
        self.assertEqual(result["conclusion"], "insufficient_history")

    def test_empty_history_returns_insufficient_history(self):
        result = validate_santa_claus_effect(
            pd.Series(dtype=float), minimum_years=1
        )
        self.assertEqual(result["observations"], 0)
        self.assertEqual(result["conclusion"], "insufficient_history")

    def test_minimum_years_must_be_positive(self):
        with self.assertRaises(ValueError):
            validate_santa_claus_effect(self.prices, minimum_years=0)


if __name__ == "__main__":
    unittest.main()
