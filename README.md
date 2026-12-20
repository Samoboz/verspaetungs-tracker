# Verspätungs-Tracker

Sammelt die Abfahrten eines Bahnhofs über die OpenBoards API der Deutschen Bahn und zeigt, welche Linien zu welcher Uhrzeit unzuverlässig sind.

Benötigt Python 3.11 oder neuer, keine weiteren Pakete.

## Ausprobieren mit Demodaten

```
python -m tracker serve --demo
```

Danach http://localhost:4190 öffnen. Die Zahlen sind erfunden und liegen getrennt von den echten Daten in `data/demo.db`.

## Echte Daten sammeln

1. Auf https://developers.deutschebahn.com registrieren, eine Anwendung anlegen und das Produkt OpenBoards (Plan „Free“) abonnieren.
2. `.env.example` nach `.env` kopieren und Client-ID und API-Key eintragen.
3. In einem Terminal sammeln lassen:

```
python -m tracker watch
```

4. In einem zweiten Terminal die Seite starten:

```
python -m tracker serve
```

Der Bahnhof lässt sich in `.env` über `STATION_EVA` und `STATION_NAME` ändern (Standard: Duisburg Hbf).

Nach einer Pause holt der Tracker die verpasste Zeit beim nächsten Start nach, höchstens 7 Tage.

## Tests

```
python -m unittest
```

Auf GitHub laufen die Tests bei jedem Push und Pull Request automatisch mit Python 3.11, 3.13 und 3.14 (`.github/workflows/tests.yml`).

## Aufbau

| Datei | Aufgabe |
|---|---|
| `tracker/db_api.py` | Abfragen bei der Bahn |
| `tracker/parser.py` | Antwort der Bahn lesen |
| `tracker/store.py` | SQLite-Datenbank |
| `tracker/collector.py` | ein Sammeldurchlauf |
| `tracker/stats.py` | Auswertung |
| `tracker/web.py` | Webserver |
| `static/` | Webseite |

## Regeln der Auswertung

- Pünktlich ist eine Abfahrt mit weniger als 6 Minuten Verspätung.
- Ausfälle werden getrennt gezählt und gehen nicht in den Durchschnitt ein.
- Eine Abfahrt zählt nur, wenn höchstens 10 Minuten vor der erwarteten Zeit oder danach noch abgefragt wurde. Sonst wäre eine verpasste Verspätung fälschlich pünktlich.

## Geplant

- Deployment auf AWS (Lambda mit Zeitplan, Datenbank, S3 und CloudFront)

Datenquelle: Deutsche Bahn, OpenBoards API. Laut Produktseite gelten die [Nutzungsbedingungen der Web-Bahnhofstafel](http://www.bahnhof.de/bahnhof-de/nutzungsbedingungen_wbt.html). Vor einer Veröffentlichung der Daten prüfen.
