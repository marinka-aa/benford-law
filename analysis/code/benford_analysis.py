"""Reproducible analysis behind *Benford's Law in Models and Land-Area Data*.

The script is offline by default: it reads the immutable snapshots in
``data/raw`` and writes every table that the manuscript's figures consume.

Three experiments are reproduced.

1. World Bank cross-section (Section 4.2).  The land-area and population
   indicator rows are matched against the World Bank economy registry,
   aggregates are dropped and only economies with positive values for both
   indicators are kept.  The same areas are then converted to international
   square miles and the leading digits are compared.
2. Sequential splitting (Section 4.1).  A land mass is split 194 times; each
   step picks one of the current fragments uniformly and cuts it at a uniform
   random ratio.  The nine leading-digit frequencies of the 195 resulting
   fragments are recorded for 2,000 independent runs.
3. USGS catalogue (Section 4.4).  The twelve saved 2023 monthly queries are
   filtered to records the catalogue classifies as earthquakes.

Run with ``--refresh`` to download new snapshots from the World Bank API.
"""
from __future__ import annotations

import argparse
import json
import math
import sys
from decimal import Decimal, InvalidOperation
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent.parent
RAW = ROOT / "data" / "raw"
PROCESSED = ROOT / "data" / "processed"
RESULTS = ROOT / "results"
SPLIT_RESULTS = RESULTS / "worldbank_split_2026"

BENFORD = np.array([math.log10(1 + 1 / d) for d in range(1, 10)])

# Section 4.2
KM2_PER_MI2 = 1.609344 ** 2

# Section 4.1
SPLIT_SEED = 20261129
SPLIT_RUNS = 2000
SPLIT_CUTS = 194
SPLIT_FRAGMENTS = SPLIT_CUTS + 1
SPLIT_AREA_KM2 = 148.9e6

# Section 4.4
USGS_MIN_MAGNITUDE = 2.5

WORLD_BANK_URLS = {
    "land_area": "https://api.worldbank.org/v2/country/all/indicator/AG.LND.TOTL.K2?date=2023&format=json&per_page=400",
    "population": "https://api.worldbank.org/v2/country/all/indicator/SP.POP.TOTL?date=2023&format=json&per_page=400",
}
REGISTRY_URL = "https://api.worldbank.org/v2/country?format=json&per_page=400"

try:
    sys.set_int_max_str_digits(1_000_000)
except AttributeError:  # pragma: no cover - Python < 3.11
    pass


# ---------------------------------------------------------------- first digit

def first_digit(value: object) -> int | None:
    """Return the first significant decimal digit without float formatting."""
    if value is None or (isinstance(value, float) and not math.isfinite(value)):
        return None
    try:
        text = str(value).strip()
        if not text or text.lower() in {"nan", "none", "null"}:
            return None
        d = Decimal(text)
    except (InvalidOperation, ValueError):
        return None
    if not d.is_finite() or d == 0:
        return None
    text = format(abs(d), "f").replace(".", "").lstrip("0")
    return int(text[0]) if text else None


def digit_counts(values: list[float]) -> np.ndarray:
    counts = np.zeros(10, dtype=int)
    for value in values:
        d = first_digit(value)
        if d is not None and 1 <= d <= 9:
            counts[d] += 1
    return counts[1:]


def relative_frequencies(counts: np.ndarray) -> np.ndarray:
    total = counts.sum()
    return counts / total if total else np.zeros(9)


def total_variation(freq: np.ndarray) -> float:
    return float(0.5 * np.abs(np.asarray(freq) - BENFORD).sum())


def total_variation_between(left: np.ndarray, right: np.ndarray) -> float:
    """Total variation distance between two digit-frequency vectors."""
    return float(0.5 * np.abs(np.asarray(left) - np.asarray(right)).sum())


# ------------------------------------------------------------ World Bank step

def registry_economies() -> dict[str, dict]:
    """Non-aggregate economies of the World Bank registry, keyed by ISO3 code."""
    payload = json.loads((RAW / "worldbank_registry_2026.json").read_text(encoding="utf-8"))
    economies: dict[str, dict] = {}
    for entry in payload[1]:
        region = entry.get("region") or {}
        code = entry.get("id") or ""
        if region.get("value") == "Aggregates" or region.get("id") == "NA":
            continue
        if len(code) != 3 or not code.isalpha() or not code.isupper():
            continue
        economies[code] = entry
    return economies


