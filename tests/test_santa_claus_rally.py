import unittest
import pandas as pd

from santa_claus_rally import (
    analyse_santa_claus_rally,
    rank_santa_claus_rallies,
    summarise_santa_claus_rallies,
)


class SantaClausRallyTests(unittest.TestCase):
    def setUp(self):
        dates = pd.to_datetime([
            "2021-12-20", "2021-12-21", "2021-12-22", "2021-12-23",
            "2021-12-27", "2021-12-28", "2021-12-29", "2021-12-30",
            "2021-12-31", "2022-01-03", "2022-01-04",
            "2022-12-22", "2022-12-23", "2022-12-27", "2022-12-28",
            "2022-12-29", "2022-12-30", "2023-01-03", "2023-01-04",
        ])
        self.prices = pd.Series(
            [100, 101, 102, 103, 104, 105, 106, 107, 108, 110, 112,
             100, 99, 98, 97, 96, 95, 90, 92],
            index=dates,
        )

    def test_extracts_two_completed_windows(self):
        result = analyse_santa_claus_rally(self.prices)
        self.assertEqual(result.santa_year.tolist(), [2021, 2022])

    def test_return_uses_close_before_window_as_baseline(self):
        first = analyse_santa_claus_rally(self.prices).iloc[0]
        self.assertEqual(first.baseline_date, "2021-12-23")
        self.assertAlmostEqual(first.window_return, 112 / 103 - 1)

    def test_rank_returns_best_window_first(self):
        result = rank_santa_claus_rallies(
            analyse_santa_claus_rally(self.prices), top_n=1
        )
        self.assertEqual(result.iloc[0].santa_year, 2021)

    def test_summary_reports_positive_frequency(self):
        summary = summarise_santa_claus_rallies(
            analyse_santa_claus_rally(self.prices)
        )
        self.assertEqual(summary["observations"], 2)
        self.assertEqual(summary["positive_frequency"], 0.5)

    def test_as_of_excludes_incomplete_future_data(self):
        result = analyse_santa_claus_rally(
            self.prices, as_of=pd.Timestamp("2023-01-03")
        )
        self.assertEqual(result.santa_year.tolist(), [2021])

    def test_incomplete_window_is_excluded(self):
        result = analyse_santa_claus_rally(self.prices.loc[:"2023-01-03"])
        self.assertEqual(result.santa_year.tolist(), [2021])

    def test_empty_input(self):
        self.assertTrue(analyse_santa_claus_rally(pd.Series(dtype=float)).empty)


if __name__ == "__main__":
    unittest.main()
