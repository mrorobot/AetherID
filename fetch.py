"""Acquire public data only on explicit request. Preserve mismatched local inputs."""

import csv
import hashlib
import shutil
import subprocess
from pathlib import Path
from tempfile import TemporaryDirectory

from analysis import DATA, HASHES

NASA = "https://firms.modaps.eosdis.nasa.gov/data/country/"
WORKBOOK = "https://thedocs.worldbank.org/en/doc/b34e0c054bb3fe3695e70154c28eef3f-0400072026/related/Flare-Volume-Estimates-by-individual-Flare-Location-2012-2025.xlsx"


def verify(path):
    if hashlib.sha256(path.read_bytes()).hexdigest() != HASHES[path.name]:
        raise ValueError(
            f"Unexpected bytes in {path.name}. Check source version and local file."
        )


def fetch(name, url):
    target = DATA / name
    if not target.exists():
        if not shutil.which("curl"):
            raise RuntimeError(
                "Install curl or follow the manual download instructions in DATA.md"
            )
        with TemporaryDirectory(dir=DATA) as stage:
            dest = Path(stage) / name
            subprocess.run(
                [
                    "curl",
                    "--disable",
                    "--fail",
                    "--location",
                    "--silent",
                    "--show-error",
                    "--proto",
                    "=https",
                    "--retry",
                    "2",
                    "--max-time",
                    "180",
                    "--output",
                    str(dest),
                    url,
                ],
                check=True,
            )
            verify(dest)
            dest.replace(target)
    verify(target)
    print("Verified", name)
    return target


def extract(path):
    import openpyxl

    if hashlib.sha256(path.read_bytes()).hexdigest() != HASHES["gfmr.xlsx"]:
        raise ValueError(
            "Workbook changed. Review columns, years and scope before reusing."
        )
    book = openpyxl.load_workbook(path, read_only=True, data_only=True)
    rows = book["Dashboard_file"].iter_rows(values_only=True, max_col=7)
    if next(rows) != ("id", "lat", "lon", "Country", "BCM", "MMSCFD", "Year"):
        raise ValueError("Unexpected schema")
    refs = {}
    total = 0
    for uid, lat, lon, country, bcm, _, year in rows:
        if year != 2025 or not bcm or bcm <= 0:
            continue
        total += 1
        if not (-24 <= lon <= 39 and 31 <= lat <= 70):
            continue
        if uid in refs:
            raise ValueError(f"Duplicate reference ID {uid}")
        refs[uid] = (uid, lat, lon, country, year)
    book.close()
    if not refs:
        raise ValueError("Empty inventory")
    print(f"Positive 2025 rows worldwide: {total}. Inside map extent: {len(refs)}.")
    with (DATA / "gfmr_2025_region.csv").open(
        "w", newline="", encoding="utf-8"
    ) as file:
        writer = csv.writer(file, lineterminator="\n")
        writer.writerow(["id", "latitude", "longitude", "country", "year"])
        writer.writerows(refs[k] for k in sorted(refs))


def main():
    DATA.mkdir(exist_ok=True)
    for name in HASHES:
        if name.startswith("viirs-"):
            fetch(name, NASA + name)
    region = DATA / "gfmr_2025_region.csv"
    if not region.exists():
        extract(fetch("gfmr.xlsx", WORKBOOK))
    verify(region)
    print("Verified", region.name)


if __name__ == "__main__":
    main()
