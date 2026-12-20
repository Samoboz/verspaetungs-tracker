import random
from datetime import timedelta

from .parser import Departure

LINES = [
    ("RE 1", "Aachen Hbf", 7),
    ("RE 5", "Koblenz Hbf", 9),
    ("RE 11", "Kassel-Wilhelmshöhe", 6),
    ("RB 33", "Aachen Hbf", 3),
    ("RB 35", "Gelsenkirchen Hbf", 2),
    ("S 1", "Dortmund Hbf", 2),
    ("ICE 10", "Berlin Hbf", 8),
]


def fill_demo(store, eva, now, days=7, seed=1):
    generator = random.Random(seed)
    start = (now - timedelta(days=days)).replace(minute=0, second=0, microsecond=0)
    departures = []
    moment = start
    while moment < now:
        if 5 <= moment.hour <= 23:
            rush = 1.8 if moment.hour in (7, 8, 16, 17, 18) else 1.0
            for index, (line, destination, typical) in enumerate(LINES):
                planned = moment + timedelta(minutes=index * 8 + 2)
                if planned >= now:
                    continue
                stop_id = f"demo-{planned:%y%m%d%H%M}-{index}"
                delay = max(0, int(generator.gauss(typical * rush * 0.6, typical * 0.8)))
                departures.append(
                    Departure(
                        stop_id,
                        line,
                        destination,
                        planned,
                        planned + timedelta(minutes=delay),
                        str(index + 1),
                        generator.random() < 0.02,
                    )
                )
        moment += timedelta(hours=1)
    store.save(eva, departures, now)
    return len(departures)
