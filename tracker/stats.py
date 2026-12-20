from datetime import timedelta

LATE_FROM_MINUTES = 6
OBSERVATION_GAP = timedelta(minutes=10)


def delay_minutes(departure):
    if departure["changed"] is None:
        return 0
    return max(0, int((departure["changed"] - departure["planned"]).total_seconds() // 60))


def is_final(departure, now):
    expected = departure["changed"] or departure["planned"]
    checked_at = departure["checked_at"]
    return expected <= now and checked_at is not None and checked_at >= expected - OBSERVATION_GAP


def summarize(departures):
    running = [d for d in departures if not d["cancelled"]]
    delays = [delay_minutes(d) for d in running]
    punctual = sum(1 for delay in delays if delay < LATE_FROM_MINUTES)
    return {
        "count": len(departures),
        "cancelled": len(departures) - len(running),
        "average_delay": round(sum(delays) / len(delays), 1) if delays else None,
        "punctual_percent": round(100 * punctual / len(delays), 1) if delays else None,
    }


def group_by(departures, key):
    groups = {}
    for departure in departures:
        groups.setdefault(key(departure), []).append(departure)
    return groups


def build_stats(departures, now):
    final = [d for d in departures if is_final(d, now)]
    lines = [
        {"line": line, **summarize(group)}
        for line, group in group_by(final, lambda d: d["line"]).items()
    ]
    lines.sort(key=lambda row: (-(row["average_delay"] or 0), -row["cancelled"], row["line"]))
    hours = [
        {"hour": hour, **summarize(group)}
        for hour, group in sorted(group_by(final, lambda d: d["planned"].hour).items())
    ]
    troubled = [d for d in final if d["cancelled"] or delay_minutes(d) >= LATE_FROM_MINUTES]
    troubled.sort(key=lambda d: d["planned"], reverse=True)
    latest = [
        {
            "planned": d["planned"].isoformat(),
            "line": d["line"],
            "destination": d["destination"],
            "delay": delay_minutes(d),
            "cancelled": d["cancelled"],
        }
        for d in troubled[:15]
    ]
    return {
        "total": summarize(final),
        "first": final[0]["planned"].isoformat() if final else None,
        "last": final[-1]["planned"].isoformat() if final else None,
        "lines": lines,
        "hours": hours,
        "latest": latest,
    }
