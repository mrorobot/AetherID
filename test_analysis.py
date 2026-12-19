"""Synthetic tests. No network, workbook or third-party packages required."""

import hashlib
import unittest
from datetime import date
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

from analysis import Point, SpatialIndex, discover, km, observations, select
from fetch import verify
from run import evaluate, groups, persistent, proximity, reverse, split, summarize


def cluster(lon=5, start=1):
    return [
        (Point(36, lon, date(2025, m, d)), "2")
        for m in range(start, start + 4)
        for d in range(1, 7)
    ]


class ScreenTests(unittest.TestCase):
    def test_exact_cutoff_dates_and_months(self):
        dates = {p.day for p, _ in cluster()}
        self.assertTrue(persistent(dates))
        self.assertFalse(persistent(sorted(dates)[1:]))
        self.assertFalse(persistent([date(2025, 1, i) for i in range(1, 26)]))

    def test_selection_does_not_use_later_points_or_type(self):
        early = cluster()
        extra = cluster(5.5, 7)
        self.assertEqual(groups(early), groups(extra + early))
        self.assertEqual(groups(early), groups([(p, "1") for p, _ in early]))
        self.assertEqual(len(groups(extra)["strict"]), 0)

    def test_duplicate_pixels_cannot_add_dates(self):
        self.assertFalse(discover(cluster()[:2] * 20))
        self.assertFalse(groups(cluster()[:-1] * 3)["strict"])

    def test_comparison_excludes_close_centers(self):
        all_rows = cluster() + cluster(5.01)[:4] + cluster(5.1)[:4]
        selected = groups(all_rows)
        self.assertEqual(len(selected["strict"]), 1)
        self.assertEqual([p.lon for p, _, _ in selected["comparison"]], [5.1])
        self.assertEqual(selected, groups(all_rows[::-1]))

    def test_declustering_and_ties(self):
        a, b, c = [Point(35, x, date(2025, 1, 1)) for x in (4, 4.018, 4.03)]
        self.assertEqual(
            [p for p, _, _ in select([(a, 24, 4), (b, 24, 4), (c, 24, 4)], 24, 4)],
            [a, c],
        )
        self.assertEqual(discover(cluster() + cluster(5.001))[0][0].lon, 5)

    def test_neighborhood_matches_brute_force(self):
        for lat in (31.01, 47.99):
            pts = [
                (Point(lat + i * 0.0005, -1 + j * 0.001, date(2025, 1, 1)), "1")
                for i in range(-20, 21, 5)
                for j in range(-21, 22, 3)
            ]
            index = SpatialIndex(pts)
            for p, _ in pts[::4]:
                self.assertEqual(
                    set(index.near(p)), {r for r in pts if km(p, r[0]) <= 1}
                )
        with self.assertRaises(ValueError):
            SpatialIndex([(Point(51, 1, date.today()), "1")])

    def test_independent_sensor_windows(self):
        p = cluster()[0][0]
        record = evaluate(
            p, split(cluster() + cluster(start=7)[:1]) + split(cluster(start=7))
        )
        self.assertEqual((record["n20_any_later"], record["n20_h2_pass"]), (1, 0))
        self.assertEqual((record["npp_h2_pass"], record["npp_both"]), (1, 0))
        self.assertEqual(record["n20_monthly"], "6 6 6 6 0 0 1 0 0 0 0 0")

    def test_proximity_uses_coordinates_not_country(self):
        p = cluster()[0][0]
        refs = {
            str(i): (Point(36, x, p.day), "Other")
            for i, x in enumerate((5, 5.009, 5.04))
        }
        result = proximity(p, refs)
        self.assertEqual(result["ids_1km"], "0 1")
        self.assertEqual(result["multiple_1km"], 1)
        rows = [{"group": "strict", "site": "A", "latitude": 36, "longitude": 5}]
        self.assertEqual([r["within_1km"] for r in reverse(rows, refs)], [1, 1, 0])

    def test_empty_groups(self):
        self.assertEqual(summarize("test", "strict", [])["sites"], 0)
        self.assertEqual(
            next(iter(reverse([], {"a": (cluster()[0][0], "Italy")})))["within_1km"], 0
        )

    def test_sensor_filters(self):
        row = {
            "satellite": "N20",
            "version": "2",
            "instrument": "VIIRS",
            "daynight": "N",
            "confidence": "n",
            "latitude": 45,
            "longitude": 25,
            "acq_date": "2025-01-01",
            "type": "2",
        }
        variants = [
            dict(row, **x)
            for x in [
                {"confidence": "l"},
                {"daynight": "D"},
                {"latitude": 49},
                {"acq_date": "2024-12-31"},
            ]
        ]
        with patch("analysis.checked_rows", return_value=[row] + variants):
            self.assertEqual(len(list(observations("Romania", "jpss1"))), 1)
            with self.assertRaises(ValueError):
                list(observations("Romania", "snpp"))

    def test_changed_input_fails(self):
        with TemporaryDirectory() as folder:
            f = Path(folder) / "example"
            f.write_bytes(b"changed")
            with (
                patch.dict(
                    "fetch.HASHES", {"example": hashlib.sha256(b"original").hexdigest()}
                ),
                self.assertRaises(ValueError),
            ):
                verify(f)


if __name__ == "__main__":
    unittest.main()
