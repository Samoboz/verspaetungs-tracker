import argparse
import sys
import time
from datetime import datetime

from .collector import collect
from .config import database_path, load_config
from .db_api import ApiError, OpenBoardsApi
from .demo import fill_demo
from .store import Store
from .web import create_server

INTERVAL_SECONDS = 300


def run_collector(config, repeat):
    api = OpenBoardsApi(config.client_id, config.api_key)
    store = Store(database_path(demo=False))
    while True:
        now = datetime.now()
        try:
            count, truncated = collect(api, store, config.station_eva, now)
            print(f"{now:%d.%m. %H:%M}  {count} Abfahrten abgefragt", flush=True)
            if truncated:
                print(f"Achtung, Liste gekürzt für: {', '.join(truncated)}", flush=True)
        except Exception as error:
            if not repeat:
                raise
            print(f"{now:%d.%m. %H:%M}  Fehler: {error}", flush=True)
        if not repeat:
            return
        time.sleep(INTERVAL_SECONDS)


def serve(config, demo, port):
    path = database_path(demo)
    if demo:
        path.unlink(missing_ok=True)
    store = Store(path)
    if demo:
        fill_demo(store, config.station_eva, datetime.now())
    server = create_server(store, config.station_eva, config.station_name, demo, port)
    print(f"Läuft auf http://localhost:{port}", flush=True)
    server.serve_forever()


def main():
    parser = argparse.ArgumentParser(prog="tracker", description="Verspätungs-Tracker")
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("collect", help="einmal Daten bei der Bahn abfragen")
    commands.add_parser("watch", help="alle 5 Minuten Daten abfragen")
    web = commands.add_parser("serve", help="Webseite starten")
    web.add_argument("--demo", action="store_true", help="erfundene Beispieldaten anzeigen")
    web.add_argument("--port", type=int, default=4190)
    arguments = parser.parse_args()
    config = load_config()
    try:
        if arguments.command == "serve":
            serve(config, arguments.demo, arguments.port)
        else:
            run_collector(config, repeat=arguments.command == "watch")
    except ApiError as error:
        sys.exit(str(error))
    except KeyboardInterrupt:
        pass


if __name__ == "__main__":
    main()
