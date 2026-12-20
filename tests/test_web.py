import json
import tempfile
import threading
import unittest
import urllib.error
import urllib.request
from pathlib import Path

from tracker.collector import collect
from tracker.store import Store
from tracker.web import create_server

from .helpers import EVA, NOON, FakeApi, at, entry


class WebTest(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        store = Store(Path(folder.name) / "test.db")
        api = FakeApi(entry(1, at(10), at(10, 12)), entry(2, at(10, 10), cancelled=True))
        collect(api, store, EVA, at(10, 15))
        server = create_server(store, EVA, "Duisburg Hbf", False, 0, clock=lambda: NOON)
        threading.Thread(target=server.serve_forever, daemon=True).start()
        self.addCleanup(server.server_close)
        self.addCleanup(server.shutdown)
        self.url = f"http://127.0.0.1:{server.server_address[1]}"

    def get(self, path):
        with urllib.request.urlopen(self.url + path, timeout=5) as response:
            return response.read().decode("utf-8")

    def test_returns_statistics(self):
        stats = json.loads(self.get("/api/stats"))
        self.assertEqual(stats["station"], "Duisburg Hbf")
        self.assertFalse(stats["demo"])
        self.assertEqual(stats["total"]["count"], 2)
        self.assertEqual(stats["total"]["cancelled"], 1)

    def test_delivers_the_page(self):
        self.assertIn("Verspätungs-Tracker", self.get("/"))

    def test_does_not_deliver_other_files(self):
        with self.assertRaises(urllib.error.HTTPError) as context:
            self.get("/../.env")
        self.assertEqual(context.exception.code, 404)
        context.exception.close()


if __name__ == "__main__":
    unittest.main()
