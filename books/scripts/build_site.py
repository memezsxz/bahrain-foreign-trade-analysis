"""Build the GitHub Pages site: every notebook as a themed HTML page in docs/.

Run from the project root after re-running the notebooks:
    uv run python books/scripts/build_site.py

Published by .github/workflows/pages.yml (Settings -> Pages -> Source: GitHub Actions).
"""
import html
import json
import os
import re
import shutil
import subprocess
import zipfile
from pathlib import Path

import pandas as pd

import nbformat
from nbconvert import HTMLExporter
from plotly.offline import get_plotlyjs_version
from pygments.formatters import HtmlFormatter

ROOT = Path(__file__).resolve().parents[2]
BOOKS = ROOT / "books"
DOCS = ROOT / "docs"
CLEAN_PARQUET = BOOKS / "data" / "clean" / "bahrain_imports_exports.parquet"

# Column dictionary for the cleaned dataset (shown on the Data page)
COLUMNS = [
    ("year", "integer", "Calendar year of the record (2021–2026)"),
    ("month", "integer", "Calendar month, 1–12"),
    ("date", "date", "First day of the record's month"),
    ("trade_type", "text", "<code>import</code>, <code>export</code> (domestic export) or <code>re-export</code>"),
    ("commodity_no", "integer", "8-digit national commodity code (the first two digits are the HS chapter)"),
    ("commodity_name", "text", "Commodity description (upper case)"),
    ("commodity_category", "text", "HS-section category derived from the chapter (16 groups)"),
    ("country_code", "text", "ISO 3166-1 alpha-2 code of the trading partner"),
    ("country_name", "text", "Trading partner name (upper case)"),
    ("price_bhd", "number", "Declared value in Bahraini dinars (BHD)"),
    ("weight_kg", "number", "Net weight in kilograms"),
]

SITE_TITLE = "Bahrain Non-Oil Trade"
REPO = "https://github.com/memezsxz/bahrain-foreign-trade-analysis"


def current_branch():
    """Branch being published: set by GitHub Actions, otherwise the local git branch."""
    if os.environ.get("GITHUB_REF_NAME"):
        return os.environ["GITHUB_REF_NAME"]
    result = subprocess.run(["git", "rev-parse", "--abbrev-ref", "HEAD"], capture_output=True, text=True)
    return result.stdout.strip() or "master"


REPO_URL = f"{REPO}/tree/{current_branch()}"   # the sidebar's GitHub link opens this branch
GITHUB_ICON = (  # GitHub mark (Octicons), inline so it needs no external file
    '<svg viewBox="0 0 16 16" width="22" height="22" aria-hidden="true" fill="currentColor"><path d="M8 0c4.42 0 8 '
    '3.58 8 8a8.013 8.013 0 0 1-5.45 7.59c-.4.08-.55-.17-.55-.38 0-.27.01-1.13.01-2.2 0-.75-.25-1.23-.54-1.48 '
    '1.78-.2 3.65-.88 3.65-3.95 0-.88-.31-1.59-.82-2.15.08-.2.36-1.02-.08-2.12 0 0-.67-.22-2.2.82-.64-.18-1.32-.27'
    '-2-.27-.68 0-1.36.09-2 .27-1.53-1.03-2.2-.82-2.2-.82-.44 1.1-.16 1.92-.08 2.12-.51.56-.82 1.28-.82 2.15 0 3.06 '
    '1.86 3.75 3.64 3.95-.23.2-.44.55-.51 1.07-.46.21-1.61.55-2.33-.66-.15-.24-.6-.83-1.23-.82-.67.01-.27.38.01.53'
    '.34.19.73.9.82 1.13.16.45.68 1.31 2.69.94 0 .67.01 1.3.01 1.49 0 .21-.15.45-.55.38A7.995 7.995 0 0 1 0 8c0-4.42 '
    '3.58-8 8-8Z"></path></svg>'
)

# (name, GitHub profile, LinkedIn profile). The name links to LinkedIn when it is set,
# otherwise to GitHub; a small GitHub icon always follows the name.
AUTHORS = [
    ("Maryam Fadhel", "https://github.com/memezsxz", "https://www.linkedin.com/in/dev-maryam-fadhel/"),
    ("Batool Alsayed", "https://github.com/BatoolAlsayed1", "https://www.linkedin.com/in/batool-yusuf-894056301/"),
]


