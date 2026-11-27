"""Build the Mór local bus GTFS archive using only the Python standard library."""

import csv
import io
import json
from datetime import date, timedelta
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo

ROOT = Path(__file__).resolve().parent
SITE = "https://helyi.morikozlekedes.hu"
PROJECT = "https://github.com/matepazy/mor-gtfs"
# MenetrendGO variant: the railway station that the local stops "Vasútállomás" belong to, as MÁVPlusz names it.
MENETRENDGO_STATIONS = {"1:005503731": ("Mór", "47.369167", "18.189167")}
WEEKDAYS = "monday tuesday wednesday thursday friday saturday sunday".split()
ROUTES = {
    "1": ("169849", "FFFFFF"),
    "1A": ("FF2D2D", "000000"),
    "2": ("155D99", "FFFFFF"),
    "3": ("E2B500", "000000"),
}
BASE_SERVICE = {
    "daily": (1, 1, 1, 1, 1, 1, 1),
    "workday": (1, 1, 1, 1, 1, 0, 0),
    "weekend": (0, 0, 0, 0, 0, 1, 1),
    "school": (1, 1, 1, 1, 1, 0, 0),
    "non_school": (0, 0, 0, 0, 0, 1, 1),
}


def csv_bytes(header, rows):
    buf = io.StringIO(newline="")
    writer = csv.writer(buf, lineterminator="\r\n")
    writer.writerow(header)
    writer.writerows(rows)
    return buf.getvalue().encode("utf-8")


def gtfs_date(day):
    return day.strftime("%Y%m%d")


def service_calendar(config):
    start, end = (date.fromisoformat(config[key]) for key in ("start", "end"))
    terms = [tuple(map(date.fromisoformat, term)) for term in config["school_terms"]]
    work_saturdays = set(map(date.fromisoformat, config["workday_overrides"]))
    rest_days = {
        date.fromisoformat(day)
        for key in ("rest_day_overrides", "public_holidays")
        for day in config[key]
    }
    school_additions = set(map(date.fromisoformat, config["school_day_overrides"]))
    school_removals = set(map(date.fromisoformat, config["school_closure_overrides"]))
    if start > end or work_saturdays & rest_days or school_additions & school_removals:
        raise ValueError("Conflicting service calendar dates")

    calendar = [
        (service, *week, gtfs_date(start), gtfs_date(end))
        for service, week in BASE_SERVICE.items()
    ]
    exceptions = []
    for offset in range((end - start).days + 1):
        day = start + timedelta(days=offset)
        weekday = day.weekday()
        workday = day in work_saturdays or (weekday < 5 and day not in rest_days)
        in_term = any(first <= day <= last for first, last in terms)
        school = (workday and in_term and day not in school_removals) or day in school_additions
        active = {
            "daily": True,
            "workday": workday,
            "weekend": not workday,
            "school": school,
            "non_school": not school,
        }
        for service, week in BASE_SERVICE.items():
            if active[service] != week[weekday]:
                exceptions.append((service, gtfs_date(day), 1 if active[service] else 2))

    return calendar, exceptions


def trip_tables(patterns, stops):
    trips = []
    stop_times = []
    trip_ids = set()
    used_stops = set()
    for pattern_id, pattern in patterns.items():
        route, direction = pattern["route"], pattern["direction"]
        stop_ids = pattern["stops"].split()
        offsets = pattern["minutes"]
        if len(stop_ids) != len(offsets) or len(offsets) < 2:
            raise ValueError(f"Missing stops or offsets in {pattern_id}")
        if offsets[0] != 0 or any(a >= b for a, b in zip(offsets, offsets[1:])):
            raise ValueError(f"Invalid timing offsets in {pattern_id}")
        if route not in ROUTES or direction not in (0, 1) or set(stop_ids) - stops.keys():
            raise ValueError(f"Invalid route, direction or stop ID in {pattern_id}")
        used_stops.update(stop_ids)

        for departure in pattern["departures"]:
            clock, service = departure.split()
            hour, minute = map(int, clock.split(":"))
            trip_id = f"{route}_{direction}_{clock.replace(':', '')}_{service}"
            if trip_id in trip_ids or service not in BASE_SERVICE or not (0 <= hour < 24 and 0 <= minute < 60):
                raise ValueError(f"Invalid or duplicate departure {departure} in {pattern_id}")
            trip_ids.add(trip_id)
            trips.append((route, service, trip_id, stops[stop_ids[-1]]["stop_name"], direction))
            for sequence, (stop_id, offset) in enumerate(zip(stop_ids, offsets), 1):
                stop_hour, stop_minute = divmod(hour * 60 + minute + offset, 60)
                time = f"{stop_hour:02}:{stop_minute:02}:00"
                pickup_type = int(sequence == len(stop_ids))
                drop_off_type = int(sequence == 1)
                stop_times.append((trip_id, time, time, stop_id, sequence, pickup_type, drop_off_type))
    boarding_points = {stop_id for stop_id, stop in stops.items() if stop["location_type"] != "1"}
    if used_stops != boarding_points:
        raise ValueError("The timetable stop IDs must match the boarding points in stops.csv")
    return trips, stop_times


