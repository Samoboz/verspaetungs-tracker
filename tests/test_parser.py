import unittest

from tracker.parser import parse_board

from .helpers import at, board, entry


def parse_one(**extra):
    values = {"number": 10123, "planned": at(10), **extra}
    return parse_board(board(entry(**values)))[0]


class ParseBoardTest(unittest.TestCase):
    def test_reads_times_line_and_destination(self):
        departure = parse_one(actual=at(10, 12), platform={"name": "4"})
        self.assertEqual(departure.stop_id, "journey-10123/departure-10123")
        self.assertEqual((departure.planned, departure.changed), (at(10), at(10, 12)))
        self.assertEqual((departure.line, departure.destination, departure.platform), ("RE5", "Wesel", "4"))
        self.assertFalse(departure.cancelled)

    def test_schedule_only_has_no_forecast(self):
        self.assertIsNone(parse_one().changed)

    def test_reads_cancellation_of_stop_or_whole_journey(self):
        self.assertTrue(parse_one(cancelled=True).cancelled)
        journey = {"destination": {"evaNumber": "8000001"}, "journeyCancelled": True}
        self.assertTrue(parse_one(journeyInfo=journey).cancelled)

    def test_uses_shortened_destination(self):
        journey = {"destination": {"evaNumber": "8000001"}, "differingDestination": {"evaNumber": "999"}}
        self.assertEqual(parse_one(journeyInfo=journey).destination, "999")

    def test_builds_line_name_without_line(self):
        transport = {"category": "ICE", "journeyNumber": 642}
        self.assertEqual(parse_one(transport=transport).line, "ICE 642")
        transport = {"category": "S", "journeyNumber": 31001, "line": {"name": "1"}}
        self.assertEqual(parse_one(transport=transport).line, "S 1")

    def test_accepts_empty_board(self):
        self.assertEqual(parse_board(board()), [])


if __name__ == "__main__":
    unittest.main()
