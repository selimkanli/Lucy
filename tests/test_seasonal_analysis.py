import unittest

import pandas as pd

from seasonal_analysis import build_seasonal_analysis


class SeasonalAnalysisTests(unittest.TestCase):
    def setUp(self):
        self.companies = pd.DataFrame(
            [{"Yahoo Symbol": "ABC", "Security Name": "ABC Corporation"}]
        )

    def test_monthly_statistics_use_completed_months(self):
        dates = pd.date_range("2023-01-01", "2024-04-30", freq="D")
        prices = pd.Series(index=dates, dtype=float)
        prices.loc["2023-01-31"] = 100
        prices.loc["2023-02-28"] = 110
        prices.loc["2023-03-31"] = 99
        prices.loc["2024-01-31"] = 108.9
        prices.loc["2024-02-29"] = 119.79
        prices.loc["2024-03-31"] = 107.811
        prices.loc["2024-04-30"] = 130

        result = build_seasonal_analysis(
            self.companies,
            {"ABC": prices.dropna()},
            pd.Timestamp("2024-04-15"),
        )

        february = result.loc[result["month_number"].eq(2)].iloc[0]
        march = result.loc[result["month_number"].eq(3)].iloc[0]
        april = result.loc[result["month_number"].eq(4)]

        self.assertEqual(february["observations"], 2)
        self.assertAlmostEqual(february["average_return"], 0.10, places=8)
        self.assertEqual(february["positive_years"], 2)
        self.assertAlmostEqual(february["positive_year_frequency"], 1.0)
        self.assertEqual(march["observations"], 2)
        self.assertAlmostEqual(march["average_return"], -0.10, places=8)
        self.assertTrue(april.empty)

    def test_missing_calendar_month_does_not_create_multimonth_return(self):
        dates = pd.to_datetime(
            ["2023-01-31", "2023-03-31", "2023-04-30"]
        )
        prices = pd.Series([100.0, 120.0, 132.0], index=dates)

        result = build_seasonal_analysis(
            self.companies,
            {"ABC": prices},
            pd.Timestamp("2023-05-15"),
        )

        march = result.loc[result["month_number"].eq(3)]
        april = result.loc[result["month_number"].eq(4)]

        self.assertTrue(march.empty)
        self.assertEqual(april.iloc[0]["observations"], 1)
        self.assertAlmostEqual(april.iloc[0]["average_return"], 0.10)

    def test_prices_after_as_of_date_are_ignored(self):
        dates = pd.to_datetime(
            ["2023-01-31", "2023-02-28", "2023-03-31", "2023-04-30"]
        )
        prices = pd.Series([100.0, 110.0, 121.0, 200.0], index=dates)

        result = build_seasonal_analysis(
            self.companies,
            {"ABC": prices},
            pd.Timestamp("2023-03-15"),
        )

        self.assertEqual(result["month_number"].tolist(), [2])
        self.assertAlmostEqual(result.iloc[0]["average_return"], 0.10)

    def test_empty_or_insufficient_price_data_returns_empty_frame(self):
        result = build_seasonal_analysis(
            self.companies,
            {"ABC": pd.Series(dtype=float)},
            pd.Timestamp("2024-04-15"),
        )
        self.assertTrue(result.empty)

    def test_company_name_is_attached_to_results(self):
        dates = pd.to_datetime(["2023-01-31", "2023-02-28", "2023-03-31"])
        prices = pd.Series([100.0, 105.0, 110.0], index=dates)
        result = build_seasonal_analysis(
            self.companies,
            {"ABC": prices},
            pd.Timestamp("2023-04-15"),
        )
        self.assertEqual(result.iloc[0]["company"], "ABC Corporation")


if __name__ == "__main__":
    unittest.main()
