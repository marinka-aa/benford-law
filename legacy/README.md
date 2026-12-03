# Legacy materials

This folder keeps the earlier working folder of the article and the review
materials that came with it. Nothing here is needed to build the current
manuscript or to reproduce its numbers.

```
article/   the previous working folder: main.tex, its own code, the compiled
           PDF, the mathematical notes and the source documents
рецензия/   the review reports: a critical summary, a non-critical summary and
           the full report
```

The current manuscript is in `paper/` and its analysis in `analysis/`.

Two things changed when the project was reorganised:

- The raw API snapshots moved to `../analysis/data/raw`. The legacy script
  reads them from there when `BENFORD_DATA_ROOT` points at that folder.
- The legacy script does not filter World Bank aggregates, because the
  indicator rows carry no region information. Its outputs therefore cover 259
  rows instead of the 215 economies of the current article. The current
  pipeline in `../analysis/code/benford_analysis.py` matches the rows against
  the World Bank economy registry and reproduces the article exactly.
