"""Build the GitHub Pages site: every notebook as a themed HTML page in docs/.

Run from the project root after re-running the notebooks:
    uv run python books/scripts/build_site.py

GitHub Pages: Settings -> Pages -> Deploy from a branch -> <branch> / docs
"""
import html
import json
import re
from pathlib import Path

from nbconvert import HTMLExporter
from pygments.formatters import HtmlFormatter

ROOT = Path(__file__).resolve().parents[2]
BOOKS = ROOT / "books"
DOCS = ROOT / "docs"

SITE_TITLE = "Bahrain Non-Oil Trade"
NOTEBOOKS = [
    ("01_data_cleaning", "Cleaning"),
    ("02_data_quality", "Data Quality"),
    ("03_trade_composition", "Composition"),
    ("04_trends_and_events", "Trends & Events"),
    ("05_trading_partners", "Partners"),
    ("06_trade_balance", "Trade Balance"),
    ("07_conflict_impact", "Conflict Impact"),
    ("08_presentation_charts", "Presentation"),
]

# Colours from scripts/plotly_theme.py, so the pages match the charts
CSS = """
:root {
  --cream: #FDF9E2; --ink: #231F20; --muted: #6E6A5F; --line: #E6E1C8;
  --red: #FC2834; --blue: #43AAC7; --orange: #FEA000; --green: #00AA59;
  --code-bg: #F6F1D6;
}
* { box-sizing: border-box; }
body {
  margin: 0; background: var(--cream); color: var(--ink);
  font: 16px/1.65 Inter, "Helvetica Neue", Arial, sans-serif;
}
a { color: var(--ink); text-decoration-color: var(--red); text-underline-offset: 3px; }

/* top navigation: a metro line with one station per notebook */
nav.top {
  position: sticky; top: 0; z-index: 10; background: var(--cream);
  border-bottom: 4px solid var(--red); padding: 10px 24px;
  display: flex; gap: 18px; align-items: center; flex-wrap: wrap;
}
nav.top .brand { font-family: "Archivo Black", "Arial Black", sans-serif; text-decoration: none; margin-right: 8px; white-space: nowrap; }
nav.top .stop { font-size: 14px; text-decoration: none; color: var(--muted); white-space: nowrap; }
nav.top .stop::before {
  content: ""; display: inline-block; width: 9px; height: 9px; margin-right: 6px;
  border-radius: 50%; border: 2px solid var(--ink); vertical-align: 1px;
}
nav.top .stop:hover, nav.top .stop.current { color: var(--ink); }
nav.top .stop.current::before { background: var(--red); border-color: var(--red); }

main { max-width: 1060px; margin: 0 auto; padding: 32px 24px 64px; }

h1, h2, h3 { font-family: "Archivo Black", "Arial Black", sans-serif; font-weight: 400; line-height: 1.2; }
h1 { font-size: 34px; margin: 8px 0 20px; }
h2 { font-size: 24px; margin-top: 48px; padding-top: 12px; border-top: 3px solid var(--ink); }
h3 { font-size: 19px; margin-top: 32px; }
.anchor-link { display: none; }

/* code */
.input_area { background: var(--code-bg); border-left: 4px solid var(--blue); border-radius: 4px; margin: 14px 0; }
.input_area pre { margin: 0; padding: 12px 16px; overflow-x: auto; font-size: 13.5px; line-height: 1.5; }
pre, code { font-family: "JetBrains Mono", Menlo, Consolas, monospace; font-variant-ligatures: none; }
p code, li code, td code { background: var(--code-bg); padding: 1px 5px; border-radius: 3px; font-size: 0.9em; }

/* outputs */
.output_area pre { margin: 8px 0; padding: 8px 12px; font-size: 13px; overflow-x: auto; color: var(--muted); }
.output_png img { max-width: 100%; height: auto; display: block; margin: 12px 0; border-radius: 4px; }
.output_html { overflow-x: auto; }

/* tables (DataFrames and markdown) */
table { border-collapse: collapse; margin: 14px 0; font-size: 14px; }
th, td { padding: 6px 12px; border-bottom: 1px solid var(--line); text-align: right; }
th { border-bottom: 2px solid var(--ink); text-align: left; }
.rendered_html td:first-child, .rendered_html th:first-child { text-align: left; }
.text_cell_render td, .text_cell_render th, main > table td, main > table th { text-align: left; }
.dataframe, .dataframe th, .dataframe td { border: none; border-bottom: 1px solid var(--line); }
.dataframe thead th { border-bottom: 2px solid var(--ink); }
tbody tr:hover { background: var(--code-bg); }

/* findings sections stand out */
.findings { border-left: 6px solid var(--green); padding: 4px 0 4px 18px; }

/* previous / next */
nav.pager { display: flex; justify-content: space-between; gap: 16px; margin-top: 56px; padding-top: 18px; border-top: 3px solid var(--ink); }
nav.pager a { text-decoration: none; font-family: "Archivo Black", "Arial Black", sans-serif; }

/* index page */
.cards { list-style: none; padding: 0; display: grid; gap: 14px; }
.cards li { border-left: 6px solid var(--red); background: #FFFDF0; padding: 14px 18px; border-radius: 4px; }
.cards li:nth-child(4n+2) { border-color: var(--blue); }
.cards li:nth-child(4n+3) { border-color: var(--orange); }
.cards li:nth-child(4n+4) { border-color: var(--green); }
.cards a { font-family: "Archivo Black", "Arial Black", sans-serif; font-size: 18px; text-decoration: none; }
.cards p { margin: 6px 0 0; color: var(--muted); }
footer { color: var(--muted); font-size: 13px; text-align: center; padding: 24px; }

/* keep wide content inside the page on small screens */
.cell, .input, .output_wrapper, .output_area, .output_subarea, .input_area { min-width: 0; max-width: 100%; }
.input_area, .output_subarea, .text_cell_render table, main > table { overflow-x: auto; }
.text_cell_render table, main > table { display: block; }
@media (max-width: 700px) {
  nav.top { flex-wrap: nowrap; overflow-x: auto; padding: 10px 16px; }
  main { padding: 20px 16px 48px; }
  h1 { font-size: 26px; }
  h2 { font-size: 20px; }
}
"""

