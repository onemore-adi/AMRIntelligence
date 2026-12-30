from dataclasses import replace
import unittest

from src.evaluation.eda import INDICATORS
from src.ingestion.xmart import Record
from src.uncertainty.sensitivity import run


def surveillance():
    return [
        Record(category + str(entity), year, category, float(year - 2000 + entity),
               100, year - 2000 + entity, "verified_counts", None, None, None)
        for category in INDICATORS
        for entity in range(10)
        for year in range(2016, 2025)
    ]


class SensitivityTest(unittest.TestCase):
    def test_masks_and_reserved_year_isolation(self):
        records = surveillance()
        modified = [replace(row, percentage=99, resistant=99) if row.year == 2024 else row
                    for row in records]
        assessments, folds = run(records)
        self.assertEqual((assessments, folds), run(modified))
        self.assertEqual({row.year for row in assessments}, {2022, 2023})
        rates = {(row.country, row.year): row.percentage for row in records}
        for row in assessments:
            expected_age = {(1, 2): 3, (1,): 2}.get(row.withheld, 1)
            self.assertEqual(row.point.input_year, row.year - expected_age)
            if row.withheld:
                self.assertEqual(row.point.prediction, rates[row.point.country, row.point.input_year])

    def test_assessment_outcomes_do_not_change_that_folds_bounds(self):
        records = surveillance()
        modified = [replace(row, percentage=99, resistant=99) if row.year == 2023 else row
                    for row in records]

        def frozen_bounds(dataset):
            rows, _ = run(dataset)
            return [
                (row.category, row.point.country, row.withheld, row.point.prediction,
                 row.calibration, row.pooled, row.volume)
                for row in rows if row.year == 2023
            ]

        self.assertTrue(frozen_bounds(records))
        self.assertEqual(frozen_bounds(records), frozen_bounds(modified))