def author_link(name, github, linkedin, icon=False):
    link = f'<a href="{linkedin or github}">{name}</a>'
    if icon:
        small_icon = GITHUB_ICON.replace('width="22" height="22"', 'width="15" height="15"')
        link += f' <a class="gh" href="{github}" title="{name} on GitHub" aria-label="{name} on GitHub">{small_icon}</a>'
    return link


AUTHOR_LINKS = " &amp; ".join(author_link(*a) for a in AUTHORS)                       # footer
AUTHOR_LIST = "".join(f"<span>{author_link(*a, icon=True)}</span>" for a in AUTHORS)  # sidebar
# (file name, nav label, line colour). Like a metro map, every notebook is its own coloured line;
# the colours are the chart theme's (scripts/plotly_theme.py).
INK, RED, BLUE, ORANGE, GREEN, DARKBLUE = "#231F20", "#FC2834", "#43AAC7", "#FEA000", "#00AA59", "#3266A6"
NOTEBOOKS = [
    ("01_data_cleaning", "Cleaning", INK),
    ("02_data_quality", "Data Quality", BLUE),
    ("03_trade_composition", "Composition", ORANGE),
    ("04_trends_and_events", "Trends & Events", GREEN),
    ("05_trading_partners", "Partners", DARKBLUE),
    ("06_trade_balance", "Trade Balance", ORANGE),
    ("07_conflict_impact", "Conflict Impact", RED),
    ("08_presentation_charts", "Presentation", GREEN),
]
DATA_PAGE = ("data", "Data", DARKBLUE)
HOME_COLOR = RED

