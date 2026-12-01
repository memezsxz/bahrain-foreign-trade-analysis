# Common tasks. Run from the project root, e.g. `make all`.

# Analysis notebooks, in order. 01_data_cleaning is excluded on purpose:
# its output (data/clean/bahrain_imports_exports.parquet) is committed.
NOTEBOOKS = 02_data_quality 03_trade_composition 04_trends_and_events \
            05_trading_partners 06_trade_balance 07_conflict_impact 08_presentation_charts

.PHONY: all notebooks site clean-data

all: notebooks site

# Re-run notebooks 02-08 in place (outputs are saved into the .ipynb files)
notebooks:
	cd books && for nb in $(NOTEBOOKS); do \
		echo "running $$nb"; \
		uv run jupyter nbconvert --to notebook --execute --inplace $$nb.ipynb || exit 1; \
	done

# Render the notebooks into docs/ (the GitHub Pages site)
site:
	uv run python books/scripts/build_site.py

# Rebuild the cleaned dataset from the raw CSVs (only needed when the raw data or cleaning changes)
clean-data:
	cd books && uv run jupyter nbconvert --to notebook --execute --inplace 01_data_cleaning.ipynb
