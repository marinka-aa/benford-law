# Benford's Law in Models and Land-Area Data

LaTeX source of the article *Benford's Law in Models and Land-Area Data*
by Marina Aleksandrova and Liliia Davletova (project advisor: Alexander Gasnikov).

The paper connects the fractional part of the decimal logarithm to powers of two,
random proportional growth and Arnold's model of territorial division and merger.
For a sequential splitting model it proves convergence in probability of the
first-digit frequencies to Benford's probabilities, and it measures how the
leading digits of World Bank land areas change when the same areas are expressed
in square kilometres and square miles.

## Structure

```
benford_law.tex        main document, preamble and section order
references.bib         bibliography (natbib / unsrtnat)
sections/
  01-introduction.tex          abstract, keywords, introduction
  02-logarithmic-circle.tex    leading digits on the logarithmic circle,
                               powers and factorials, random proportional growth,
                               Morrison's multiplication game
  03-partitioning.tex          Arnold's partitioning of the world, division and
                               merger, sequential splitting (Proposition 1 and proof)
  04-experiments.tex           numerical experiments: simulated partitions,
                               World Bank land area and population, USGS magnitudes
  05-discussion.tex            discussion, conclusion, availability, acknowledgments
figures/                rendered figure images
pdf/                    compiled article
```

## Build

```
pdflatex benford_law.tex
bibtex benford_law
pdflatex benford_law.tex
pdflatex benford_law.tex
```

or `latexmk -pdf benford_law.tex`.

The three `pgfplots` figures in Section 4 read their data from
`../analysis/results/worldbank_split_2026/`:

- `split_digit_variability.csv` (columns `digit, benford, mean_frequency, q025_error_minus, q975_error_plus`)
- `digit_frequencies.csv` (columns `digit, area_km2, area_sq_mi, benford`)
- `area_digit_transitions.csv` (columns `digit_km2, digit_sq_mi, count`)

These files belong to the companion `analysis/` project and must be present one
level above the paper directory for the figures to render.

## Data and code availability

Data snapshots, economy selection records, digit counts and analysis code:
<https://github.com/marinka-aa/benford-law>
