import unittest

from src.uncertainty.recency import INTERMITTENT, STALE, RecencyScale
from src.uncertainty.reporting_gaps import NaturalForecast, VolumeScale
from src.uncertainty.sensitivity import Point


def example(history, input_year, error):
    return 2022, NaturalForecast(Point("X", 20 + error, 20, input_year, 100), history, 20)


class RecencyTest(unittest.TestCase):
    def test_stale_age_increases_multiplier_and_intermittent_is_separate(self):
        development = [
            example("Four consecutive years", 2021, 2),
            example(STALE, 2020, 14),
            example(STALE, 2019, 27),
            example(INTERMITTENT, 2021, 9),
        ]
        fit = RecencyScale.fit(development, VolumeScale(100, 0))
        self.assertEqual(fit.factor("Short history", 1), 1)
        self.assertGreater(fit.factor(INTERMITTENT, 1), 1)
        self.assertGreater(fit.factor(STALE, 3), fit.factor(STALE, 2))
        self.assertLessEqual(fit.factor(STALE, 100), 2)

    def test_empty_gap_groups_leave_volume_scale_alone(self):
        fit = RecencyScale.fit([example("Short history", 2021, 5)], VolumeScale(100, 0))
        self.assertEqual(fit.factor(STALE, 4), 1)
        self.assertEqual(fit.factor(INTERMITTENT, 1), 1)