def indicator_rows(name: str, allowed: set[str]) -> tuple[dict[str, float], list[dict]]:
    """Indicator rows restricted to registry economies, plus an exclusion log."""
    payload = json.loads((RAW / f"worldbank_{name}_2023_raw.json").read_text(encoding="utf-8"))
    values: dict[str, float] = {}
    excluded: list[dict] = []
    for row in payload[1]:
        code = str(row.get("countryiso3code") or "")
        value = row.get("value")
        if code not in allowed:
            reason = "aggregate_or_not_in_registry"
        elif value is None:
            reason = "missing_value"
        else:
            values[code] = value
            continue
        excluded.append({
            "indicator": name,
            "economy": (row.get("country") or {}).get("value"),
            "iso3": code,
            "value": value,
            "reason": reason,
        })
    return values, excluded


def matched_sample() -> tuple[list[dict], list[dict]]:
    """The 215 economies used in Section 4.2 and the exclusion log."""
    economies = registry_economies()
    allowed = set(economies)
    land, land_excluded = indicator_rows("land_area", allowed)
    population, population_excluded = indicator_rows("population", allowed)

    excluded = land_excluded + population_excluded
    sample: list[dict] = []
    for code in sorted(allowed):
        if code not in land or code not in population:
            continue
        if land[code] <= 0 or population[code] <= 0:
            excluded.append({
                "indicator": "both",
                "economy": economies[code].get("name"),
                "iso3": code,
                "value": None,
                "reason": "non_positive_value",
            })
            continue
        sample.append({
            "iso3": code,
            "economy": economies[code].get("name"),
            "region": (economies[code].get("region") or {}).get("value"),
            "land_area_km2": land[code],
            "population": population[code],
        })
    return sample, excluded


# --------------------------------------------------------------- split model

def split_run(rng: np.random.Generator) -> np.ndarray:
    """One sequential-splitting run; returns the nine leading-digit counts."""
    areas = [SPLIT_AREA_KM2]
    for m in range(SPLIT_CUTS):
        index = int(rng.random() * (m + 1))
        u = float(rng.random())
        area = areas[index]
        areas[index] = u * area
        areas.append((1.0 - u) * area)
    return digit_counts(areas)


def split_experiment(runs: int = SPLIT_RUNS, seed: int = SPLIT_SEED) -> dict:
    rng = np.random.default_rng(seed)
    counts = np.array([split_run(rng) for _ in range(runs)])
    freqs = counts / SPLIT_FRAGMENTS
    per_run_tv = 0.5 * np.abs(freqs - BENFORD).sum(axis=1)
    mean_freq = freqs.mean(axis=0)
    quantiles = np.quantile(freqs, [0.025, 0.975], axis=0)
    return {
        "counts": counts,
        "freqs": freqs,
        "mean_frequency": mean_freq,
        "q025": quantiles[0],
        "q975": quantiles[1],
        "tv_mean_vector": total_variation(mean_freq),
        "tv_per_run_mean": float(per_run_tv.mean()),
        "tv_per_run_median": float(np.median(per_run_tv)),
        "tv_per_run_q025": float(np.quantile(per_run_tv, 0.025)),
        "tv_per_run_q975": float(np.quantile(per_run_tv, 0.975)),
    }


def expected_tv_independent(n: int = SPLIT_FRAGMENTS) -> float:
    """E[TV] for n independent draws from the exact Benford law."""
    total = 0.0
    for p in BENFORD:
        probs = np.array([
            math.comb(n, k) * p ** k * (1 - p) ** (n - k) for k in range(n + 1)
        ])
        grid = np.arange(n + 1) / n
        total += 0.5 * float(np.sum(probs * np.abs(grid - p)))
    return total


# ----------------------------------------------------------------- USGS step

def usgs_earthquakes() -> list[dict]:
    records: dict[str, dict] = {}
    for path in sorted((RAW / "usgs_2023_pages").glob("*.json")):
        payload = json.loads(path.read_text(encoding="utf-8"))
        for feature in payload.get("features", []):
            props = feature.get("properties") or {}
            if props.get("mag") is None:
                continue
            if (props.get("type") or "").lower() != "earthquake":
                continue
            records[feature.get("id")] = {
                "magnitude": props.get("mag"),
                "time": props.get("time"),
                "preferred_magnitude_type": props.get("preferredMagnitudeType"),
            }
    return [records[key] for key in sorted(records)]


# -------------------------------------------------------------------- output

