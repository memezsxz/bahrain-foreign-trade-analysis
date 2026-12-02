# Bahrain Non-Oil Trade and the 2026 Regional Conflict

Analysis of Bahrain's non-oil trade (imports, domestic exports and re-exports), January 2021 – September 2026, and of how the 2026 regional conflict (the blockage of the Strait of Hormuz) affected trading partners, commodities and supply relationships.

**Research by [Maryam Fadhel](https://www.linkedin.com/in/dev-maryam-fadhel/) & [Batool Alsayed](https://www.linkedin.com/in/batool-yusuf-894056301/).** Data: Bahrain Open Data Portal, Information & eGovernment Authority (iGA).

**🌐 Website: [bahrain-trade.projects.memef.dev](https://bahrain-trade.projects.memef.dev)** – all notebooks with interactive charts, plus a download of the cleaned dataset.

## Research question

The 2026 regional conflict raised concerns about Bahrain's supply-chain resilience. This study compares **Jan–Sep 2025 vs 2026 (YoY)**, split into Jan–Feb (before the Strait of Hormuz blockade) and Mar–Sep (since it began), to identify the most affected commodities, trading partners and potential supply-chain vulnerabilities. The GCC vs rest-of-world recovery is tracked as monthly YoY change, October 2025 – September 2026.

All percentages and "m" figures are declared trade value in BHD (`price_bhd`), not counts or weight, so changes reflect both quantities and prices. The GCC is defined by country code (AE, SA, KW, OM, QA). Blockade dates and sources are in notebook 07.

## Key findings

| | |
|---|---|
| **55.5%** | Imports' share of non-oil trade value before the conflict (Jan–Sep 2025) |
| **−23.1%** | Change in total non-oil trade value, Jan–Sep 2025 vs 2026 (YoY): +1.8% in Jan–Feb, −30.2% in Mar–Sep |
| **+26.2% / −31.9%** | Import value from GCC partners vs from the rest of the world (Mar–Sep: +17.2% / −39.5%; the GCC rise started in late 2025) |
| **−2.4% / −41.9%** | Domestic export value to the GCC vs to the rest of the world |
| **+34.9% / −14.9%** | September 2026 import value vs September 2025: GCC vs rest of the world |
| **21.6%** | Share of imports in six raw materials processed for export (alumina, iron ore, petroleum coke ×2, pitch coke, aluminium fluoride) |
| **25.6%** | Share of imports in the five largest products that relied on one country for ≥ 60% (alumina, iron ore, gold jewellery, gold ingots, smartphones) |
| **96% → 64%** | Australia's share of alumina imports; new suppliers replaced about a quarter of Australia's loss |

Full results, with method and limitations, are in `books/07_conflict_impact.ipynb`.

## Notebooks

Run in order. Every notebook ends with a **Findings** section.

| # | Notebook | Question |
|---|---|---|
| 01 | `01_data_cleaning.ipynb` | Combine and standardise the iGA source files into one dataset |
| 02 | `02_data_quality.ipynb` | Structure, coverage, invalid values and value distribution |
| 03 | `03_trade_composition.ipynb` | What does Bahrain trade? (trade types, categories, products) |
| 04 | `04_trends_and_events.ipynb` | Monthly trends, seasonality and external events |
| 05 | `05_trading_partners.ipynb` | With whom? (partners, concentration, GCC vs non-GCC) |
| 06 | `06_trade_balance.ipynb` | Trade balance, coverage ratio and growth |
| 07 | `07_conflict_impact.ipynb` | **Impact of the 2026 conflict** (main analysis) |
| 08 | `08_presentation_charts.ipynb` | Rebuilds every chart in the carousel from the data |

## Project structure

```
books/
├── 01_ … 08_*.ipynb          # analysis notebooks (run in order)
├── scripts/
│   ├── analysis.py           # paths, GCC list, study window, compare_years()
│   ├── cleaning_function.py  # source-file cleaning helpers
│   ├── mappings.py           # Arabic months, country and commodity name mappings
│   ├── plotly_theme.py       # "metro" chart theme matching the slides
│   └── build_site.py         # renders the notebooks into docs/ for GitHub Pages
Makefile                       # make notebooks / site / all / clean-data
.github/workflows/pages.yml    # CI: run notebooks, build and deploy the site
├── data/                     # raw iGA CSVs; data/clean/ holds the cleaned parquet
└── media/presentation/       # carousel chart PNGs written by notebook 08
docs/                          # generated site (not committed; built by `make site` / CI)
slides/
├── We_Rely_on_Imports_Research.pdf   # carousel (final presentation)
└── Bahrain Exports Imports.pdf        # earlier slide deck
```

## Setup

Requires Python 3.12 and [uv](https://docs.astral.sh/uv/).

```bash
uv sync
cd books
uv run jupyter lab
```

Start JupyterLab from `books/` (or open the notebooks from there) so that `from scripts…` imports resolve. `01_data_cleaning.ipynb` regenerates `data/clean/bahrain_imports_exports.parquet`. The other notebooks only read it.

### Common commands

| Command | What it does |
|---|---|
| `make notebooks` | Re-runs notebooks 02–08 in order (outputs saved into the files) |
| `make site` | Renders the notebooks into `docs/` (open `docs/index.html` to preview) |
| `make all` | Both of the above |
| `make serve` | Builds the site and previews it at http://localhost:8000 |
| `make clean-data` | Re-runs `01_data_cleaning` to rebuild the parquet. Only needed when the raw data or the cleaning changes. |

### Website (GitHub Pages)

Every push to `master` (and, temporarily, `fix`) triggers `.github/workflows/pages.yml`, which re-runs notebooks 02–08, renders them as themed web pages and publishes the site. `docs/` is generated and not committed.

The site also has a **Data** page where visitors can download the cleaned dataset (Parquet, or zipped CSV), with a column dictionary.

One-time setup: repository **Settings → Pages → Build and deployment → Source: GitHub Actions**. The site is served at **https://bahrain-trade.projects.memef.dev** (custom domain: a `CNAME` record to `memezsxz.github.io`, set under Settings → Pages → Custom domain). If a notebook fails, the workflow fails and the previous site stays online.

### Viewing charts on GitHub

`use_metro()` in `scripts/plotly_theme.py` stores every figure twice: as an interactive Plotly figure (used by JupyterLab) and as a static PNG (shown on GitHub, which cannot run Plotly's JavaScript). Before committing, use **Kernel → Restart Kernel and Run All Cells** so that every output is saved.

The carousel fonts are Archivo Black and Inter. Install them for exact typography in exported PNGs. Otherwise Arial Black and Helvetica are used.

## Tools

pandas, plotly, kaleido, pyarrow, JupyterLab

## AI use

- The Plotly theme and the carousel chart layouts were generated with AI to match the slide template.
- AI assisted with the mapping dictionaries, chart finishing and the reorganisation of the notebooks.
