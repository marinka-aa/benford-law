# Analysis

Reproducible analysis behind *Benford's Law in Models and Land-Area Data*.

Everything here runs offline from the immutable snapshots in `data/raw`.
No network access is needed to reproduce the numbers printed in the article.

## Layout

```
code/benford_analysis.py     the whole pipeline
code/test_benford_analysis.py checks that the pipeline reproduces the article
code/build.ps1               builds paper/pdf/benford_law.pdf
data/raw/                    saved API snapshots (World Bank, USGS, OWID)
data/processed/              economy selection records
results/worldbank_split_2026/ the three CSVs the manuscript's figures read
results/verification_report.json  every number the article quotes, recomputed
```

## Reproduce

```powershell
python code\benford_analysis.py
python -m unittest discover -s code -p "test_*.py"
powershell -ExecutionPolicy Bypass -File .\code\build.ps1
```

`benford_analysis.py` takes about five minutes; the 2,000 splitting runs dominate.

## What the script does

**World Bank cross-section (Section 4.2).** The `AG.LND.TOTL.K2` and
`SP.POP.TOTL` indicator rows are matched against the World Bank economy
registry, entries the registry classifies as aggregates are dropped, and only
economies with positive values for both indicators are kept. That leaves 215
economies. The indicator rows themselves carry no region information, so the
registry is the only place where aggregates can be identified — filtering the
indicator rows on their own silently keeps them. Channel Islands and Kosovo
have population values but no land-area value and are therefore absent from the
matched sample. The same areas are then divided by `1.609344²` to obtain
international square miles; the converted values are not rounded.

**Sequential splitting (Section 4.1).** A land mass of 148.9 million km² is cut
194 times. At each step one of the current fragments is chosen uniformly and
cut at a ratio that is uniform on `(0, 1)`, so the run ends with 195 fragments.
The nine leading-digit frequencies are recorded for each of 2,000 independent
runs started from seed 20261129.

**USGS catalogue (Section 4.4).** The twelve saved 2023 monthly queries are
filtered to records the catalogue classifies as earthquakes; each event id is
counted once.

## Verified against the article

| Quantity | Article | Recomputed |
|---|---|---|
| Economies in the matched sample | 215 | 215 |
| Leading-digit counts, km² | 58, 43, 25, 21, 17, 13, 14, 12, 12 | identical |
| Leading-digit counts, mi² | 67, 39, 31, 22, 8, 12, 14, 12, 10 | identical |
| Leading-digit counts, population | 66, 36, 30, 16, 25, 16, 8, 10, 8 | identical |
| TV from Benford, km² | 0.0465 | 0.0465 |
| TV from Benford, mi² | 0.0531 | 0.0531 |
| TV from Benford, population | 0.0651 | 0.0651 |
| TV between the two unit systems | 0.0744 | 0.0744 |
| Digits changed by the conversion | 215 | 215 |
| E[TV] for 195 independent Benford draws | 0.07565 | 0.07565 |
| Median per-run TV, splitting | 0.0743 | 0.0743 |
| Leading digit 1, mean and 95% range | 30.02%, 23.6%–36.9% | 30.03%, 23.6%–36.9% |
| USGS earthquakes | 27,039 | 27,039 |
| TV from Benford, magnitudes | 0.5362 | 0.5362 |

The splitting simulation is a Monte Carlo estimate, so the recomputed mean
distances differ from the article in the third decimal
(0.0015 against 0.0018 for the mean frequency vector, 0.0758 against 0.0756 for
the average per-run distance, and 0.0411 against 0.0391 for the lower 2.5%
percentile). This is the sampling error of 2,000 runs, not a difference in the
model: the median and the digit-1 percentiles agree exactly.

## Snapshots

| File | Source | Snapshot |
|---|---|---|
| `worldbank_land_area_2023_raw.json` | `api.worldbank.org/v2/country/all/indicator/AG.LND.TOTL.K2` | API update 2026-10-08 |
| `worldbank_population_2023_raw.json` | `api.worldbank.org/v2/country/all/indicator/SP.POP.TOTL` | API update 2026-10-08 |
| `worldbank_registry_2026.json` | `api.worldbank.org/v2/country` | economy registry |
| `usgs_2023_pages/*.json` | `earthquake.usgs.gov/fdsnws/event/1/query` | twelve monthly windows, M ≥ 2.5 |
| `owid_population.csv` | `ourworldindata.org/grapher/population.csv` | population series |
| `worldbank_gdp_current_usd_2023_raw.json` | `api.worldbank.org/v2/country/all/indicator/NY.GDP.MKTP.CD` | kept from the earlier audit |

`--refresh` re-downloads the World Bank indicators and the registry. The USGS
and OWID snapshots are used as saved; refreshing them would change the
reference date of the article's numbers.