def write_csv(path: Path, header: str, rows: list[str]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(header + "\n" + "\n".join(rows) + "\n", encoding="utf-8")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--refresh", action="store_true", help="download new raw snapshots")
    parser.add_argument("--runs", type=int, default=SPLIT_RUNS, help="number of splitting simulations")
    args = parser.parse_args()

    for path in (RAW, PROCESSED, SPLIT_RESULTS):
        path.mkdir(parents=True, exist_ok=True)

    report: dict[str, object] = {}

    # --- Section 4.2 -------------------------------------------------------
    sample, excluded = matched_sample()
    PROCESSED.joinpath("economy_selection_2023.csv").write_text(
        "iso3,economy,region,land_area_km2,population\n"
        + "\n".join(
            f"{row['iso3']},{row['economy']},{row['region']},{row['land_area_km2']},{row['population']}"
            for row in sample
        ) + "\n",
        encoding="utf-8",
    )
    PROCESSED.joinpath("economy_selection_2023_excluded.csv").write_text(
        "indicator,economy,iso3,value,reason\n"
        + "\n".join(
            f"{row['indicator']},{row['economy']},{row['iso3']},{row['value']},{row['reason']}"
            for row in excluded
        ) + "\n",
        encoding="utf-8",
    )

    areas_km2 = [row["land_area_km2"] for row in sample]
    areas_mi2 = [row["land_area_km2"] / KM2_PER_MI2 for row in sample]
    populations = [row["population"] for row in sample]
    n = len(sample)

    km2_counts = digit_counts(areas_km2)
    mi2_counts = digit_counts(areas_mi2)
    pop_counts = digit_counts(populations)
    km2_freq = relative_frequencies(km2_counts)
    mi2_freq = relative_frequencies(mi2_counts)
    pop_freq = relative_frequencies(pop_counts)

    # control: multiplying by ten must not change a single leading digit
    control_ok = all(
        first_digit(v * 10) == first_digit(v)
        for v in areas_km2 + areas_mi2 + populations
    )

    write_csv(
        SPLIT_RESULTS / "digit_frequencies.csv",
        "digit,area_km2,area_sq_mi,benford",
        [
            f"{d},{km2_freq[d-1]:.10f},{mi2_freq[d-1]:.10f},{BENFORD[d-1]:.10f}"
            for d in range(1, 10)
        ],
    )

    transitions: dict[tuple[int, int], int] = {}
    for area_km2, area_mi2 in zip(areas_km2, areas_mi2):
        key = (first_digit(area_km2), first_digit(area_mi2))
        transitions[key] = transitions.get(key, 0) + 1
    write_csv(
        SPLIT_RESULTS / "area_digit_transitions.csv",
        "digit_km2,digit_sq_mi,count",
        [
            f"{row_km2},{row_mi2},{transitions.get((row_km2, row_mi2), 0)}"
            for row_mi2 in range(1, 10)
            for row_km2 in range(1, 10)
        ],
    )

    report["worldbank"] = {
        "n": n,
        "km2_counts": km2_counts.tolist(),
        "mi2_counts": mi2_counts.tolist(),
        "population_counts": pop_counts.tolist(),
        "TV_km2": total_variation(km2_freq),
        "TV_sq_mi": total_variation(mi2_freq),
        "TV_population": total_variation(pop_freq),
        "TV_km2_vs_sq_mi": total_variation_between(km2_freq, mi2_freq),
        "digits_changed_by_conversion": int(sum(
            1 for a, b in zip(areas_km2, areas_mi2) if first_digit(a) != first_digit(b)
        )),
        "tenfold_control_preserved_digits": control_ok,
    }

    # --- Section 4.1 -------------------------------------------------------
    split = split_experiment(runs=args.runs)
    rows = []
    for d in range(1, 10):
        mean = split["mean_frequency"][d - 1]
        rows.append(
            f"{d},{BENFORD[d-1]:.10f},{mean:.10f},"
            f"{mean - split['q025'][d-1]:.10f},{split['q975'][d-1] - mean:.10f}"
        )
    write_csv(
        SPLIT_RESULTS / "split_digit_variability.csv",
        "digit,benford,mean_frequency,q025_error_minus,q975_error_plus",
        rows,
    )
    report["split"] = {
        "runs": args.runs,
        "seed": SPLIT_SEED,
        "fragments": SPLIT_FRAGMENTS,
        "TV_of_mean_vector": split["tv_mean_vector"],
        "TV_per_run_mean": split["tv_per_run_mean"],
        "TV_per_run_median": split["tv_per_run_median"],
        "TV_per_run_q025": split["tv_per_run_q025"],
        "TV_per_run_q975": split["tv_per_run_q975"],
        "digit1_mean": float(split["mean_frequency"][0]),
        "digit1_q025": float(split["q025"][0]),
        "digit1_q975": float(split["q975"][0]),
        "TV_expected_independent_draws": expected_tv_independent(),
    }

    # --- Section 4.4 -------------------------------------------------------
    earthquakes = usgs_earthquakes()
    mag_counts = digit_counts([record["magnitude"] for record in earthquakes])
    mag_freq = relative_frequencies(mag_counts)
    report["usgs"] = {
        "n": len(earthquakes),
        "counts": mag_counts.tolist(),
        "p4": float(mag_freq[3]),
        "TV": total_variation(mag_freq),
    }

    (RESULTS / "verification_report.json").write_text(
        json.dumps(report, indent=2, ensure_ascii=False), encoding="utf-8"
    )

    print(json.dumps(report, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
