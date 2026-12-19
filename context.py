"""Post hoc proximity review at seven GEM cement facility coordinates."""

import csv
import json
from datetime import date

from analysis import OUT, ROOT, Point, km, observations, point
from run import evaluate, split, write


def review():
    plants = json.loads((ROOT / "facilities.json").read_text(encoding="utf-8"))
    with (OUT / "sites.csv").open(newline="", encoding="utf-8") as f:
        sites = [
            (point(r), r["site"])
            for r in csv.DictReader(f)
            if r["feed"] == "Romania" and r["group"] == "strict"
        ]
    indices = split(list(observations("Romania", "jpss1"))) + split(
        list(observations("Romania", "snpp"))
    )
    rows = []
    for name, lat, lon, source in plants:
        p = Point(lat, lon, date(2025, 1, 1))
        d, uid = min(((km(p, q), uid) for q, uid in sites), default=(float("inf"), ""))
        rows.append(
            dict(
                plant=name,
                nearest_site=uid,
                km=round(d, 4) if uid else "",
                within_1km=int(d <= 1),
                **evaluate(p, indices),
                source=source,
            )
        )
    write("facility_review.csv", rows)
    return rows


if __name__ == "__main__":
    review()
