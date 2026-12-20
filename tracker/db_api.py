import json
import urllib.error
import urllib.request

URL = "https://apis.deutschebahn.com/db-api-marketplace/apis/open-boards/v1/departures"


class ApiError(Exception):
    pass


class OpenBoardsApi:
    def __init__(self, client_id, api_key, opener=urllib.request.urlopen):
        if not client_id or not api_key:
            raise ApiError("DB_CLIENT_ID und DB_API_KEY fehlen. Trage sie in die Datei .env ein.")
        self.headers = {
            "DB-Client-Id": client_id,
            "DB-Api-Key": api_key,
            "Content-Type": "application/json",
            "Accept": "application/json",
        }
        self.opener = opener

    def departures(self, eva, start, end):
        body = {
            "stopPlaceOrStation": {"evaNumbers": [eva]},
            "timeWindow": {
                "timeStart": start.astimezone().isoformat(timespec="seconds"),
                "timeEnd": end.astimezone().isoformat(timespec="seconds"),
            },
            "maxEntriesPerTransportType": 50,
            "maxViaStops": 0,
            "languages": ["deu"],
        }
        request = urllib.request.Request(
            URL, data=json.dumps(body).encode("utf-8"), headers=self.headers, method="POST"
        )
        try:
            with self.opener(request, timeout=20) as response:
                return json.load(response)
        except urllib.error.HTTPError as error:
            error.close()
            if error.code in (401, 403):
                raise ApiError(
                    f"Zugriff abgelehnt ({error.code}). Stimmen die Schlüssel und ist OpenBoards abonniert?"
                ) from error
            if error.code == 404:
                raise ApiError(f"Kein Bahnhof mit der Nummer {eva} gefunden.") from error
            raise ApiError(f"Die Bahn-API antwortet mit Fehler {error.code}.") from error
        except (urllib.error.URLError, TimeoutError) as error:
            raise ApiError(f"Die Bahn-API ist nicht erreichbar: {error}") from error
