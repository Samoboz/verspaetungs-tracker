from dataclasses import dataclass
from datetime import datetime


@dataclass(frozen=True)
class Departure:
    stop_id: str
    line: str
    destination: str
    planned: datetime
    changed: datetime | None
    platform: str
    cancelled: bool


def parse_time(value):
    return datetime.fromisoformat(value).astimezone().replace(tzinfo=None)


def line_name(transport):
    category = transport.get("category", "")
    line = (transport.get("line") or {}).get("name")
    if not line:
        return f"{category} {transport.get('journeyNumber', '')}".strip()
    if line.isdigit():
        return f"{category} {line}".strip()
    return line


def stop_names(board):
    return {
        stop["evaNumber"]: stop["localizedNames"][0]["name"]
        for stop in board.get("stopPlaces", [])
        if stop.get("localizedNames")
    }


def parse_board(board):
    names = stop_names(board)
    departures = []
    for entry in board.get("departures", []):
        journey = entry["journeyInfo"]
        destination = journey.get("differingDestination") or journey["destination"]
        platform = entry.get("platform") or entry.get("platformSchedule") or {}
        forecast = entry.get("timeType") != "SCHEDULE"
        departures.append(
            Departure(
                stop_id=f"{entry['journeyId']}/{entry['departureId']}",
                line=line_name(entry["transport"]),
                destination=names.get(destination["evaNumber"], destination["evaNumber"]),
                planned=parse_time(entry["timeSchedule"]),
                changed=parse_time(entry["time"]) if forecast else None,
                platform=platform.get("name", ""),
                cancelled=bool(entry.get("cancelled") or journey.get("journeyCancelled")),
            )
        )
    return departures
