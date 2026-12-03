"""Checks that the analysis pipeline reproduces the numbers printed in the paper."""
from __future__ import annotations

import math
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import numpy as np  # noqa: E402

import benford_analysis as ba  # noqa: E402


class TestFirstDigit(unittest.TestCase):
    def test_plain_values(self):
        self.assertEqual(ba.first_digit(180.0), 1)
        self.assertEqual(ba.first_digit(652230.0), 6)
        self.assertEqual(ba.first_digit(2.5899), 2)
        self.assertEqual(ba.first_digit(10.0), 1)
        self.assertEqual(ba.first_digit(0.5), 5)

    def test_rejects_non_positive_and_missing(self):
        self.assertIsNone(ba.first_digit(0))
        self.assertIsNone(ba.first_digit(None))
        self.assertIsNone(ba.first_digit(float("nan")))
        self.assertIsNone(ba.first_digit("nan"))

    def test_tenfold_multiplication_keeps_the_digit(self):
        for value in (180.0, 652230.0, 1.0, 987654.0, 0.25):
            self.assertEqual(ba.first_digit(value * 10), ba.first_digit(value))


class TestWorldBankSample(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.sample, cls.excluded = ba.matched_sample()

    def test_sample_size(self):
        self.assertEqual(len(self.sample), 215)

    def test_aggregates_are_not_in_the_sample(self):
        names = " ".join(row["economy"] for row in self.sample)
        for aggregate in ("World", "High income", "European Union", "Africa Eastern and Southern"):
            self.assertNotIn(aggregate, names)

    def test_channel_islands_and_kosovo_are_excluded(self):
        iso3 = {row["iso3"] for row in self.sample}
        self.assertNotIn("CHI", iso3)
        self.assertNotIn("XKX", iso3)

    def test_leading_digit_counts_match_table_1(self):
        km2 = ba.digit_counts([row["land_area_km2"] for row in self.sample])
        mi2 = ba.digit_counts([row["land_area_km2"] / ba.KM2_PER_MI2 for row in self.sample])
        pop = ba.digit_counts([row["population"] for row in self.sample])
        self.assertEqual(km2.tolist(), [58, 43, 25, 21, 17, 13, 14, 12, 12])
        self.assertEqual(mi2.tolist(), [67, 39, 31, 22, 8, 12, 14, 12, 10])
        self.assertEqual(pop.tolist(), [66, 36, 30, 16, 25, 16, 8, 10, 8])

    def test_total_variation_distances_match_the_paper(self):
        km2 = ba.relative_frequencies(ba.digit_counts([r["land_area_km2"] for r in self.sample]))
        mi2 = ba.relative_frequencies(ba.digit_counts([r["land_area_km2"] / ba.KM2_PER_MI2 for r in self.sample]))
        self.assertAlmostEqual(ba.total_variation(km2), 0.0465, places=4)
        self.assertAlmostEqual(ba.total_variation(mi2), 0.0531, places=4)
        self.assertAlmostEqual(ba.total_variation_between(km2, mi2), 0.0744, places=4)

    def test_conversion_changes_every_leading_digit(self):
        changed = sum(
            1
            for row in self.sample
            if ba.first_digit(row["land_area_km2"]) != ba.first_digit(row["land_area_km2"] / ba.KM2_PER_MI2)
        )
        self.assertEqual(changed, 215)

    def test_the_conversion_shift_exceeds_the_longest_digit_interval(self):
        shift = abs(math.log10(ba.KM2_PER_MI2))
        self.assertGreater(shift, max(benford_interval_lengths()))

    def test_the_diagonal_of_the_transition_matrix_is_empty(self):
        pairs = {
            (ba.first_digit(r["land_area_km2"]), ba.first_digit(r["land_area_km2"] / ba.KM2_PER_MI2))
            for r in self.sample
        }
        self.assertTrue(all(a != b for a, b in pairs))


def benford_interval_lengths() -> list[float]:
    return [math.log10(1 + 1 / d) for d in range(1, 10)]


class TestSplitModel(unittest.TestCase):
    def test_expected_distance_for_independent_draws(self):
        self.assertAlmostEqual(ba.expected_tv_independent(195), 0.07565, places=5)

    def test_a_short_run_is_reproducible(self):
        rng = np.random.default_rng(ba.SPLIT_SEED)
        first = ba.split_run(rng)
        rng = np.random.default_rng(ba.SPLIT_SEED)
        second = ba.split_run(rng)
        self.assertEqual(first.tolist(), second.tolist())
        self.assertEqual(int(first.sum()), ba.SPLIT_FRAGMENTS)

    def test_the_split_conserves_the_total_area(self):
        rng = np.random.default_rng(ba.SPLIT_SEED)
        areas = [ba.SPLIT_AREA_KM2]
        for m in range(ba.SPLIT_CUTS):
            index = int(rng.random() * (m + 1))
            u = float(rng.random())
            area = areas[index]
            areas[index] = u * area
            areas.append((1.0 - u) * area)
        self.assertEqual(len(areas), ba.SPLIT_FRAGMENTS)
        self.assertAlmostEqual(sum(areas), ba.SPLIT_AREA_KM2, places=3)
        self.assertTrue(all(a > 0 for a in areas))


class TestUsgs(unittest.TestCase):
    def test_only_earthquakes_are_counted(self):
        records = ba.usgs_earthquakes()
        self.assertEqual(len(records), 27039)
        counts = ba.digit_counts([r["magnitude"] for r in records])
        self.assertEqual(counts[0], 0)
        self.assertEqual(counts[7], 0)
        self.assertEqual(counts[8], 0)

    def test_total_variation_distance(self):
        records = ba.usgs_earthquakes()
        freq = ba.relative_frequencies(ba.digit_counts([r["magnitude"] for r in records]))
        self.assertAlmostEqual(ba.total_variation(freq), 0.5362, places=4)
        self.assertAlmostEqual(float(freq[3]), 0.534, places=3)


class TestPublishedTables(unittest.TestCase):
    """The CSVs consumed by the manuscript must exist and stay consistent."""

    @classmethod
    def setUpClass(cls):
        cls.root = ba.SPLIT_RESULTS

    def test_split_digit_variability(self):
        path = self.root / "split_digit_variability.csv"
        rows = path.read_text(encoding="utf-8").strip().splitlines()
        self.assertEqual(rows[0], "digit,benford,mean_frequency,q025_error_minus,q975_error_plus")
        self.assertEqual(len(rows), 10)
        for index, row in enumerate(rows[1:], start=1):
            cells = row.split(",")
            self.assertEqual(int(cells[0]), index)
            self.assertAlmostEqual(float(cells[1]), ba.BENFORD[index - 1], places=8)
            self.assertAlmostEqual(float(cells[2]), ba.BENFORD[index - 1], places=2)
            self.assertGreater(float(cells[3]), 0)
            self.assertGreater(float(cells[4]), 0)

    def test_digit_frequencies(self):
        path = self.root / "digit_frequencies.csv"
        rows = path.read_text(encoding="utf-8").strip().splitlines()
        self.assertEqual(rows[0], "digit,area_km2,area_sq_mi,benford")
        self.assertEqual(len(rows), 10)

    def test_area_digit_transitions(self):
        path = self.root / "area_digit_transitions.csv"
        rows = path.read_text(encoding="utf-8").strip().splitlines()
        self.assertEqual(rows[0], "digit_km2,digit_sq_mi,count")
        self.assertEqual(len(rows), 82)
        total = sum(int(row.split(",")[2]) for row in rows[1:])
        self.assertEqual(total, 215)
        diagonal = [row for row in rows[1:] if row.split(",")[0] == row.split(",")[1]]
        self.assertTrue(all(int(row.split(",")[2]) == 0 for row in diagonal))


if __name__ == "__main__":
    unittest.main()
