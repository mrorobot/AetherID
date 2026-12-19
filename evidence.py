"""Generate reproducible aggregate tables and a GitHub-compatible SVG figure."""

import csv
import json
from html import escape

from analysis import OUT, ROOT
from context import review

RESULTS = ROOT / "results"


def read(path):
    with path.open(encoding="utf-8", newline="") as file:
        return list(csv.DictReader(file))


def plot(rows):
    parts = [
        """<svg xmlns="http://www.w3.org/2000/svg" width="1000" height="507" viewBox="0 0 1000 507" role="img" aria-labelledby="title desc">
<title id="title">Recurring nighttime heat, July to December 2025</title>
<desc id="desc">Proportion of locations passing the follow-up threshold, by January to June selection group. Romania was held out from the first study.</desc>
<rect width="1000" height="507" rx="14" fill="#102f35"/>
<g font-family="Arial, sans-serif" fill="#f3f5e9">
<text x="38" y="52" font-size="31" font-weight="bold">Which locations stayed hot?</text>
<text x="38" y="86" font-size="19" fill="#c6d9d4">Share meeting the persistence rule in July–December 2025</text>
<rect x="38" y="111" width="16" height="16" fill="#79dfc0"/><text x="63" y="125" font-size="17">Passed in January–June</text>
<rect x="322" y="111" width="16" height="16" fill="#ffbc72"/><text x="347" y="125" font-size="17">Looser comparison group</text>
<rect x="20" y="354" width="960" height="77" rx="8" fill="#19434a"/>
<g fill="#c6d9d4" font-size="15" text-anchor="middle">"""
    ]
    for i in range(5):
        x = 230 + i * 139
        parts.append(
            f'<text x="{x}" y="155">{i * 25}%</text><path d="M{x} 164V422" stroke="#527176" stroke-dasharray="3 5"/>'
        )
    parts.append("</g>")
    for i, country in enumerate(["Algeria", "Tunisia", "Italy", "Romania"]):
        y = 174 + i * 68
        parts.append(f'<text x="38" y="{y + 25}" font-size="21">{country}</text>')
        if country == "Romania":
            parts.append(
                f'<text x="38" y="{y + 46}" fill="#b8d5d3" font-size="15">New region</text>'
            )
        for j, (group, color) in enumerate(
            [("strict", "#79dfc0"), ("comparison", "#ffbc72")]
        ):
            row = next(r for r in rows if r["feed"] == country and r["group"] == group)
            n, k = int(row["sites"]), int(row["n20_h2_pass"])
            frac = k / n if n else 0
            value = f"{k} / {n}   ({frac:.0%})" if n else "No locations"
            top = y + j * 23
            parts.append(
                f'<rect x="230" y="{top}" width="{556 * frac:.2f}" height="15" rx="2" fill="{color}"/>'
            )
            parts.append(
                f'<text x="805" y="{top + 14}" fill="{color}" font-size="17">{escape(value)}</text>'
            )
    parts.append("""<text x="38" y="460" font-size="16" fill="#c6d9d4">Rule: heat on 24 or more UTC dates across at least four months within 1 km.</text>
<text x="38" y="485" font-size="15" fill="#aac8c5">AetherID  /  NASA FIRMS · NOAA-20 VIIRS  /  Clipped country feeds · 31–48° N</text>
</g></svg>""")
    return "\n".join(parts) + "\n"


def artifacts():
    rows = read(OUT / "summary.csv")
    facilities = review()
    reverse = read(OUT / "inventory_review.csv")
    metrics = {
        "regional_reference_rows": len(reverse),
        "rows_near_strict_centers": sum(int(r["within_1km"]) for r in reverse),
        "study_label_band": sum(int(r["in_label_band"]) for r in reverse),
        "study_label_band_near": sum(
            int(r["within_1km"]) for r in reverse if r["in_label_band"] == "1"
        ),
        "review": [
            {
                key: r[key]
                for key in (
                    "plant",
                    "nearest_site",
                    "km",
                    "within_1km",
                    "n20_h1_dates",
                    "n20_h2_dates",
                    "npp_h1_dates",
                    "npp_h2_dates",
                )
            }
            for r in facilities
        ],
    }
    return {
        "summary.csv": (OUT / "summary.csv").read_bytes(),
        "availability.csv": (OUT / "availability.csv").read_bytes(),
        "context.json": (
            json.dumps(metrics, ensure_ascii=False, indent=2) + "\n"
        ).encode(),
        "persistence.svg": plot(rows).encode(),
    }


if __name__ == "__main__":
    for name, body in artifacts().items():
        (OUT / name).write_bytes(body)
        if body != (RESULTS / name).read_bytes():
            raise SystemExit(
                f"Review required: {name} differs from the published baseline"
            )
        print("Verified", name)
