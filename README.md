# Benford's Law in Models and Land-Area Data

Source of the article *Benford's Law in Models and Land-Area Data* by
Marina Aleksandrova and Liliia Davletova (project advisor: Alexander Gasnikov).

The paper connects the fractional part of the decimal logarithm to powers of
two, random proportional growth and Arnold's model of territorial division and
merger. For a sequential splitting model it proves convergence in probability
of the first-digit frequencies to Benford's probabilities, and it measures how
the leading digits of World Bank land areas change when the same areas are
expressed in square kilometres and square miles.

## Layout

```
paper/       the manuscript
  benford_law.tex        main document, preamble and section order
  references.bib         bibliography (natbib / unsrtnat)
  sections/
    01-introduction.tex          abstract, keywords, introduction
    02-logarithmic-circle.tex    leading digits on the logarithmic circle,
                                 powers and factorials, random proportional
                                 growth, Morrison's multiplication game
    03-partitioning.tex          Arnold's partitioning of the world, division
                                 and merger, sequential splitting
                                 (Proposition 3.1 and its proof)
    04-experiments.tex           numerical experiments: simulated partitions,
                                 World Bank land area and population,
                                 USGS magnitudes
    05-discussion.tex            discussion, conclusion, availability,
                                 acknowledgments
  figures/                rendered figure images
  pdf/benford_law.pdf     compiled article
analysis/    reproducible analysis behind every number in the article
legacy/      earlier working folder and the review materials
```

The manuscript lives in `paper/` and the analysis in `analysis/` because the
three `pgfplots` figures in Section 4 read their data from
`../analysis/results/worldbank_split_2026/`.

## Build

```powershell
powershell -ExecutionPolicy Bypass -File .\analysis\code\build.ps1
```

or, from `paper/`:

```
pdflatex benford_law.tex
bibtex benford_law
pdflatex benford_law.tex
pdflatex benford_law.tex
```

The figures need the analysis results, so run the analysis first if the
repository was cloned without them:

```powershell
python .\analysis\code\benford_analysis.py
```

## Analysis

`analysis/README.md` documents the pipeline, the snapshots it reads and the
table that compares each recomputed number with the value printed in the
article. The World Bank cross-section, the sequential splitting simulation and
the USGS catalogue selection are all reproduced exactly.

## Data and code availability

Data snapshots, economy selection records, digit counts and analysis code:
<https://github.com/marinka-aa/benford-law>
