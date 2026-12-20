from datetime import datetime

EVA = "8000086"
NOON = datetime(2026, 12, 19, 12, 0)


def at(hour, minute=0):
    return NOON.replace(hour=hour, minute=minute)


def stamp(moment):
    return moment.astimezone().isoformat()


def entry(number, planned, actual=None, **extra):
    return {
        "journeyId": f"journey-{number}",
        "departureId": f"departure-{number}",
        "timeSchedule": stamp(planned),
        "time": stamp(actual or planned),
        "timeType": "PREVIEW" if actual else "SCHEDULE",
        "journeyInfo": {"destination": {"evaNumber": "8000001"}},
        "transport": {"category": "RE", "journeyNumber": number, "line": {"name": "RE5"}},
        **extra,
    }


def board(*entries, truncated=()):
    return {
        "departures": list(entries),
        "stopPlaces": [{"evaNumber": "8000001", "localizedNames": [{"language": "de", "name": "Wesel"}]}],
        "meta": {"truncatedTransportTypes": list(truncated)},
    }


class FakeApi:
    def __init__(self, *entries, truncated=()):
        self.response = board(*entries, truncated=truncated)
        self.windows = []

    def departures(self, eva, start, end):
        self.windows.append((start, end))
        return self.response
