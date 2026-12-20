import io
import json
import tempfile
import unittest
import urllib.error
from pathlib import Path

from tracker.config import load_config
from tracker.db_api import ApiError, OpenBoardsApi

from .helpers import EVA, NOON, at, stamp


def failing(code):
    def opener(request, timeout):
        raise urllib.error.HTTPError(request.full_url, code, "Fehler", {}, None)

    return opener


class ApiTest(unittest.TestCase):
    def test_sends_request_with_keys_and_time_window(self):
        seen = []

        def opener(request, timeout):
            seen.append(request)
            return io.BytesIO(b'{"departures": []}')

        response = OpenBoardsApi("id", "key", opener).departures(EVA, NOON, at(13))
        request = seen[0]
        body = json.loads(request.data)
        self.assertEqual(response, {"departures": []})
        self.assertEqual(request.get_method(), "POST")
        self.assertTrue(request.full_url.endswith("/open-boards/v1/departures"))
        self.assertEqual(request.get_header("Db-client-id"), "id")
        self.assertEqual(request.get_header("Db-api-key"), "key")
        self.assertEqual(request.get_header("Accept"), "application/json")
        self.assertEqual(body["stopPlaceOrStation"], {"evaNumbers": [EVA]})
        self.assertEqual(body["timeWindow"], {"timeStart": stamp(NOON), "timeEnd": stamp(at(13))})

    def test_requires_keys(self):
        with self.assertRaises(ApiError):
            OpenBoardsApi("", "")

    def test_explains_unknown_station(self):
        with self.assertRaisesRegex(ApiError, "Bahnhof"):
            OpenBoardsApi("id", "key", failing(404)).departures(EVA, NOON, at(13))

    def test_explains_rejected_keys(self):
        with self.assertRaisesRegex(ApiError, "Schlüssel"):
            OpenBoardsApi("id", "key", failing(401)).departures(EVA, NOON, at(13))


class ConfigTest(unittest.TestCase):
    def test_reads_env_file_and_lets_environment_win(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / ".env"
            path.write_text("DB_CLIENT_ID=abc\nDB_API_KEY=def\n", encoding="utf-8")
            config = load_config(path, {"DB_API_KEY": "xyz"})
        self.assertEqual((config.client_id, config.api_key), ("abc", "xyz"))
        self.assertEqual(config.station_eva, "8000086")


if __name__ == "__main__":
    unittest.main()