# Colours from scripts/plotly_theme.py, so the pages match the charts
CSS = """
:root {
  --cream: #FDF9E2; --paper: #FFFDF0; --ink: #231F20; --muted: #6E6A5F; --line: #E6E1C8;
  --red: #FC2834; --blue: #43AAC7; --orange: #FEA000; --green: #00AA59;
  --code-bg: #F6F1D6;
  --accent: var(--red);          /* set per page: the notebook's line colour */
  --sidebar: 230px;
}
* { box-sizing: border-box; }
body {
  margin: 0; background: var(--cream); color: var(--ink);
  font: 16px/1.65 Inter, "Helvetica Neue", Arial, sans-serif;
  padding-left: var(--sidebar);   /* room for the navigation sidebar */
}
a { color: var(--ink); text-decoration-color: var(--accent); text-underline-offset: 3px; }

/* ---------- left sidebar navigation: one entry per notebook, marked with its line colour ---------- */
nav.side {
  position: fixed; top: 0; left: 0; bottom: 0; width: var(--sidebar); z-index: 10; overflow-y: auto;
  background: var(--cream); border-right: 5px solid var(--accent); padding: 24px 16px;
  display: flex; flex-direction: column; gap: 4px;
}
nav.side .brand {
  font-family: "Archivo Black", "Arial Black", sans-serif; font-size: 18px; line-height: 1.2;
  text-decoration: none; margin: 0 0 18px 4px;
}
nav.side .stops { display: flex; flex-direction: column; gap: 4px; }
nav.side .menu-toggle { display: none; }
nav.side .stop {
  display: block; padding: 7px 12px; border-left: 5px solid var(--c); border-radius: 4px;
  font-size: 14px; text-decoration: none; color: var(--muted);
}
nav.side .stop:hover { background: var(--code-bg); color: var(--ink); }
nav.side .stop.current { background: var(--paper); color: var(--ink); font-weight: 600; }

/* credits pinned to the bottom of the sidebar */
nav.side .credits {
  margin-top: auto; padding: 16px 4px 0; border-top: 1px solid var(--line);
  font-size: 12.5px; line-height: 1.5; color: var(--muted);
}
nav.side .credits b { display: block; margin-top: 4px; color: var(--ink); font-weight: 600; font-size: 15px; line-height: 1.6; }
nav.side .credits b span { display: block; }
nav.side .credits b a { color: var(--ink); text-decoration-color: var(--accent); }
nav.side .credits .gh { display: inline-block; vertical-align: -1px; margin-left: 3px; color: var(--muted); }
nav.side .credits b a:hover { color: var(--accent); }
nav.side .repo {
  display: flex; align-items: center; gap: 6px; margin-top: 14px; padding-top: 12px;
  border-top: 1px solid var(--line);   /* divider between the authors and the repo link */
  color: var(--muted); text-decoration: none; font-size: 12px;
}
nav.side .repo:hover { color: var(--accent); }

main { max-width: 1040px; margin: 0 auto; padding: 36px 40px 64px; }
h1, h2, h3 { font-family: "Archivo Black", "Arial Black", sans-serif; font-weight: 400; line-height: 1.2; }
h1 { font-size: 34px; margin: 8px 0 20px; }
h2 { font-size: 24px; margin-top: 56px; padding-top: 14px; border-top: 3px solid var(--accent); }
h3 { font-size: 19px; margin-top: 32px; }
.anchor-link { display: none; }

/* ---------- code ---------- */
.input_area { background: var(--code-bg); border-left: 5px solid var(--accent); border-radius: 6px; margin: 16px 0; }
.input_area pre { margin: 0; padding: 12px 16px; overflow-x: auto; font-size: 13.5px; line-height: 1.5; }
pre, code { font-family: "JetBrains Mono", Menlo, Consolas, monospace; font-variant-ligatures: none; }
p code, li code, td code { background: var(--code-bg); padding: 1px 5px; border-radius: 3px; font-size: 0.9em; }

/* ---------- text output: printed results on a "ticket" ---------- */
.output_text pre {
  position: relative; margin: 10px 0; padding: 26px 16px 12px; font-size: 13px; overflow-x: auto; color: var(--ink);
  background: var(--paper); border: 1.5px dashed #CFC8A8; border-radius: 8px;
}
.output_text pre::before {
  content: "OUTPUT"; position: absolute; top: 7px; left: 16px;
  font: 600 10px/1 Inter, sans-serif; letter-spacing: 0.14em; color: var(--muted);
}

/* ---------- charts: framed like station signs ---------- */
.output_png img {
  max-width: 100%; height: auto; display: block; margin: 16px 0;
  border: 1px solid var(--line); border-top: 6px solid var(--accent); border-radius: 8px;
  box-shadow: 0 10px 24px -18px rgba(35, 31, 32, 0.45);
}
.plotly-chart {
  width: 100%; margin: 16px 0; background: var(--cream);
  border: 1px solid var(--line); border-top: 6px solid var(--accent); border-radius: 8px; overflow: hidden;
  box-shadow: 0 10px 24px -18px rgba(35, 31, 32, 0.45);
}
.output_html { overflow-x: auto; }

/* ---------- tables (DataFrames and markdown) ---------- */
table {
  border-collapse: separate; border-spacing: 0; margin: 16px auto; font-size: 14px;   /* centred on the page */
  background: var(--paper); border: 1px solid var(--line); border-radius: 8px; overflow: hidden;
}
th, td { padding: 7px 14px; border-bottom: 1px solid var(--line); text-align: left; }
thead th { border-bottom: 3px solid var(--accent); text-align: left; }
tbody tr:nth-child(even) { background: rgba(35, 31, 32, 0.035); }
tbody tr:last-child td, tbody tr:last-child th { border-bottom: none; }
tbody th { font-weight: 600; text-align: left; }
/* pandas embeds ".dataframe thead th { text-align: right }" in each output; keep everything left-aligned */
.dataframe th, .dataframe td { text-align: left !important; }
tbody tr:hover { background: var(--code-bg); }
.dataframe { border: 1px solid var(--line); }
.dataframe th, .dataframe td { border-left: none; border-right: none; border-top: none; }
.output_html td, .output_html th { white-space: nowrap; }

/* ---------- findings: a card in the page's line colour ---------- */
.findings {
  background: var(--paper); border: 2px solid var(--accent); border-left-width: 10px; border-radius: 12px;
  padding: 2px 26px 14px; margin: 24px 0;
}
.findings h2 { margin-top: 22px; border-top: none; padding-top: 0; }

/* ---------- previous / next ---------- */
nav.pager { display: flex; justify-content: space-between; gap: 16px; margin-top: 56px; padding-top: 18px; border-top: 3px solid var(--ink); }
nav.pager a { text-decoration: none; font-family: "Archivo Black", "Arial Black", sans-serif; }
nav.pager .dot { display: inline-block; width: 5px; height: 18px; border-radius: 2px; background: var(--c); margin: 0 10px; vertical-align: -3px; }

/* ---------- index page ---------- */
.cards { list-style: none; padding: 0; display: grid; gap: 14px; }
.cards li { border-left: 8px solid var(--c); background: var(--paper); padding: 14px 18px; border-radius: 6px; }
.cards a { font-family: "Archivo Black", "Arial Black", sans-serif; font-size: 18px; text-decoration: none; }
.cards p { margin: 6px 0 0; color: var(--muted); }

/* ---------- data page ---------- */
.downloads { display: flex; gap: 14px; flex-wrap: wrap; margin: 18px 0; }
.download {
  display: inline-block; padding: 12px 20px; border-radius: 6px; text-decoration: none;
  background: var(--ink); color: var(--cream); font-family: "Archivo Black", "Arial Black", sans-serif;
}
.download small { display: block; font-family: Inter, sans-serif; font-size: 12px; opacity: 0.8; }
.download.alt { background: var(--red); }
footer { color: var(--muted); font-size: 13px; text-align: center; padding: 24px 40px; }

/* ---------- keep wide content inside the page ---------- */
.cell, .input, .output_wrapper, .output_area, .output_subarea, .input_area { min-width: 0; max-width: 100%; }
.input_area, .output_subarea, .text_cell_render table, main > table { overflow-x: auto; }
.text_cell_render table, main > table { display: block; width: fit-content; max-width: 100%; }
/* small screens: the sidebar becomes a top bar with a menu button */
@media (max-width: 900px) {
  body { padding-left: 0; }
  nav.side {
    position: sticky; bottom: auto; width: auto; max-height: 100vh; overflow-y: auto;
    flex-direction: row; flex-wrap: wrap; align-items: center; justify-content: space-between; gap: 10px;
    padding: 10px 16px; border-right: none; border-bottom: 5px solid var(--accent);
  }
  nav.side .brand { margin: 0; font-size: 15px; }
  nav.side .menu-toggle {
    display: inline-flex; align-items: center; gap: 8px; cursor: pointer;
    padding: 7px 12px; border: 2px solid var(--ink); border-radius: 6px; background: var(--paper);
    font: 600 14px/1 Inter, sans-serif; color: var(--ink);
  }
  nav.side .menu-toggle .bar { width: 5px; height: 16px; border-radius: 2px; background: var(--accent); }
  nav.side .menu-toggle .chevron { transition: transform 0.2s; }
  nav.side.open .menu-toggle .chevron { transform: rotate(180deg); }
  nav.side .stops, nav.side .credits { display: none; width: 100%; }
  nav.side.open .stops { display: flex; padding-top: 6px; }
  nav.side.open .credits { display: block; margin: 6px 0 4px; }
  nav.side .stop { padding: 11px 14px; font-size: 15px; }
  main { padding: 20px 16px 48px; }
  .findings { padding: 2px 16px 12px; }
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
<link rel="icon" type="image/svg+xml" href="favicon.svg">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link href="https://fonts.googleapis.com/css2?family=Archivo+Black&family=Inter:wght@400;600&display=swap" rel="stylesheet">
<style>{css}{pygments}
.highlight {{ background: transparent; }}</style>
{head_extra}
</head>
<body style="--accent: {accent}">
{nav}
<main>
{body}
{pager}
</main>
<footer>Research by {authors} · Data: Bahrain Open Data Portal, Information &amp; eGovernment Authority (iGA)</footer>
{body_extra}
</body>
</html>
"""


