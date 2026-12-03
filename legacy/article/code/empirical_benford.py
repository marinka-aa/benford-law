"""Reproducible Benford audit for the manuscript.

By default the script uses immutable snapshots in ``data/raw`` and does not
access the network. Use ``--refresh`` to retrieve new snapshots. It writes
cleaned data, a manifest, bootstrap intervals, and figures to the project.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import os
import platform
import re
import sys
from datetime import datetime, timezone
from decimal import Decimal, InvalidOperation
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import requests

ROOT = Path(__file__).resolve().parent.parent
# The raw snapshots live in the analysis project of the repository. Set
# BENFORD_DATA_ROOT to point the script at a different copy.
DATA_ROOT = Path(os.environ.get("BENFORD_DATA_ROOT", ROOT / "data"))
RAW = DATA_ROOT / "raw"
PROCESSED = DATA_ROOT / "processed"
RESULTS = ROOT / "results"
BENFORD = np.array([math.log10(1 + 1 / d) for d in range(1, 10)])
SEED = 20261106
try:
    sys.set_int_max_str_digits(1_000_000)
except AttributeError:
    pass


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


def first_digit_int(value: int) -> int:
    return int(str(abs(value))[0])


def _digit_vector(digits: list[int]) -> tuple[np.ndarray, np.ndarray]:
    valid = [d for d in digits if d in range(1, 10)]
    counts = np.bincount(valid, minlength=10)[1:]
    return counts, counts / counts.sum()


def metrics(digits: list[int]) -> dict[str, float | int]:
    counts, p = _digit_vector(digits)
    n = int(counts.sum())
    return {
        "n": n,
        **{f"p{d}": float(p[d - 1]) for d in range(1, 10)},
        "MAD": float(np.mean(np.abs(p - BENFORD))),
        "TV": float(0.5 * np.sum(np.abs(p - BENFORD))),
        "chi2": float(np.sum((counts - n * BENFORD) ** 2 / (n * BENFORD))),
    }


def bootstrap_metrics(digits: list[int], clusters: list[str] | None = None, b: int = 2000) -> dict[str, float]:
    """Cluster bootstrap for descriptive 95% intervals."""
    rng = np.random.default_rng(SEED)
    if clusters is None:
        groups = {str(i): [i] for i in range(len(digits))}
    else:
        groups: dict[str, list[int]] = {}
        for i, cluster in enumerate(clusters):
            groups.setdefault(str(cluster), []).append(i)
    keys = np.array(list(groups), dtype=object)
    values = []
    for _ in range(b):
        chosen = rng.choice(keys, size=len(keys), replace=True)
        idx = [i for key in chosen for i in groups[str(key)]]
        m = metrics([digits[i] for i in idx])
        values.append((m["MAD"], m["TV"]))
    arr = np.asarray(values)
    return {"MAD_lo": float(np.quantile(arr[:, 0], .025)), "MAD_hi": float(np.quantile(arr[:, 0], .975)), "TV_lo": float(np.quantile(arr[:, 1], .025)), "TV_hi": float(np.quantile(arr[:, 1], .975))}


def summarize(digits: list[int], label: str, source: str, clusters: list[str] | None = None, with_bootstrap: bool = True) -> dict:
    row = {"dataset": label, "source": source, **metrics(digits)}
    if with_bootstrap:
        row.update(bootstrap_metrics(digits, clusters))
    else:
        row.update({"MAD_lo": float("nan"), "MAD_hi": float("nan"), "TV_lo": float("nan"), "TV_hi": float("nan")})
    return row


def get(url: str, timeout: int = 120) -> requests.Response:
    response = requests.get(url, timeout=timeout)
    response.raise_for_status()
    return response


def world_bank(indicator: str, name: str, refresh: bool) -> tuple[pd.DataFrame, str]:
    raw_path = RAW / f"worldbank_{name}_2023_raw.json"
    url = f"https://api.worldbank.org/v2/country/all/indicator/{indicator}?date=2023&format=json&per_page=400"
    if refresh or not raw_path.exists():
        raw_path.write_text(get(url).text, encoding="utf-8")
    payload = json.loads(raw_path.read_text(encoding="utf-8"))
    out, excluded = [], []
    for row in payload[1]:
        code = str(row.get("countryiso3code") or "")
        # NOTE: indicator rows carry no region information, so this test never
        # fires and aggregates survive into the sample. The current pipeline in
        # analysis/code/benford_analysis.py matches the rows against the World
        # Bank economy registry instead, which drops the aggregates.
        is_country = row.get("region", {}).get("id") != "NA" and bool(re.fullmatch(r"[A-Z]{3}", code))
        if is_country and row.get("value") is not None:
            out.append({"country": row["country"]["value"], "iso3": code, "value": row["value"]})
        else:
            excluded.append({"country": row.get("country", {}).get("value"), "iso3": code, "reason": "aggregate_or_missing"})
    df = pd.DataFrame(out).drop_duplicates("iso3").sort_values("iso3")
    df.to_csv(PROCESSED / f"worldbank_{name}_2023.csv", index=False)
    pd.DataFrame(excluded).to_csv(PROCESSED / f"worldbank_{name}_2023_excluded.csv", index=False)
    return df, url


def owid_population(refresh: bool) -> tuple[pd.DataFrame, str]:
    url = "https://ourworldindata.org/grapher/population.csv"
    path = RAW / "owid_population.csv"
    if refresh or not path.exists():
        path.write_bytes(get(url).content)
    df = pd.read_csv(path)
    selected = df[(df["Year"] == 2023) & df["Code"].notna() & ~df["Code"].astype(str).str.startswith("OWID_")].copy()
    selected = selected.sort_values("Code").drop_duplicates("Code")
    selected[["Entity", "Code", "Year", "Population"]].to_csv(PROCESSED / "owid_population_2023.csv", index=False)
    return selected, url


def usgs_earthquakes(refresh: bool) -> tuple[pd.DataFrame, list[str]]:
    """Download complete monthly windows and fail if a window reaches the cap."""
    raw_dir = RAW / "usgs_2023_pages"
    raw_dir.mkdir(parents=True, exist_ok=True)
    urls, frames = [], []
    months = pd.date_range("2023-01-01", "2024-01-01", freq="MS")
    for start in months[:-1]:
        end = start + pd.offsets.MonthBegin(1)
        stamp = start.strftime("%Y-%m")
        path = raw_dir / f"{stamp}.json"
        url = ("https://earthquake.usgs.gov/fdsnws/event/1/query?format=geojson"
               f"&starttime={start:%Y-%m-%d}&endtime={end:%Y-%m-%d}"
               "&minmagnitude=2.5&orderby=time-asc&limit=20000")
        urls.append(url)
        if refresh or not path.exists():
            path.write_bytes(get(url).content)
        features = json.loads(path.read_text(encoding="utf-8")).get("features", [])
        if len(features) >= 20000:
            raise RuntimeError(f"USGS monthly window {stamp} reached API cap; split it before analysis")
        rows = []
        for f in features:
            props = f.get("properties", {})
            coords = (f.get("geometry") or {}).get("coordinates") or []
            if props.get("mag") is not None:
                rows.append({"id": f.get("id"), "time": props.get("time"), "magnitude": props.get("mag"), "depth_km": coords[2] if len(coords) > 2 else None})
        frames.append(pd.DataFrame(rows))
    df = pd.concat(frames, ignore_index=True).drop_duplicates("id").sort_values("time")
    df.to_csv(PROCESSED / "usgs_earthquakes_2023.csv", index=False)
    return df, urls


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for block in iter(lambda: f.read(1024 * 1024), b""):
            h.update(block)
    return h.hexdigest()


def plot(rows: list[dict]) -> None:
    groups = [("Exact sequences", rows[:2]), ("Real observations", rows[2:])]
    fig, axes = plt.subplots(1, 2, figsize=(13, 5), sharey=True)
    x = np.arange(1, 10)
    for ax, (title, group) in zip(axes, groups):
        ax.plot(x, BENFORD, "k-", linewidth=2, label="Benford")
        for row in group:
            ax.plot(x, [row[f"p{d}"] for d in x], "o--", linewidth=1.2, label=f"{row['label']} (n={row['n']})")
        ax.set_title(title)
        ax.set_xticks(x)
        ax.set_xlabel("First significant digit")
        ax.grid(alpha=.25)
        ax.legend(fontsize=7)
    axes[0].set_ylabel("Relative frequency")
    fig.tight_layout()
    fig.savefig(RESULTS / "first_digit_comparison.png", dpi=240)
    plt.close(fig)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--refresh", action="store_true", help="download new raw snapshots")
    args = parser.parse_args()
    for path in (RAW, PROCESSED, RESULTS):
        path.mkdir(parents=True, exist_ok=True)
    rows = []
    rows.append({"label": "$2^n$", **summarize([first_digit_int(2**n) for n in range(1, 10001)], "$2^n$", "exact integer sequence, n=1..10000", with_bootstrap=False)})
    rows.append({"label": "$n!$", **summarize([first_digit_int(math.factorial(n)) for n in range(1, 2001)], "$n!$", "exact integer sequence, n=1..2000", with_bootstrap=False)})
    for indicator, name, label in (("SP.POP.TOTL", "population", "World Bank population (2023)"), ("AG.LND.TOTL.K2", "land_area", "World Bank land area (2023)"), ("NY.GDP.MKTP.CD", "gdp_current_usd", "World Bank current GDP (2023)")):
        df, url = world_bank(indicator, name, args.refresh)
        rows.append({"label": label, **summarize([first_digit(v) for v in df["value"]], label, url, df["iso3"].tolist())})
    owid, url = owid_population(args.refresh)
    rows.append({"label": "OWID population (2023)", **summarize([first_digit(v) for v in owid["Population"]], "OWID population (2023)", url, owid["Code"].tolist())})
    eq, _urls = usgs_earthquakes(args.refresh)
    days = pd.to_datetime(eq["time"], unit="ms", utc=True).dt.date.astype(str).tolist()
    rows.append({"label": "USGS magnitude (M$\\geq$2.5)", **summarize([first_digit(v) for v in eq["magnitude"]], "USGS magnitude (M>=2.5)", "USGS 2023 monthly catalogue", days)})
    positive = eq[eq["depth_km"] > 0].copy()
    depth_days = pd.to_datetime(positive["time"], unit="ms", utc=True).dt.date.astype(str).tolist()
    rows.append({"label": "USGS positive depth", **summarize([first_digit(v) for v in positive["depth_km"]], "USGS positive depth", "USGS 2023 monthly catalogue", depth_days)})
    summary = pd.DataFrame(rows)
    summary.to_csv(RESULTS / "empirical_summary.csv", index=False, float_format="%.8g")
    pd.DataFrame({"digit": np.arange(1, 10), "benford": BENFORD}).to_csv(RESULTS / "benford_probabilities.csv", index=False)
    plot(rows)
    manifest = {"generated_utc": datetime.now(timezone.utc).isoformat(), "seed": SEED, "python": platform.python_version(), "refresh": args.refresh, "files": []}
    for path in sorted(RAW.rglob("*")) + sorted(PROCESSED.rglob("*")) + sorted(RESULTS.glob("*")):
        if path.is_file() and path.name != "manifest.json":
            manifest["files"].append({"path": str(path.relative_to(ROOT)).replace("\\", "/"), "sha256": sha256(path), "bytes": path.stat().st_size})
    (RESULTS / "manifest.json").write_text(json.dumps(manifest, indent=2, ensure_ascii=False), encoding="utf-8")
    print(summary[["label", "n", "MAD", "TV", "MAD_lo", "MAD_hi", "TV_lo", "TV_hi"]].to_string(index=False))


if __name__ == "__main__":
    main()
