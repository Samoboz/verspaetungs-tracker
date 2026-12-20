import tempfile
import unittest
from datetime import timedelta
from pathlib import Path

from tracker.collector import collect
from tracker.stats import build_stats
from tracker.store import Store

from .helpers import EVA, NOON, FakeApi, at, entry


class CollectorTest(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.store = Store(Path(folder.name) / "test.db")

    def run_once(self, now, *entries):
        return collect(FakeApi(*entries), self.store, EVA, now)

    def test_requests_three_hours_around_now(self):
        api = FakeApi()
        collect(api, self.store, EVA, NOON)
        self.assertEqual(api.windows, [(at(10), at(11)), (at(11), at(12)), (at(12), at(13))])

    def test_catches_up_after_a_pause(self):
        self.run_once(at(6), entry(1, at(6)))
        api = FakeApi()
        collect(api, self.store, EVA, NOON)
        self.assertEqual((api.windows[0][0], api.windows[-1][1]), (at(4), at(13)))
        self.assertTrue(all(first[1] == second[0] for first, second in zip(api.windows, api.windows[1:])))

    def test_catches_up_at_most_seven_days(self):
        self.run_once(at(6), entry(1, at(6)))
        api = FakeApi()
        later = NOON + timedelta(days=30)
        collect(api, self.store, EVA, later)
        self.assertEqual(api.windows[0][0], later - timedelta(days=7))

    def test_stores_each_departure_once(self):
        self.assertEqual(self.run_once(NOON, entry(1, at(11))), (1, []))
        self.run_once(NOON, entry(1, at(11)))
        self.assertEqual(len(self.store.departures(EVA)), 1)

    def test_reports_truncated_lists(self):
        api = FakeApi(truncated=["REGIONAL_TRAIN"])
        self.assertEqual(collect(api, self.store, EVA, NOON), (0, ["REGIONAL_TRAIN"]))

    def test_later_poll_updates_delay_and_cancellation(self):
        self.run_once(at(10), entry(1, at(11)))
        self.run_once(at(11), entry(1, at(11), at(11, 20), cancelled=True))
        departure = self.store.departures(EVA)[0]
        self.assertEqual(departure["changed"], at(11, 20))
        self.assertTrue(departure["cancelled"])
        self.assertEqual(departure["checked_at"], at(11))

    def test_keeps_forecast_when_only_schedule_is_returned(self):
        self.run_once(at(11), entry(1, at(11), at(11, 20)))
        self.run_once(at(12), entry(1, at(11)))
        self.assertEqual(self.store.departures(EVA)[0]["changed"], at(11, 20))

    def test_departure_not_seen_near_its_time_is_not_counted(self):
        self.run_once(at(9), entry(1, at(11)))
        later = NOON + timedelta(hours=3)
        self.run_once(later)
        self.assertEqual(build_stats(self.store.departures(EVA), later)["total"]["count"], 0)


if __name__ == "__main__":
    unittest.main()