def nav_bar(current=None):
    pages = NOTEBOOKS + [DATA_PAGE]
    current_label = next((label for name, label, _ in pages if name == current), "Home")
    links = [
        f'<a class="brand" href="index.html">{SITE_TITLE}</a>',
        # phones only: shows the current page and opens the full list
        f'<button class="menu-toggle" type="button" aria-expanded="false" aria-controls="site-pages">'
        f'<span class="bar"></span>{current_label}<span class="chevron">▾</span></button>',
        '<div class="stops" id="site-pages">',
    ]
    for name, label, color in pages:
        cls = "stop current" if name == current else "stop"
        links.append(f'<a class="{cls}" style="--c: {color}" href="{name}.html">{label}</a>')
    links.append("</div>")
    links.append(
        '<div class="credits">'
        f'<div class="made-by">Made by<b>{AUTHOR_LIST}</b></div>'
        f'<a class="repo" href="{REPO_URL}" title="View the code on GitHub" aria-label="GitHub repository">'
        f'{GITHUB_ICON.replace("width=\"22\" height=\"22\"", "width=\"16\" height=\"16\"")}<span>GitHub repository</span></a>'
        '</div>'
    )
    toggle = ("<script>document.querySelector('.menu-toggle').addEventListener('click', function () {"
              "var nav = this.closest('nav'); nav.classList.toggle('open');"
              "this.setAttribute('aria-expanded', nav.classList.contains('open'));});</script>")
    return '<nav class="side">' + "".join(links) + "</nav>" + toggle


