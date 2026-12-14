import unittest

import numpy as np
import pandas as pd

from batch_hypothesis_validation import validate_hypothesis_batch


class BatchHypothesisValidationTests(unittest.TestCase):
    def test_adjusts_across_all_asset_month_horizon_groups(self):
        rows = []
        for asset in ["AAA", "BBB"]:
            for month in ["January", "July"]:
                for value in [0.10, 0.12, 0.11, 0.09, 0.13, 0.08, 0.14, 0.10]:
                    rows.append({
                        "asset": asset, "entry_month": month,
                        "holding_months": 3, "forward_return": value,
                    })
        result = validate_hypothesis_batch(pd.DataFrame(rows), minimum_observations=8)
        self.assertEqual(len(result), 4)
        self.assertTrue((result.bh_adjusted_p_value >= result.raw_p_value).all())
        self.assertTrue((result.by_adjusted_p_value >= result.bh_adjusted_p_value).all())

    def test_insufficient_groups_are_reported_but_not_tested(self):
        data = pd.DataFrame([
            {"asset": "AAA", "entry_month": "January",
             "holding_months": 3, "forward_return": 0.1},
            {"asset": "AAA", "entry_month": "January",
             "holding_months": 3, "forward_return": 0.2},
        ])
        result = validate_hypothesis_batch(data, minimum_observations=8)
        self.assertEqual(result.loc[0, "observations"], 2)
        self.assertTrue(np.isnan(result.loc[0, "raw_p_value"]))
        self.assertFalse(result.loc[0, "bh_significant"])

    def test_empty_input_returns_expected_columns(self):
        data = pd.DataFrame(columns=[
            "asset", "entry_month", "holding_months", "forward_return"
        ])
        result = validate_hypothesis_batch(data)
        self.assertTrue(result.empty)
        self.assertIn("by_adjusted_p_value", result.columns)

    def test_rejects_missing_columns(self):
        with self.assertRaises(ValueError):
            validate_hypothesis_batch(pd.DataFrame({"asset": ["AAA"]}))

    def test_rejects_invalid_parameters_and_returns(self):
        data = pd.DataFrame([{
            "asset": "AAA", "entry_month": "January",
            "holding_months": 3, "forward_return": np.inf,
        }])
        with self.assertRaises(ValueError):
            validate_hypothesis_batch(data)
        with self.assertRaises(ValueError):
            validate_hypothesis_batch(pd.DataFrame(columns=[
                "asset", "entry_month", "holding_months", "forward_return"
            ]), false_discovery_rate=1.0)

    def test_constant_sample_is_not_given_degenerate_t_test_p_value(self):
        data = pd.DataFrame([{
            "asset": "AAA", "entry_month": "January",
            "holding_months": 3, "forward_return": 0.05,
        }] * 8)
        result = validate_hypothesis_batch(data)
        self.assertTrue(np.isnan(result.loc[0, "raw_p_value"]))


if __name__ == "__main__":
    unittest.main()
