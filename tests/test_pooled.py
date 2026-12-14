from dataclasses import replace
import unittest

from src.evaluation.eda import Observation
from src.evaluation.pooled import RIDGE_MODELS, assess
from src.models.ridge import Ridge


def synthetic_surveillance():
    return {
        "INDICATOR": {
            f"{region}{entity}": {
                year: Observation(region, 20 + entity + (year - 2016) * slope, region, None)
                for year in range(2016, 2024)
            }
            for region, slope in (("A", 2), ("B", -1), ("C", 3))
            for entity in range(1, 4)
        }
    }


class PooledTest(unittest.TestCase):
    def test_ridge_with_constant_feature(self):
        fit = Ridge.fit([(1, 10), (1, 20), (1, 30)], [10, 20, 30], penalty=0.1)
        self.assertAlmostEqual(fit.predict((1, 20)), 20)
        self.assertLess(fit.predict((1, 10)), 20)
        self.assertGreater(fit.predict((1, 30)), 20)

    def test_target_values_do_not_affect_fit_or_selection(self):
        raw = synthetic_surveillance()
        original, selection = assess(raw, regional=False)
        for records in raw["INDICATOR"].values():
            records[2023] = replace(records[2023], percentage=95)
        rerun, new_selection = assess(raw, regional=False)
        self.assertEqual(selection, new_selection)
        self.assertEqual([row.predictions for row in original], [row.predictions for row in rerun])

    def test_outer_region_excluded_from_fit_and_selection(self):
        raw = synthetic_surveillance()
        original, selection = assess(raw, regional=True)
        for entity, records in raw["INDICATOR"].items():
            if entity.startswith("A"):
                records[2019] = replace(records[2019], percentage=99)
        rerun, new_selection = assess(raw, regional=True)
        self.assertEqual([row for row in selection if row[1] == "A"],
                         [row for row in new_selection if row[1] == "A"])

        def held_out_ridge(rows):
            return [(row.entity, *(row.predictions[model] for model in RIDGE_MODELS))
                    for row in rows if row.region == "A"]

        self.assertEqual(held_out_ridge(original), held_out_ridge(rerun))


if __name__ == "__main__":
    unittest.main()