def pager(i):
    prev_link = next_link = "<span></span>"
    if i > 0:
        name, label, color = NOTEBOOKS[i - 1]
        prev_link = f'<a style="--c: {color}" href="{name}.html">←<span class="dot"></span>{label}</a>'
    if i < len(NOTEBOOKS) - 1:
        name, label, color = NOTEBOOKS[i + 1]
        next_link = f'<a style="--c: {color}" href="{name}.html">{label}<span class="dot"></span>→</a>'
    return f'<nav class="pager">{prev_link}{next_link}</nav>'


def notebook_summary(path):
    """Title (first H1) and objective (first paragraph after it) of a notebook."""
    nb = json.loads(path.read_text())
    first = "".join(nb["cells"][0]["source"])
    title = re.search(r"^# (.+)$", first, re.M).group(1)
    objective = re.search(r"\*\*(?:Objective|Research question)\.\*\* (.+)", first)
    return title, objective.group(1) if objective else ""


# Favicon: the Bahrain flag (red with a white serrated band of five points), drawn as SVG
# rather than the 🇧🇭 emoji, because Windows has no flag emoji and would show "BH" instead.
FAVICON_SVG = """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 100 100">
  <clipPath id="r"><rect x="0" y="20" width="100" height="60" rx="8"/></clipPath>
  <g clip-path="url(#r)">
    <rect x="0" y="20" width="100" height="60" fill="#CE1126"/>
    <polygon fill="#FFFFFF" points="0,20 25,20 40,26 25,32 40,38 25,44 40,50 25,56 40,62 25,68 40,74 25,80 0,80"/>
  </g>
</svg>
"""


# ---------- interactive charts ----------
# The notebooks store every figure twice: Plotly JSON (interactive) and a PNG (for GitHub).
# On the site the PNG is swapped for the interactive chart, drawn by plotly.js in the browser.
PLOTLY_MIME = "application/vnd.plotly.v1+json"
PLOTLY_JS = f'<script src="https://cdn.plot.ly/plotly-{get_plotlyjs_version()}.min.js" charset="utf-8"></script>'

# Runs once per page: draws every chart, letting it fill the page width (the notebooks use a fixed 1000 px)
PLOTLY_INIT = """<script>
document.querySelectorAll(".plotly-chart").forEach(function (el) {
  var fig = JSON.parse(document.getElementById(el.id + "-data").textContent);
  fig.layout.width = undefined;
  fig.layout.autosize = true;
  if (el.clientWidth < 700) {   // phones: smaller title and margins so nothing is cut off
    fig.layout.title = Object.assign({}, fig.layout.title);
    fig.layout.title.font = Object.assign({}, fig.layout.title.font, {size: 15});
    fig.layout.margin = {l: 50, r: 12, t: 110, b: 50};
  }
  Plotly.newPlot(el, fig.data, fig.layout, {responsive: true, displaylogo: false});
});
</script>"""


def use_interactive_charts(nb):
    """Replace each figure's outputs with a placeholder div plus its JSON; returns the number of charts."""
    count = 0
    for cell in nb.cells:
        for output in cell.get("outputs", []):
            data = output.get("data", {})
            if PLOTLY_MIME not in data:
                continue
            count += 1
            fig = data[PLOTLY_MIME]
            height = fig.get("layout", {}).get("height") or 600
            chart_id = f"chart-{count}"
            fig_json = json.dumps(fig).replace("</", "<\\/")   # safe inside a <script> tag
            output["data"] = {"text/html": (
                f'<div class="plotly-chart" id="{chart_id}" style="height: {height}px"></div>'
                f'<script type="application/json" id="{chart_id}-data">{fig_json}</script>'
            )}
            output["metadata"] = {}
    return count