PAGE = """<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title} · {site}</title>
<link rel="preconnect" href="https://fonts.googleapis.com">
<link href="https://fonts.googleapis.com/css2?family=Archivo+Black&family=Inter:wght@400;600&display=swap" rel="stylesheet">
<style>{css}{pygments}
.highlight {{ background: transparent; }}</style>
</head>
<body>
{nav}
<main>
{body}
{pager}
</main>
<footer>Research by Maryam Fadhel &amp; Batool Alsayed · Data: Bahrain Open Data Portal, Information &amp; eGovernment Authority (iGA)</footer>
</body>
</html>
"""


def nav_bar(current=None):
    links = [f'<a class="brand" href="index.html">{SITE_TITLE}</a>']
    for name, label in NOTEBOOKS:
        cls = "stop current" if name == current else "stop"
        links.append(f'<a class="{cls}" href="{name}.html">{label}</a>')
    return '<nav class="top">' + "".join(links) + "</nav>"


def pager(i):
    prev_link = next_link = "<span></span>"
    if i > 0:
        name, label = NOTEBOOKS[i - 1]
        prev_link = f'<a href="{name}.html">← {label}</a>'
    if i < len(NOTEBOOKS) - 1:
        name, label = NOTEBOOKS[i + 1]
        next_link = f'<a href="{name}.html">{label} →</a>'
    return f'<nav class="pager">{prev_link}{next_link}</nav>'


def notebook_summary(path):
    """Title (first H1) and objective (first paragraph after it) of a notebook."""
    nb = json.loads(path.read_text())
    first = "".join(nb["cells"][0]["source"])
    title = re.search(r"^# (.+)$", first, re.M).group(1)
    objective = re.search(r"\*\*(?:Objective|Research question)\.\*\* (.+)", first)
    return title, objective.group(1) if objective else ""


def build():
    DOCS.mkdir(exist_ok=True)
    pygments_css = HtmlFormatter(style="friendly").get_style_defs(".highlight")

    exporter = HTMLExporter(template_name="basic")
    exporter.exclude_input_prompt = True
    exporter.exclude_output_prompt = True

    cards = []
    for i, (name, label) in enumerate(NOTEBOOKS):
        path = BOOKS / f"{name}.ipynb"
        body, _ = exporter.from_filename(str(path))
        # mark the Findings section so it can be highlighted
        body = body.replace('<div class="text_cell_render border-box-sizing rendered_html">\n<h2 id="Findings"',
                            '<div class="text_cell_render border-box-sizing rendered_html findings">\n<h2 id="Findings"')
        title, objective = notebook_summary(path)
        page = PAGE.format(title=html.escape(title), site=SITE_TITLE, css=CSS, pygments=pygments_css,
                           nav=nav_bar(name), body=body, pager=pager(i))
        (DOCS / f"{name}.html").write_text(page)
        cards.append(f'<li><a href="{name}.html">{html.escape(title)}</a><p>{html.escape(objective)}</p></li>')
        print("wrote", f"docs/{name}.html")

    index_body = f"""
<h1>Bahrain's Non-Oil Trade and the 2026 Regional Conflict</h1>
<p>Analysis of Bahrain's imports, domestic exports and re-exports from January 2021 to September 2026,
and of how the 2026 regional conflict (the blockage of the Strait of Hormuz) affected trading partners,
commodities and supply relationships. The main comparison is February–September 2026 against the same months of 2025.</p>
<h2>Key findings</h2>
<table>
<tr><th>Figure</th><th>Meaning</th></tr>
<tr><td><b>55.7%</b></td><td>Imports' share of non-oil trade value before the conflict (Feb–Sep 2025)</td></tr>
<tr><td><b>−26.3%</b></td><td>Change in total non-oil trade, Feb–Sep 2026 vs 2025</td></tr>
<tr><td><b>+21.7% / −35.4%</b></td><td>Imports from GCC partners vs from all other partners</td></tr>
<tr><td><b>+0.3% / −47.5%</b></td><td>Domestic exports to the GCC vs to all other markets</td></tr>
<tr><td><b>23.4%</b></td><td>Share of imports in six products that each relied on one country for at least 60%</td></tr>
<tr><td><b>95% → 56%</b></td><td>Australia's share of alumina imports, as new suppliers stepped in</td></tr>
</table>
<h2>Notebooks</h2>
<ul class="cards">{''.join(cards)}</ul>
"""
    (DOCS / "index.html").write_text(PAGE.format(title="Home", site=SITE_TITLE, css=CSS, pygments=pygments_css,
                                                 nav=nav_bar(), body=index_body, pager=""))
    (DOCS / ".nojekyll").write_text("")   # serve files as-is, no Jekyll processing
    print("wrote docs/index.html")


if __name__ == "__main__":
    build()
