from dataclasses import replace
import unittest

from src.ingestion.xmart import Record
from src.uncertainty.intervals import HOLDOUT, error_radius, evaluate_intervals


class IntervalTest(unittest.TestCase):
    def test_finite_sample_rank(self):
        self.assertEqual(error_radius(range(1, 11)), 10)
        self.assertEqual(error_radius([1, 2]), 100)
        with self.assertRaises(ValueError):
            error_radius([])

    def test_holdout_actuals_and_test_counts_do_not_change_forecasts(self):
        records = [
            Record(
                f"C{entity}", year, "AMR_INFECT_ECOLI",
                float(22 + entity + 2 * (year - 2016)),
                100, 22 + entity + 2 * (year - 2016), "verified_counts", None, None, None,
            )
            for entity in range(10)
            for year in range(2016, HOLDOUT + 1)
        ]
        altered = [
            replace(row, percentage=100, tested=123, resistant=123) if row.year == HOLDOUT else row
            for row in records
        ]
        tuning, policies, forecasts, eligible = evaluate_intervals(records)
        new_tuning, new_policies, new_forecasts, new_eligible = evaluate_intervals(altered)
        self.assertEqual((tuning, policies, eligible), (new_tuning, new_policies, new_eligible))

        def output_signature(rows):
            return [(r.forecast.country, r.model, r.forecast.predictions[r.model],
                     r.previous_tested, r.lower, r.upper) for r in rows]

        self.assertTrue(forecasts)
        self.assertEqual(output_signature(forecasts), output_signature(new_forecasts))
        self.assertTrue(any(a.covered != b.covered for a, b in zip(forecasts, new_forecasts)))


if __name__ == "__main__":
    unittest.main()