def build():
    DOCS.mkdir(exist_ok=True)
    pygments_css = HtmlFormatter(style="friendly").get_style_defs(".highlight")

    exporter = HTMLExporter(template_name="basic")
    exporter.exclude_input_prompt = True
    exporter.exclude_output_prompt = True

    cards = []
    for i, (name, label, color) in enumerate(NOTEBOOKS):
        path = BOOKS / f"{name}.ipynb"
        nb = nbformat.read(path, as_version=4)
        has_charts = use_interactive_charts(nb) > 0
        body, _ = exporter.from_notebook_node(nb)
        # show the Findings and Limitations sections as cards
        for section in ("Findings", "Limitations"):
            body = body.replace(f'<div class="text_cell_render border-box-sizing rendered_html">\n<h2 id="{section}"',
                                f'<div class="text_cell_render border-box-sizing rendered_html findings">\n<h2 id="{section}"')
        title, objective = notebook_summary(path)
        page = PAGE.format(head_extra=PLOTLY_JS if has_charts else "", body_extra=PLOTLY_INIT if has_charts else "",
                           authors=AUTHOR_LINKS, title=html.escape(title), site=SITE_TITLE, css=CSS, pygments=pygments_css,
                           accent=color, nav=nav_bar(name), body=body, pager=pager(i))
        (DOCS / f"{name}.html").write_text(page)
        cards.append(f'<li style="--c: {color}"><a href="{name}.html">{html.escape(title)}</a><p>{html.escape(objective)}</p></li>')
        print("wrote", f"docs/{name}.html")

    index_body = f"""
<h1>Bahrain's Non-Oil Trade and the 2026 Regional Conflict</h1>
<p>Analysis of Bahrain's imports, domestic exports and re-exports from January 2021 to September 2026,
and of how the 2026 regional conflict (the blockage of the Strait of Hormuz) affected trading partners,
commodities and supply relationships.</p>
<h2>Periods and units</h2>
<table>
<thead><tr><th>Comparison</th><th>Period</th></tr></thead>
<tr><td>Main comparison</td><td>Jan–Sep 2025 vs 2026 (YoY)</td></tr>
<tr><td>Before the blockade</td><td>Jan–Feb 2025 vs 2026</td></tr>
<tr><td>Since the blockade began</td><td>Mar–Sep 2025 vs 2026 (not one continuous closure; timeline in notebook 07)</td></tr>
<tr><td>GCC vs rest of world recovery</td><td>Monthly YoY, Oct 2025 – Sep 2026 (each month vs the same month a year earlier)</td></tr>
</table>
<p>All percentages and "m" figures are declared trade value in BHD (<code>price_bhd</code>), not counts or weight, so changes reflect both quantities and prices.
The GCC is defined by country code: AE, SA, KW, OM, QA. Non-oil: crude oil and fuel exports are not in the data.</p>
<h2>Key findings</h2>
<table>
<thead><tr><th>Figure</th><th>Meaning</th></tr></thead>
<tr><td><b>55.5%</b></td><td>Imports' share of non-oil trade value before the conflict (Jan–Sep 2025)</td></tr>
<tr><td><b>−23.1%</b></td><td>Change in total non-oil trade value, Jan–Sep 2025 vs 2026 (YoY): +1.8% in Jan–Feb, −30.2% in Mar–Sep</td></tr>
<tr><td><b>+26.2% / −31.9%</b></td><td>Import value from GCC partners vs from the rest of the world (Mar–Sep: +17.2% / −39.5%; the GCC rise started in late 2025)</td></tr>
<tr><td><b>−2.4% / −41.9%</b></td><td>Domestic export value to the GCC vs to the rest of the world</td></tr>
<tr><td><b>+34.9% / −14.9%</b></td><td>September 2026 import value vs September 2025: GCC vs rest of the world</td></tr>
<tr><td><b>21.6%</b></td><td>Share of Jan–Sep 2025 imports in six raw materials processed for export (alumina, iron ore, petroleum coke calcined and not calcined, pitch coke, aluminium fluoride)</td></tr>
<tr><td><b>25.6%</b></td><td>Share of imports in the five largest products that relied on one country for at least 60% (alumina, iron ore, gold jewellery, gold ingots, smartphones)</td></tr>
<tr><td><b>96% → 64%</b></td><td>Australia's share of alumina imports; new suppliers replaced about a quarter of Australia's loss</td></tr>
</table>
<h2>Notebooks</h2>
<ul class="cards">{''.join(cards)}</ul>
<h2>Data</h2>
<p>The cleaned dataset used in every notebook can be downloaded from the <a href="data.html">Data page</a>.</p>
"""
    (DOCS / "index.html").write_text(PAGE.format(head_extra="", body_extra="", authors=AUTHOR_LINKS, title="Home", site=SITE_TITLE, css=CSS, pygments=pygments_css,
                                                 accent=HOME_COLOR, nav=nav_bar(), body=index_body, pager=""))
    (DOCS / ".nojekyll").write_text("")   # serve files as-is, no Jekyll processing
    (DOCS / "favicon.svg").write_text(FAVICON_SVG)
    print("wrote docs/index.html")

    build_data_page(pygments_css)


