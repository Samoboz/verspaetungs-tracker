import json
from datetime import datetime
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

from .config import STATIC_DIR
from .stats import build_stats

FILES = {
    "/": ("index.html", "text/html; charset=utf-8"),
    "/app.js": ("app.js", "text/javascript; charset=utf-8"),
    "/style.css": ("style.css", "text/css; charset=utf-8"),
}


def create_server(store, eva, station_name, demo, port, clock=datetime.now):
    class Handler(BaseHTTPRequestHandler):
        def do_GET(self):
            path = self.path.split("?")[0]
            if path == "/api/stats":
                stats = build_stats(store.departures(eva), clock())
                body = json.dumps({"station": station_name, "demo": demo, **stats})
                self.reply(200, "application/json; charset=utf-8", body.encode("utf-8"))
            elif path in FILES:
                name, content_type = FILES[path]
                self.reply(200, content_type, (STATIC_DIR / name).read_bytes())
            else:
                self.reply(404, "text/plain; charset=utf-8", b"Nicht gefunden")

        def reply(self, status, content_type, body):
            self.send_response(status)
            self.send_header("Content-Type", content_type)
            self.send_header("Content-Length", str(len(body)))
            self.send_header("Cache-Control", "no-store")
            self.end_headers()
            self.wfile.write(body)

        def log_message(self, format, *args):
            pass

    return ThreadingHTTPServer(("127.0.0.1", port), Handler)
