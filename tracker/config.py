import os
from dataclasses import dataclass
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = ROOT / "data"
STATIC_DIR = ROOT / "static"


@dataclass(frozen=True)
class Config:
    client_id: str
    api_key: str
    station_eva: str
    station_name: str


def read_env_file(path):
    values = {}
    if not path.exists():
        return values
    for line in path.read_text(encoding="utf-8-sig").splitlines():
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, value = line.split("=", 1)
        values[key.strip()] = value.strip().strip('"')
    return values


def load_config(env_path=ROOT / ".env", environ=os.environ):
    values = read_env_file(env_path)
    values.update({key: value for key, value in environ.items() if value})
    return Config(
        client_id=values.get("DB_CLIENT_ID", ""),
        api_key=values.get("DB_API_KEY", ""),
        station_eva=values.get("STATION_EVA") or "8000086",
        station_name=values.get("STATION_NAME") or "Duisburg Hbf",
    )


def database_path(demo):
    return DATA_DIR / ("demo.db" if demo else "tracker.db")
