import unittest
import pandas as pd
from entry_window_engine import analyse_entry_windows


class EntryWindowEngineTests(unittest.TestCase):
    def test_uses_first_trading_session_of_each_month(self):
        dates = pd.to_datetime([
            "2022-01-03", "2022-01-04", "2022-02-03",
            "2023-01-03", "2023-01-04", "2023-02-03",
        ])
        prices = pd.Series([100, 110, 120, 100, 105, 110], index=dates)
        result = analyse_entry_windows(prices, holding_periods=(1,))
        january = result.loc[result.month_number.eq(1)].iloc[0]
        self.assertEqual(january.observations, 2)
        self.assertAlmostEqual(january.average_forward_return, 0.15)

    def test_incomplete_forward_period_is_excluded(self):
        dates = pd.to_datetime(["2023-01-02", "2023-02-01", "2023-03-01"])
        prices = pd.Series([100.0, 110.0, 120.0], index=dates)
        result = analyse_entry_windows(prices, holding_periods=(2,))
        self.assertTrue(result.empty)

    def test_positive_frequency_and_downside_statistics(self):
        dates = pd.to_datetime([
            "2021-01-04", "2021-02-05", "2022-01-03", "2022-02-03"
        ])
        prices = pd.Series([100.0, 120.0, 100.0, 90.0], index=dates)
        result = analyse_entry_windows(prices, holding_periods=(1,))
        january = result.loc[result.month_number.eq(1)].iloc[0]
        self.assertEqual(january.observations, 2)
        self.assertEqual(january.positive_outcomes, 1)
        self.assertAlmostEqual(january.positive_frequency, 0.5)
        self.assertAlmostEqual(january.worst_forward_return, -0.10)

    def test_drawdown_is_non_positive(self):
        dates = pd.to_datetime(["2023-01-02", "2023-01-10", "2023-02-03"])
        prices = pd.Series([100.0, 80.0, 90.0], index=dates)
        result = analyse_entry_windows(prices, holding_periods=(1,))
        january = result.loc[result.month_number.eq(1)].iloc[0]
        self.assertAlmostEqual(january.average_max_drawdown, -0.20)

    def test_prices_after_as_of_are_ignored(self):
        dates = pd.to_datetime([
            "2023-01-02", "2023-02-03", "2023-03-03", "2023-04-03"
        ])
        prices = pd.Series([100.0, 110.0, 120.0, 500.0], index=dates)
        result = analyse_entry_windows(
            prices, holding_periods=(1,), as_of=pd.Timestamp("2023-03-15")
        )
        self.assertNotIn("April", result.calendar_month.tolist())

    def test_invalid_holding_period_is_rejected(self):
        with self.assertRaises(ValueError):
            analyse_entry_windows(pd.Series([100.0]), holding_periods=(0,))

    def test_empty_input_returns_expected_columns(self):
        result = analyse_entry_windows(pd.Series(dtype=float), holding_periods=(1, 3))
        self.assertTrue(result.empty)
        self.assertIn("average_forward_return", result.columns)


if __name__ == "__main__":
    unittest.main()
