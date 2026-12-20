import unittest
from datetime import timedelta

from tracker.stats import build_stats, delay_minutes

from .helpers import NOON


def departure(line="RE 5", minutes_before_noon=60, delay=0, cancelled=False, checked=True):
    planned = NOON - timedelta(minutes=minutes_before_noon)
    return {
        "line": line,
        "destination": "Wesel",
        "planned": planned,
        "changed": planned + timedelta(minutes=delay),
        "cancelled": cancelled,
        "checked_at": NOON if checked else None,
    }


class StatsTest(unittest.TestCase):
    def test_six_minutes_count_as_late(self):
        stats = build_stats([departure(delay=5), departure(delay=6)], NOON)
        self.assertEqual(stats["total"]["punctual_percent"], 50.0)
        self.assertEqual(stats["total"]["average_delay"], 5.5)

    def test_early_departure_is_no_negative_delay(self):
        self.assertEqual(delay_minutes(departure(delay=-3)), 0)

    def test_cancelled_trains_do_not_change_the_average(self):
        stats = build_stats([departure(delay=4), departure(cancelled=True)], NOON)
        self.assertEqual(stats["total"]["count"], 2)
        self.assertEqual(stats["total"]["cancelled"], 1)
        self.assertEqual(stats["total"]["average_delay"], 4.0)

    def test_ignores_departures_still_in_the_future(self):
        stats = build_stats([departure(minutes_before_noon=5, delay=10)], NOON)
        self.assertEqual(stats["total"]["count"], 0)
        self.assertIsNone(stats["total"]["punctual_percent"])

    def test_ignores_departures_nobody_observed(self):
        missed = departure(minutes_before_noon=120)
        missed["checked_at"] = missed["planned"] - timedelta(minutes=45)
        stats = build_stats([missed, departure(checked=False)], NOON)
        self.assertEqual(stats["total"]["count"], 0)

    def test_sorts_worst_line_first(self):
        stats = build_stats([departure("RB 31", delay=1), departure("RE 5", delay=20)], NOON)
        self.assertEqual([row["line"] for row in stats["lines"]], ["RE 5", "RB 31"])
        self.assertEqual([row["line"] for row in stats["latest"]], ["RE 5"])


if __name__ == "__main__":
    unittest.main()
