"""Fixed 2025 nighttime thermal persistence analysis. See PROTOCOL.md."""

import csv
import hashlib
import json
import math
from collections import defaultdict
from dataclasses import dataclass
from datetime import date
from math import floor
from pathlib import Path

ROOT = Path(__file__).resolve().parent
DATA = ROOT / "data"
OUT = ROOT / "outputs"
COUNTRIES = ("Algeria", "Tunisia", "Italy", "Romania")
HASHES = json.loads((ROOT / "sources.json").read_text(encoding="utf-8"))


@dataclass(frozen=True, order=True)
class Point:
    lat: float
    lon: float
    day: date


def km(a, b):
    lat1, lat2 = map(math.radians, (a.lat, b.lat))
    h = (
        math.sin((lat2 - lat1) / 2) ** 2
        + math.cos(lat1)
        * math.cos(lat2)
        * math.sin(math.radians(a.lon - b.lon) / 2) ** 2
    )
    return 12742 * math.asin(math.sqrt(min(1, h)))


def checked_rows(name, digest):
    path = DATA / name
    if hashlib.sha256(path.read_bytes()).hexdigest() != digest:
        raise ValueError(f"Source changed: {name}")
    with path.open(encoding="utf-8-sig", newline="") as f:
        yield from csv.DictReader(f)


def point(row):
    lat, lon = float(row["latitude"]), float(row["longitude"])
    if not (-90 <= lat <= 90 and -180 <= lon <= 180):
        raise ValueError("Invalid coordinates")
    return Point(lat, lon, date.fromisoformat(row.get("acq_date", "2025-01-01")))


def inventory():
    rows = list(checked_rows("gfmr_2025_region.csv", HASHES["gfmr_2025_region.csv"]))
    refs = {r["id"]: (point(r), r["country"]) for r in rows}
    if not rows or len(refs) != len(rows) or any(r["year"] != "2025" for r in rows):
        raise ValueError("Expected distinct 2025 reference rows")
    return refs


def observations(country, sensor):
    name = f"viirs-{sensor}_2025_{country}.csv"
    platform = {"jpss1": "N20", "snpp": "N"}[sensor]
    for row in checked_rows(name, HASHES[name]):
        if (row["satellite"], row["version"], row["instrument"]) != (
            platform,
            "2",
            "VIIRS",
        ):
            raise ValueError("Unexpected product")
        if row["daynight"] not in ("D", "N") or row["confidence"] not in (
            "h",
            "n",
            "l",
        ):
            raise ValueError(f"Unknown observation codes in {name}")
        if row["daynight"] != "N" or row["confidence"] not in ("h", "n"):
            continue
        if not row.get("acq_date"):
            raise ValueError(f"Missing observation date in {name}")
        p = point(row)
        if p.day.year == 2025 and 31 <= p.lat <= 48 and -24 <= p.lon <= 39:
            yield p, row["type"]


def bucket(p):
    return floor(p.lat * 50), floor(p.lon * 50)


class SpatialIndex:
    """In this 31–48°N domain 0.02 degrees exceeds 1 km on both axes."""

    def __init__(self, rows):
        self.bins = defaultdict(list)
        for p, tag in rows:
            if not (31 <= p.lat <= 48 and -24 <= p.lon <= 39):
                raise ValueError("Outside analysis region")
            self.bins[bucket(p)].append((p, tag))

    def near(self, p):
        y, x = bucket(p)
        for j in range(y - 1, y + 2):
            for i in range(x - 1, x + 2):
                for q, tag in self.bins.get((j, i), ()):
                    if (
                        abs(p.lat - q.lat) < 0.01
                        and abs(p.lon - q.lon) < 0.014
                        and km(p, q) <= 1
                    ):
                        yield q, tag


def discover(rows):
    early = [(p, tag) for p, tag in rows if p.day.month <= 6]
    index = SpatialIndex(early)
    ranked = []
    for p in sorted({p for p, _ in early}):
        days = {q.day for q, _ in index.near(p)}
        if len(days) >= 3:
            ranked.append((p, len(days), len({d.month for d in days})))
    return sorted(ranked, key=lambda r: (-r[1], -r[2], r[0]))


def select(ranked, minimum, months):
    kept = []
    for p, n, m in ranked:
        if (
            n >= minimum
            and m >= months
            and all(abs(p.lat - q.lat) > 0.02 or km(p, q) > 2 for q, _, _ in kept)
        ):
            kept.append((p, n, m))
    return kept