def menetrendgo_stops(stop_rows, trips, stop_times):
    """Rename the feed to MÁVPlusz stop identity: shared stops take the MÁVPlusz ID and name, local-only stops get the
    "Mór, " town prefix, and the railway-station stops become platforms of the MÁVPlusz station."""
    with (ROOT / "menetrendgo_stops.csv").open(encoding="utf-8", newline="") as source:
        mapping = {row["stop_id"]: row for row in csv.DictReader(source)}
    if mapping.keys() != {row["stop_id"] for row in stop_rows}:
        raise ValueError("menetrendgo_stops.csv must list every stop in stops.csv")
    ids = {old: row["menetrendgo_stop_id"] for old, row in mapping.items()}
    if len(set(ids.values())) != len(ids) or set(ids.values()) & MENETRENDGO_STATIONS.keys():
        raise ValueError("Duplicate MenetrendGO stop IDs")
    renamed = [
        {**row, "stop_id": ids[row["stop_id"]], "stop_name": mapping[row["stop_id"]]["menetrendgo_stop_name"],
         "parent_station": mapping[row["stop_id"]]["menetrendgo_parent_station"] or ids.get(row["parent_station"], "")}
        for row in stop_rows
    ]
    renamed += [
        {"stop_id": stop_id, "stop_name": name, "stop_lat": lat, "stop_lon": lon, "platform_code": "",
         "parent_station": "", "location_type": "1"}
        for stop_id, (name, lat, lon) in MENETRENDGO_STATIONS.items()
    ]
    known = {row["stop_id"] for row in renamed}
    if any(row["parent_station"] and row["parent_station"] not in known for row in renamed):
        raise ValueError("Unknown MenetrendGO parent station")
    # Trip IDs get the feed's namespace, and headsigns follow the renamed terminus (without the town).
    last_stop = {trip: stop for trip, _, _, stop, *_ in stop_times}
    names = {row["stop_id"]: (lambda n: n[:1].upper() + n[1:])(row["menetrendgo_stop_name"].removeprefix("Mór, ")) for row in mapping.values()}
    trips = [(route, service, f"mor:{trip}", names[last_stop[trip]], direction) for route, service, trip, _, direction in trips]
    stop_times = [(f"mor:{trip}", arrival, departure, ids[stop], *rest) for trip, arrival, departure, stop, *rest in stop_times]
    return renamed, trips, stop_times


def build_feed(variant=""):
    data = json.loads((ROOT / "timetable.json").read_text(encoding="utf-8"))
    with (ROOT / "stops.csv").open(encoding="utf-8", newline="") as source:
        stop_rows = list(csv.DictReader(source))
    stops = {row["stop_id"]: row for row in stop_rows}
    if len(stops) != len(stop_rows):
        raise ValueError("Duplicate stop IDs in stops.csv")

    trips, stop_times = trip_tables(data["patterns"], stops)
    if variant == "menetrendgo":
        stop_rows, trips, stop_times = menetrendgo_stops(stop_rows, trips, stop_times)
    calendar, exceptions = service_calendar(data["calendar"])
    stop_fields = ("stop_id", "stop_name", "stop_lat", "stop_lon", "platform_code", "parent_station", "location_type")
    tables = {
        "agency.txt": (
            ("agency_id", "agency_name", "agency_url", "agency_timezone", "agency_lang", "agency_phone"),
            [("mor", "M-Bussal Kft.", SITE, "Europe/Budapest", "hu", "+36 70 459 9378")],
        ),
        "stops.txt": (stop_fields, ([row[field] for field in stop_fields] for row in stop_rows)),
        "routes.txt": (
            ("route_id", "agency_id", "route_short_name", "route_type", "route_url", "route_color", "route_text_color"),
            [(route, "mor", route, 3, f"{SITE}/{route}-menetrend.html", *colors) for route, colors in ROUTES.items()],
        ),
        "trips.txt": (("route_id", "service_id", "trip_id", "trip_headsign", "direction_id"), trips),
        "stop_times.txt": (
            ("trip_id", "arrival_time", "departure_time", "stop_id", "stop_sequence", "pickup_type", "drop_off_type"),
            stop_times,
        ),
        "calendar.txt": (("service_id", *WEEKDAYS, "start_date", "end_date"), calendar),
        "calendar_dates.txt": (("service_id", "date", "exception_type"), exceptions),
        "feed_info.txt": (
            ("feed_publisher_name", "feed_publisher_url", "feed_lang", "feed_start_date", "feed_end_date", "feed_version", "feed_contact_url"),
            [("mor-gtfs", PROJECT, "hu", calendar[0][-2], calendar[0][-1], "20261127", f"{PROJECT}/issues")],
        ),
        "attributions.txt": (
            ("attribution_id", "organization_name", "is_authority", "attribution_url"),
            [("osm", "© OpenStreetMap contributors", 0, "https://www.openstreetmap.org/copyright")],
        ),
        "licenses.txt": (("licensed_table_name", "license_spdx_id"), [("stops", "ODbL-1.0")]),
    }
    output = ROOT / ("mor-gtfs.zip" if not variant else f"mor-gtfs-{variant}.zip")
    with ZipFile(output, "w") as archive:
        for filename, (header, rows) in tables.items():
            archive.writestr(ZipInfo(filename), csv_bytes(header, rows), compress_type=ZIP_DEFLATED)
    print(f"{output.name}: {len(ROUTES)} routes, {len(stop_rows)} stops, {len(trips)} trips, {len(stop_times)} stop times")


if __name__ == "__main__":
    build_feed()
    build_feed("menetrendgo")