def mb(path):
    return f"{path.stat().st_size / 1e6:.0f} MB"


def build_data_page(pygments_css):
    """Copy the cleaned dataset into docs/data/ (Parquet + zipped CSV) and write data.html."""
    out = DOCS / "data"
    out.mkdir(exist_ok=True)

    parquet = out / "bahrain_imports_exports.parquet"
    shutil.copy(CLEAN_PARQUET, parquet)

    df = pd.read_parquet(CLEAN_PARQUET)
    csv_zip = out / "bahrain_imports_exports_csv.zip"
    with zipfile.ZipFile(csv_zip, "w", zipfile.ZIP_DEFLATED) as z:
        z.writestr("bahrain_imports_exports.csv", df.to_csv(index=False))

    rows = "".join(f"<tr><td><code>{c}</code></td><td>{t}</td><td>{d}</td></tr>" for c, t, d in COLUMNS)
    sample = df.head(5).to_html(index=False, classes="dataframe", border=0)

    body = f"""
<h1>Data</h1>
<p>The cleaned, combined dataset produced by <a href="01_data_cleaning.html">notebook 01</a>:
Bahrain's monthly non-oil imports, domestic exports and re-exports by commodity and trading partner.</p>
<table>
<tr><th>Records</th><td>{len(df):,}</td></tr>
<tr><th>Period</th><td>{df["date"].min():%B %Y} – {df["date"].max():%B %Y} (2026 covers January–September)</td></tr>
<tr><th>Source</th><td>Bahrain Open Data Portal, Information &amp; eGovernment Authority (iGA)</td></tr>
</table>

<h2>Download</h2>
<div class="downloads">
  <a class="download" href="data/{parquet.name}" download>Parquet<small>{mb(parquet)} · pandas, R, Power BI, DuckDB</small></a>
  <a class="download alt" href="data/{csv_zip.name}" download>CSV (zipped)<small>{mb(csv_zip)} · any tool</small></a>
</div>
<p><b>Note.</b> The CSV has {len(df):,} rows, more than Excel's limit of 1,048,576 rows. Use Python, R, Power BI or a database to open the full file, or filter it first.</p>
<p>In Python:</p>
<div class="input_area"><pre>import pandas as pd
df = pd.read_parquet("bahrain_imports_exports.parquet")</pre></div>

<h2>Columns</h2>
<table>
<thead><tr><th>Column</th><th>Type</th><th>Description</th></tr></thead>
{rows}
</table>

<h2>Sample</h2>
<div class="output_html">{sample}</div>

<h2>Notes</h2>
<ul>
<li>Each record is one commodity × partner × month × trade type.</li>
<li>Values are declared customs values. Oil trade is not included.</li>
<li>One record has a negative value and 23 have zero value (see <a href="02_data_quality.html">notebook 02</a>). They are kept as published.</li>
</ul>
"""
    (DOCS / "data.html").write_text(PAGE.format(head_extra="", body_extra="", authors=AUTHOR_LINKS, title="Data", site=SITE_TITLE, css=CSS, pygments=pygments_css,
                                                accent=DATA_PAGE[2], nav=nav_bar("data"), body=body, pager=""))
    print(f"wrote docs/data.html, docs/data/ ({mb(parquet)} parquet, {mb(csv_zip)} csv zip)")


if __name__ == "__main__":
    build()
