"""Second implementation for checking exported counts, without the spatial index."""

import csv
from math import cos, radians, sin
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def read(path):
    with (ROOT / path).open(encoding="utf-8-sig", newline="") as stream:
        return list(csv.DictReader(stream))


def xyz(row):
    lat, lon = (radians(float(row[k])) for k in ("latitude", "longitude"))
    return cos(lat) * cos(lon), cos(lat) * sin(lon), sin(lat)


def nearby(a, b, radius):
    return sum((x - y) ** 2 for x, y in zip(a, b)) <= (2 * sin(radius / 12742)) ** 2


def check(ok, message):
    if not ok:
        raise ValueError(message)


def audit():
    sites = read("outputs/sites.csv")
    refs = read("data/gfmr_2025_region.csv")
    check(len(sites) == 269 and len(refs) == 587, "Unexpected study size")
    check(len({s["site"] for s in sites}) == len(sites), "Duplicate site IDs")
    for feed in ("Algeria", "Italy", "Tunisia", "Romania"):
        group = [s for s in sites if s["feed"] == feed]
        for j, s in enumerate(group):
            p = xyz(s)
            check(
                all(not nearby(p, xyz(t), 2) for t in group[:j]), "Overlapping centers"
            )
            linked = {r["id"] for r in refs if nearby(p, xyz(r), 1)}
            check(
                linked == set(s["ids_1km"].split()), s["site"] + " inventory mismatch"
            )
        for sensor, code in (("jpss1", "n20"), ("snpp", "npp")):
            rows = read(f"data/viirs-{sensor}_2025_{feed}.csv")
            pixels = [
                (*xyz(r), r["acq_date"])
                for r in rows
                if r["daynight"] == "N"
                and r["confidence"] in {"h", "n"}
                and r["acq_date"].startswith("2025-")
                and 31 <= float(r["latitude"]) <= 48
                and -24 <= float(r["longitude"]) <= 39
            ]
            limit = (2 * sin(1 / 12742)) ** 2
            for site in group:
                a, b, c = xyz(site)
                dates = {
                    d
                    for x, y, z, d in pixels
                    if (a - x) ** 2 + (b - y) ** 2 + (c - z) ** 2 <= limit
                }
                monthly = [sum(int(d[5:7]) == m for d in dates) for m in range(1, 13)]
                check(
                    monthly == list(map(int, site[code + "_monthly"].split())),
                    site["site"] + " date mismatch",
                )
                for half, bins in (("h1", monthly[:6]), ("h2", monthly[6:])):
                    flag = int(sum(bins) >= 24 and sum(v > 0 for v in bins) >= 4)
                    check(
                        flag == int(site[f"{code}_{half}_pass"]),
                        site["site"] + " persistence mismatch",
                    )
    print(
        "Verified monthly counts on both platforms, persistence flags, separation and inventory IDs at all 269 centers."
    )


if __name__ == "__main__":
    audit()
