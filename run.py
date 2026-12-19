"""Reproduce the 2025 site screen and save local audit tables."""

import csv

from analysis import (
    COUNTRIES,
    OUT,
    SpatialIndex,
    discover,
    inventory,
    km,
    observations,
    point,
    select,
)


def counts(days):
    return len(days), len({d.month for d in days})


def persistent(days):
    n, months = counts(days)
    return n >= 24 and months >= 4


def split(rows):
    return [
        SpatialIndex([(p, tag) for p, tag in rows if (p.day.month > 6) == later])
        for later in (False, True)
    ]


def groups(rows):
    ranked = discover(rows)
    primary = select(ranked, 24, 4)
    other = [
        (p, n, m)
        for p, n, m in select(ranked, 3, 1)
        if all(km(p, q) > 2 for q, _, _ in primary)
    ]
    return {"strict": primary, "comparison": other}


def proximity(p, refs):
    neighbors = sorted((km(p, q), uid) for uid, (q, _) in refs.items())
    distance, nearest = neighbors[0]
    nearby = [uid for d, uid in neighbors if d <= 1]
    return {
        "nearest_id": nearest,
        "distance_km": round(distance, 5),
        "ids_1km": " ".join(nearby),
        "nearby_count": len(nearby),
        "near_500m": int(distance <= 0.5),
        "near_1km": int(distance <= 1),
        "near_2km": int(distance <= 2),
        "multiple_1km": int(len(nearby) > 1),
    }


def evaluate(p, indices):
    periods = [{q.day for q, _ in index.near(p)} for index in indices]
    result = {}
    for key, days in zip(("n20_h1", "n20_h2", "npp_h1", "npp_h2"), periods):
        result[key + "_dates"], result[key + "_months"] = counts(days)
        result[key + "_pass"] = int(persistent(days))
    result["n20_any_later"] = int(bool(periods[1]))
    result["npp_both"] = int(all(persistent(d) for d in periods[2:]))
    for key, halves in (("n20", periods[:2]), ("npp", periods[2:])):
        result[key + "_monthly"] = " ".join(
            str(sum(d.month == m for d in halves[0] | halves[1])) for m in range(1, 13)
        )
    return result


def summarize(country, group, rows):
    fields = (
        "n20_any_later",
        "n20_h2_pass",
        "npp_h1_pass",
        "npp_h2_pass",
        "npp_both",
        "near_500m",
        "near_1km",
        "near_2km",
        "multiple_1km",
    )
    return dict(
        feed=country,
        group=group,
        sites=len(rows),
        **{k: sum(r[k] for r in rows) for k in fields},
    )


def reverse(rows, refs):
    centers = [(point(r), r["site"]) for r in rows if r["group"] == "strict"]
    for uid, (p, country) in refs.items():
        d, site = min(
            ((km(p, q), name) for q, name in centers), default=(float("inf"), "")
        )
        yield {
            "id": uid,
            "country_label": country,
            "in_label_band": int(country in COUNTRIES and 31 <= p.lat <= 48),
            "nearest_site": site,
            "km": round(d, 5) if site else "",
            "within_1km": int(d <= 1),
        }


def write(filename, rows):
    with (OUT / filename).open("w", encoding="utf-8", newline="") as f:
        if rows:
            writer = csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator="\n")
            writer.writeheader()
            writer.writerows(rows)


def run():
    refs = inventory()
    all_sites, summary, availability = [], [], []
    for country in COUNTRIES:
        n20, npp = [list(observations(country, s)) for s in ("jpss1", "snpp")]
        for sensor, obs in (("NOAA-20", n20), ("Suomi NPP", npp)):
            dates = {p.day for p, _ in obs}
            availability.append(
                {
                    "feed": country,
                    "platform": sensor,
                    "eligible_pixels": len(obs),
                    "h1_dates": sum(d.month <= 6 for d in dates),
                    "h2_dates": sum(d.month > 6 for d in dates),
                }
            )
        indices = split(n20) + split(npp)
        for group, centers in groups(n20).items():
            rows = []
            for i, (p, n, m) in enumerate(centers, 1):
                prefix = country[:2].upper() + ("-C" if group == "comparison" else "-")
                rec = dict(
                    site=f"{prefix}{i:03}",
                    feed=country,
                    group=group,
                    latitude=p.lat,
                    longitude=p.lon,
                    **evaluate(p, indices),
                    **proximity(p, refs),
                )
                if (n, m) != (rec["n20_h1_dates"], rec["n20_h1_months"]):
                    raise ValueError("Selected center and reported observations differ")
                rows.append(rec)
            summary.append(summarize(country, group, rows))
            all_sites.extend(rows)
            print(
                country,
                group,
                len(rows),
                "centers,",
                summary[-1]["n20_h2_pass"],
                "pass in H2",
            )
    OUT.mkdir(exist_ok=True)
    write("sites.csv", all_sites)
    write("summary.csv", summary)
    write("availability.csv", availability)
    write("inventory_review.csv", list(reverse(all_sites, refs)))


if __name__ == "__main__":
    run()
