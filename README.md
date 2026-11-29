# Bahrain Imports & Exports Analysis

Analysis of Bahrain's non-oil trade (imports, exports, re-exports) from 2019 to 2026, and how regional events affected it.

## Questions

- What does Bahrain trade, and with whom?
- How did trade change between 2025 and 2026?
- Which countries and commodity categories were hit hardest by regional events?
- How did trade with GCC countries compare to trade with non-GCC countries during the conflict?

## Project Structure

```
books/
├── 00_external_events.ipynb        # timeline of regional events
├── 01_combined_cleaning.ipynb      # clean + merge raw CSVs → parquet
├── 02_data_understanding.ipynb
├── 03_univariate_analysis.ipynb
├── 04_bivariate_analysis.ipynb
├── 05_multivariate_analysis.ipynb
├── 06_financial_analysis.ipynb
├── 07_event_analysis.ipynb
├── 08_preesentation_charts.ipynb   # final charts for the presentation
├── scripts/                        # cleaning function, mappings, plotly theme
├── slides/                         # presentation slides
├── data/                           # raw CSVs + data/clean/ outputs
└── media/presentation/             # exported chart PNGs
```

## Setup

Requires Python 3.12 and [uv](https://docs.astral.sh/uv/).

```bash
uv sync
uv run jupyter lab
```

Run the notebooks in order, starting with `01_combined_cleaning.ipynb`, which produces `data/clean/bahrain_imports_exports.parquet`.

## Tools

pandas, plotly, pyarrow, kaleido, Jupyter
