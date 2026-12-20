from datetime import timedelta

from .parser import parse_board

WINDOW = timedelta(minutes=60)
LOOKBACK = timedelta(hours=2)
MAX_BACKFILL = timedelta(days=7)


def windows(now, last_checked):
    start = now - LOOKBACK
    if last_checked:
        start = max(now - MAX_BACKFILL, min(start, last_checked - LOOKBACK))
    end = now + WINDOW
    while start < end:
        yield start, min(start + WINDOW, end)
        start += WINDOW


def collect(api, store, eva, now):
    departures = {}
    truncated = set()
    for start, end in windows(now, store.last_checked(eva)):
        board = api.departures(eva, start, end)
        truncated.update((board.get("meta") or {}).get("truncatedTransportTypes") or [])
        departures.update({d.stop_id: d for d in parse_board(board)})
    store.save(eva, departures.values(), now)
    return len(departures), sorted(truncated)
