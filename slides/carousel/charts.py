"""Carousel charts for "We Rely on Imports", drawn from the cleaned dataset.

Run from the repository root:
    uv run python slides/carousel/charts.py

Writes PNGs (2x) to slides/carousel/charts/, sized to the frames they fill on the
design canvas (slides/carousel/project/*.dc.html). Every number on a chart is
computed here from the same helpers the notebooks use (books/scripts/analysis.py),
so the carousel and notebook 07/08 cannot drift apart. Also prints every figure
quoted in the page text.

Charts with two versions (the two options being compared):
- trend / yoy:      _a = one "Conflict period" shade + footnote, _b = blockade phases
- concentration:    _a = six largest products supplied from outside the GCC, _b = original six incl. gold
"""
import sys
from pathlib import Path

import pandas as pd
import plotly.graph_objects as go

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "books"))

from scripts.analysis import (  # noqa: E402
    load_trade, study_window, compare_years, compare_periods, pct_change,
)

OUT = Path(__file__).resolve().parent / "charts"
OUT.mkdir(exist_ok=True)

CREAM, INK, MUTED = "#FDF9E2", "#231F20", "#69655E"
RED, BLUE, ORANGE, GREEN, DARKBLUE = "#FC2834", "#43AAC7", "#FEA000", "#00AA59", "#3266A6"
GREY, GREY2, TRACK = "#D8D2BF", "#BDB8A6", "#E8E2CD"
SHADE, SHADE2 = "rgba(252,40,52,0.13)", "rgba(252,40,52,0.06)"
HEAD = "Archivo Black"
BODY = "Inter"

df = load_trade()
window = study_window(df)                      # Jan–Sep 2025 and Jan–Sep 2026
imports = window[window["trade_type"] == "import"]
exports = window[window["trade_type"] == "export"]
imports_2025 = imports[imports["year"] == 2025]


def signed(x, digits=0, unit="%"):
    return f"{'+' if x > 0 else '−' if x < 0 else ''}{abs(x):,.{digits}f}{unit}"


def canvas(w, h):
    """Blank figure whose axes are pixel coordinates (0,0 = bottom left)."""
    fig = go.Figure()
    fig.update_layout(
        width=w, height=h, margin=dict(l=0, r=0, t=0, b=0),
        paper_bgcolor=CREAM, plot_bgcolor=CREAM, showlegend=False,
        font=dict(family=BODY, color=INK, size=22),
        xaxis=dict(range=[0, w], visible=False, fixedrange=True),
        yaxis=dict(range=[0, h], visible=False, fixedrange=True),
    )
    return fig


def rect(fig, x0, y0, x1, y1, color, **kw):
    fig.add_shape(type="rect", x0=x0, y0=y0, x1=x1, y1=y1, fillcolor=color, line_width=0, layer="below", **kw)


def text(fig, x, y, s, size=22, color=INK, font=BODY, anchor="left", valign="middle"):
    fig.add_annotation(x=x, y=y, text=s, showarrow=False, xanchor=anchor, yanchor=valign,
                       font=dict(family=font, size=size, color=color), align=anchor)


def save(fig, name):
    fig.write_image(OUT / f"{name}.png", scale=2)
    print("wrote", f"charts/{name}.png")


# --------------------------------------------------------------- page 2 · trade split
split = window[window["year"] == 2025].groupby("trade_type")["price_bhd"].sum()
share = split / split.sum() * 100
raw = [28182000, 26011100, 27131100, 27131200, 27082000, 28261200]
raw_value = imports_2025[imports_2025["commodity_no"].isin(raw)]["price_bhd"].sum()
alu_iron = imports_2025[imports_2025["commodity_no"].isin(raw[:2])]["price_bhd"].sum()
print(f"\n[p2] shares {share.round(1).to_dict()}, values {(split / 1e6).round(0).to_dict()}")
print(f"[p2] raw materials {raw_value / 1e6:,.1f}m = {raw_value / imports_2025['price_bhd'].sum() * 100:.1f}%; "
      f"alumina + iron ore {alu_iron / imports_2025['price_bhd'].sum() * 100:.1f}%")

fig = canvas(880, 720)
top, bottom = 700, 20
scale = (top - bottom) / split.sum()
y = top
for trade_type, color, big in [("import", RED, 92), ("export", GREY, 50), ("re-export", GREY2, 50)]:
    h = split[trade_type] * scale
    rect(fig, 0, y - h, 190, y - 4, color)
    mid = y - h / 2 if trade_type == "import" else y - h / 2 + 10
    label = {"import": "Imports", "export": "Exports", "re-export": "Re-exports"}[trade_type]
    text(fig, 230, mid + (24 if big > 60 else 18), f"{share[trade_type]:.1f}%", big, RED if trade_type == "import" else INK, HEAD)
    text(fig, 232, mid - (40 if big > 60 else 26), f"{label} <span style='color:{MUTED}'>· BHD {split[trade_type] / 1e6:,.0f}m</span>", 24)
    y -= h
save(fig, "p02_trade_split")

# --------------------------------------------------------------- page 3 · monthly trend (two shading options)
monthly = (df[df["date"] >= "2025-01-01"].pivot_table(index="date", columns="trade_type", values="price_bhd", aggfunc="sum") / 1e6)
PHASES = [  # (start, end, label, fill, label y, label anchor) since the blockade began; sources in notebook 07
    ("2026-02-15", "2026-06-18", "Closed<br>from 2 Mar", SHADE, 1.0, "left"),
    ("2026-06-18", "2026-07-08", "Partly<br>reopened<br>18 Jun", SHADE2, 0.84, "arrow"),
    ("2026-07-08", "2026-09-15", "Closed again<br>from 8 Jul", SHADE, 1.0, "left"),
]


def line_chart(series, colors, names, w, h, yfmt, zero_label=None, phases=False, end_labels=None, y_range=None, x_ticks=None, footnote=True, shade_label=None, phase_labels=True):
    fig = go.Figure()
    for col, color in colors.items():
        fig.add_trace(go.Scatter(
            x=series.index, y=series[col], name=names[col], mode="lines+markers",
            line=dict(color=color, width=5), marker=dict(size=11, color=color, line=dict(color=CREAM, width=2)),
        ))
    if phases:
        for x0, x1, label, fill, ly, how in PHASES:
            fig.add_vrect(x0=x0, x1=x1, fillcolor=fill, line_width=0, layer="below")
            if not phase_labels:   # shading only; one label for the whole period below
                continue
            if how == "arrow":   # narrow band: label to the left, arrow into the band
                mid = pd.Timestamp(x0) + (pd.Timestamp(x1) - pd.Timestamp(x0)) / 2
                fig.add_annotation(x=mid, y=ly, xref="x", yref="paper", text=label, showarrow=True, arrowhead=0, arrowwidth=2,
                                   arrowcolor=MUTED, ax=-24, ay=0, xanchor="right", align="right", font=dict(size=17, color=MUTED))
            else:
                fig.add_annotation(x=x0, y=ly, xref="x", yref="paper", text=label, showarrow=False, xanchor="left", yanchor="top",
                                   xshift=6, yshift=-6, align="left", font=dict(size=17, color=MUTED))
    else:
        fig.add_vrect(x0="2026-02-15", x1="2026-09-15", fillcolor=SHADE, line_width=0, layer="below")
        fig.add_annotation(x="2026-02-15", y=1, xref="x", yref="paper", text=shade_label or ("Conflict period" + ("*" if footnote else "")), showarrow=False,
                           xanchor="left", yanchor="top", xshift=8, yshift=-8, font=dict(size=20, color=MUTED))
    if phases and not phase_labels and shade_label:
        fig.add_annotation(x="2026-02-15", y=1, xref="x", yref="paper", text=shade_label, showarrow=False, align="left",
                           xanchor="left", yanchor="top", xshift=8, yshift=-8, font=dict(size=20, color=MUTED))
    if zero_label:
        fig.add_hline(y=0, line=dict(color=INK, width=2, dash="dot"))
        fig.add_annotation(x="2026-07-15", y=0, text=zero_label, showarrow=False, yanchor="bottom", yshift=4, font=dict(size=19, color=MUTED))
    for col, (txt, color) in (end_labels or {}).items():
        fig.add_annotation(x=series.index[-1], y=series[col].iloc[-1], text=txt, showarrow=False, xanchor="left", xshift=16,
                           font=dict(family=HEAD, size=26, color=color))
    fig.update_layout(
        width=w, height=h, paper_bgcolor=CREAM, plot_bgcolor=CREAM,
        font=dict(family=BODY, color=INK, size=20),
        margin=dict(l=70, r=110 if end_labels else 30, t=80, b=70),
        legend=dict(orientation="h", x=0, y=1.02, yanchor="bottom", font=dict(size=22), bgcolor="rgba(0,0,0,0)"),
        showlegend=end_labels is None,
        xaxis=dict(showgrid=False, showline=True, linecolor=INK, linewidth=3, ticks="", tickfont=dict(size=19, color=MUTED),
                   tickvals=x_ticks, ticktext=[d.strftime("%b<br>%Y") if d.month == 1 or d == x_ticks[0] else d.strftime("%b") for d in x_ticks] if x_ticks is not None else None),
        yaxis=dict(showgrid=True, gridcolor=TRACK, zeroline=False, tickfont=dict(size=19, color=MUTED), ticksuffix=yfmt,
                   range=y_range, visible=zero_label is None),
    )
    return fig


trend_ticks = [pd.Timestamp(d) for d in ["2025-01-01", "2025-04-01", "2025-07-01", "2025-10-01", "2026-01-01", "2026-04-01", "2026-07-01"]]
for option, phases in [("a", False), ("b", True)]:
    fig = line_chart(monthly, {"import": RED, "export": DARKBLUE, "re-export": ORANGE},
                     {"import": "Imports", "export": "Exports", "re-export": "Re-exports"},
                     880, 820, "m", phases=phases, y_range=[0, 620], x_ticks=trend_ticks)
    save(fig, f"p03_trade_trend_{option}")

# option B after review: the original single label, dates and sources in a line under the chart
fig = line_chart(monthly, {"import": RED, "export": DARKBLUE, "re-export": ORANGE},
                 {"import": "Imports", "export": "Exports", "re-export": "Re-exports"},
                 880, 820, "m", phases=True, phase_labels=False, y_range=[0, 620], x_ticks=trend_ticks, shade_label="Strait<br>of Hormuz<br>blocked")
save(fig, "p03_trade_trend_c")

# --------------------------------------------------------------- page 4 · Jan–Sep bars with split
by_type = compare_years(window, "trade_type").set_index("trade_type")
periods = compare_periods(df, "trade_type")
total = compare_periods(df.assign(all_trade="total"), "all_trade").loc["total"]
m = monthly["import"]
print(f"\n[p4] total {total.round(1).to_dict()}")
print(periods.round(1).to_string())
print(f"[p4] imports Feb 2026 {m['2026-02-01']:.0f}m, Mar {m['2026-03-01']:.0f}m, Sep {m['2026-09-01']:.0f}m")

fig = canvas(880, 470)
base_y, max_h = 150, 230
scale = max_h / by_type[2025].max()
for k, (trade_type, label) in enumerate([("import", "Imports"), ("export", "Exports"), ("re-export", "Re-exports")]):
    x = 20 + k * 290
    v25, v26, pc = by_type.loc[trade_type, [2025, 2026, "pct_change"]]
    rect(fig, x, base_y, x + 82, base_y + v25 * scale, GREY)
    rect(fig, x + 88, base_y, x + 170, base_y + v26 * scale, RED)
    text(fig, x + 41, base_y + v25 * scale + 18, f"{v25 / 1e6:,.0f}m", 20, MUTED, anchor="center")
    text(fig, x + 129, base_y + v26 * scale + 18, f"{v26 / 1e6:,.0f}m", 20, INK, anchor="center")
    text(fig, x + 129, base_y + v26 * scale + 52, signed(pc), 28, RED, HEAD, anchor="center")
    text(fig, x + 85, base_y - 30, label, 26, anchor="center")
    jf, ms = periods.loc[trade_type, ["Jan–Feb", "Mar–Sep"]]
    text(fig, x + 85, base_y - 72, f"Jan–Feb: {signed(jf)}<br>Mar–Sep: {signed(ms)}", 19, MUTED, anchor="center")
fig.add_shape(type="line", x0=0, x1=880, y0=base_y, y1=base_y, line=dict(color=INK, width=3))
rect(fig, 0, 440, 22, 462, GREY); text(fig, 30, 451, "2025", 20, INK, HEAD)
rect(fig, 120, 440, 142, 462, RED); text(fig, 150, 451, "2026", 20, INK, HEAD)
save(fig, "p04_trade_shock")

# option B after review: one number per group (the change), bars carry the rest
fig = canvas(880, 470)
base_y, max_h = 110, 280
scale = max_h / by_type[2025].max()
for k, (trade_type, label) in enumerate([("import", "Imports"), ("export", "Exports"), ("re-export", "Re-exports")]):
    x = 20 + k * 290
    v25, v26, pc = by_type.loc[trade_type, [2025, 2026, "pct_change"]]
    rect(fig, x, base_y, x + 82, base_y + v25 * scale, GREY)
    rect(fig, x + 88, base_y, x + 170, base_y + v26 * scale, RED)
    text(fig, x + 129, base_y + v26 * scale + 30, signed(pc), 34, RED, HEAD, anchor="center")
    text(fig, x + 85, base_y - 36, label, 28, anchor="center")
fig.add_shape(type="line", x0=0, x1=880, y0=base_y, y1=base_y, line=dict(color=INK, width=3))
rect(fig, 0, 440, 22, 462, GREY); text(fig, 30, 451, "2025", 20, INK, HEAD)
rect(fig, 120, 440, 142, 462, RED); text(fig, 150, 451, "2026", 20, INK, HEAD)
save(fig, "p04_trade_shock_b")

# option B, take 2: one row per flow; % change, both values and the before/since split each in their own spot
H = 520
fig = canvas(880, H)
scale = 560 / by_type[2025].max()
for k, (trade_type, label) in enumerate([("import", "Imports"), ("export", "Exports"), ("re-export", "Re-exports")]):
    top = H - 10 - k * 172          # y of the row's top edge (y axis points up)
    v25, v26, pc = by_type.loc[trade_type, [2025, 2026, "pct_change"]]
    jf, ms = periods.loc[trade_type, ["Jan–Feb", "Mar–Sep"]]
    text(fig, 0, top - 16, f"<b>{label}</b>", 30)
    text(fig, 880, top - 20, signed(pc), 42, RED, HEAD, anchor="right")
    for y0, v, color, year in [(top - 62, v25, GREY, 2025), (top - 98, v26, RED, 2026)]:
        rect(fig, 0, y0 - 15, v * scale, y0 + 15, color)
        text(fig, v * scale + 12, y0, f"<span style='color:{MUTED}'>{year}</span>  <b>{v / 1e6:,.0f}m</b>", 23)
    text(fig, 0, top - 136, f"<span style='color:{MUTED}'>Jan–Feb {signed(jf)}</span>   ·   <span style='color:{RED}'><b>Mar–Sep {signed(ms)}</b></span>", 23)
save(fig, "p04_trade_shock_c")

# option B, chosen: clean bars, % above each pair, both values at the base; the split stays in the page sentence
fig = canvas(880, 470)
base_y, max_h = 130, 225
scale = max_h / by_type[2025].max()
for k, (trade_type, label) in enumerate([("import", "Imports"), ("export", "Exports"), ("re-export", "Re-exports")]):
    x = 20 + k * 290
    v25, v26, pc = by_type.loc[trade_type, [2025, 2026, "pct_change"]]
    rect(fig, x, base_y, x + 82, base_y + v25 * scale, GREY)
    rect(fig, x + 88, base_y, x + 170, base_y + v26 * scale, RED)
    text(fig, x + 85, base_y + v25 * scale + 32, signed(pc), 34, RED, HEAD, anchor="center")
    text(fig, x + 41, base_y - 22, f"{v25 / 1e6:,.0f}m", 20, MUTED, anchor="center")
    text(fig, x + 129, base_y - 22, f"<b>{v26 / 1e6:,.0f}m</b>", 20, INK, anchor="center")
    text(fig, x + 85, base_y - 66, label, 28, anchor="center")
fig.add_shape(type="line", x0=0, x1=880, y0=base_y, y1=base_y, line=dict(color=INK, width=3))
rect(fig, 0, 440, 22, 462, GREY); text(fig, 30, 451, "2025", 20, INK, HEAD)
rect(fig, 120, 440, 142, 462, RED); text(fig, 150, 451, "2026", 20, INK, HEAD)
save(fig, "p04_trade_shock_d")   # unit goes in the page label

# --------------------------------------------------------------- page 6 · imports by partner
region_imp = compare_periods(df[df["trade_type"] == "import"], "region")
gcc_share = imports.pivot_table(index="year", columns="region", values="price_bhd", aggfunc="sum")
gcc_share = gcc_share["GCC"] / gcc_share.sum(axis=1) * 100
print(f"\n[p6] imports by region\n{region_imp.round(1).to_string()}\n[p6] GCC share {gcc_share.round(1).to_dict()}")
partners = compare_years(imports, ["country_name", "region"])
rows = pd.concat([partners[partners["region"] == "GCC"].nlargest(2, "change"), partners.nsmallest(3, "change").iloc[::-1]])
NAMES = {"UNITED ARAB EMIRATES": "UAE", "SAUDI ARABIA": "Saudi Arabia", "CHINA": "China", "BRAZIL": "Brazil", "AUSTRALIA": "Australia"}

fig = canvas(880, 560)
axis_x, px_per_m = 520, 1.0
for k, (_, r) in enumerate(rows.iterrows()):
    yc = 500 - k * 105
    w = r["change"] / 1e6 * px_per_m
    color = GREEN if r["change"] > 0 else RED
    rect(fig, min(axis_x, axis_x + w), yc - 32, max(axis_x, axis_x + w), yc + 32, color)
    name = NAMES[r["country_name"]]
    val = f"<b>{signed(r['change'] / 1e6, unit='m')}</b>  <span style='color:{MUTED}'>{signed(r['pct_change'])}</span>"
    if r["change"] > 0:
        text(fig, axis_x - 14, yc, name, 26, anchor="right")
        text(fig, axis_x + w + 14, yc, val, 24)
    else:
        text(fig, axis_x + 14, yc, name, 26)
        text(fig, axis_x + w - 14, yc, val, 24, anchor="right")
fig.add_shape(type="line", x0=axis_x, x1=axis_x, y0=0, y1=560, line=dict(color=INK, width=3))
save(fig, "p06_import_partners")

# --------------------------------------------------------------- page 9 · monthly YoY by origin (two shading options)
rm = df[df["trade_type"] == "import"].pivot_table(index="date", columns="region", values="price_bhd", aggfunc="sum")
yoy = pct_change(rm, rm.shift(12, freq="MS")).loc["2025-10-01":"2026-09-01"]
print(f"\n[p9] monthly YoY\n{yoy.T.round(1).to_string()}")
for option, phases in [("a", False), ("b", True)]:
    fig = line_chart(yoy, {"GCC": GREEN, "Non-GCC": RED}, {"GCC": "GCC", "Non-GCC": "Rest of world"}, 880, 520, "%",
                     zero_label="same as a year earlier", phases=phases,
                     end_labels={"GCC": (signed(yoy["GCC"].iloc[-1]), GREEN), "Non-GCC": (signed(yoy["Non-GCC"].iloc[-1]), RED)},
                     y_range=[-75, 80], x_ticks=list(yoy.index), footnote=False)
    fig.update_layout(margin=dict(t=20))
    save(fig, f"p09_gcc_vs_world_{option}")

# option B after review: the single "Strait of Hormuz blocked" shade, as on page 3
fig = line_chart(yoy, {"GCC": GREEN, "Non-GCC": RED}, {"GCC": "GCC", "Non-GCC": "Rest of world"}, 880, 520, "%",
                 zero_label="same as a year earlier",
                 end_labels={"GCC": (signed(yoy["GCC"].iloc[-1]), GREEN), "Non-GCC": (signed(yoy["Non-GCC"].iloc[-1]), RED)},
                 phases=True, phase_labels=False, y_range=[-75, 80], x_ticks=list(yoy.index), shade_label="Strait<br>of Hormuz<br>blocked")
fig.update_layout(margin=dict(t=20))
save(fig, "p09_gcc_vs_world_c")

# --------------------------------------------------------------- page 7 · commodity categories
cat = compare_years(imports, "commodity_category").set_index("commodity_category")
products = compare_years(imports, "commodity_no").set_index("commodity_no")["pct_change"]
product_change_m = compare_years(imports, "commodity_no").set_index("commodity_no")["change"] / 1e6
kg = imports.pivot_table(index="commodity_no", columns="year", values="weight_kg", aggfunc="sum")
kg_change = pct_change(kg[2026], kg[2025])
jeeps = imports[imports["commodity_name"].str.contains("JEEPS", na=False)].groupby("year")["price_bhd"].sum()
jeeps_change = pct_change(jeeps[2026], jeeps[2025])
five_falls = cat.nsmallest(5, "change").index.tolist()
print(f"\n[p7] five largest falls in BHD: {five_falls}")
SUB = {
    "Mineral Products": ("Mineral products", f"Iron ore {signed(products[26011100])} in value, {signed(kg_change[26011100])} in tonnes"),
    "Transportation": ("Transport", f"SUVs and jeeps {signed(jeeps_change)}"),
    "Chemicals & Allied Industries": ("Chemicals", f"Alumina {signed(products[28182000])} in value, {signed(kg_change[28182000])} in tonnes"),
    "Machinery / Electrical": ("Machinery", f"Aircraft engine parts {signed(products[84091000])}"),
    "Foodstuffs": ("Food", f"Refined sugar {signed(products[17019911])}"),
    "Animal & Animal Products": ("Animal products", "Butter, cheese and chicken"),
}
rows = cat.loc[five_falls].sort_values("pct_change").index.tolist() + ["Animal & Animal Products"]
print(cat.loc[rows, "pct_change"].round(1).to_string())

fig = canvas(880, 660)
fig.update_layout(paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)")   # the page's metro rail runs behind the station circles
axis_x, px_per_pct = 515, 3.8
for k, c in enumerate(rows):
    yc = 610 - k * 104 - (14 if c == "Animal & Animal Products" else 0)
    pc = cat.loc[c, "pct_change"]
    ring = GREEN if pc > 0 else RED
    fig.add_shape(type="circle", x0=50 - 26, x1=50 + 26, y0=yc - 26, y1=yc + 26,
                  line=dict(color=ring, width=9), fillcolor="#C5E8C4" if pc > 0 else "#FDCBBC")
    title, sub = SUB[c]
    text(fig, 98, yc + 14, f"<b>{title}</b>", 25)
    text(fig, 98, yc - 18, sub, 19, MUTED)
    if pc < 0:
        rect(fig, axis_x, yc - 18, axis_x - pc * px_per_pct, yc + 18, RED)
        text(fig, axis_x - pc * px_per_pct + 12, yc, signed(pc), 26, RED, HEAD)
    else:
        text(fig, axis_x + 12, yc, f"{signed(pc)}  <span style='font-family:{BODY};font-size:19px;color:{MUTED}'>rose</span>", 24, GREEN, HEAD)
fig.add_shape(type="line", x0=axis_x, x1=axis_x, y0=40, y1=650, line=dict(color=INK, width=3))
save(fig, "p07_commodities")

# --------------------------------------------------------------- page 8 · single-supplier products (two options)
by_supplier = imports_2025.groupby(["commodity_no", "country_name", "region"])["price_bhd"].sum().reset_index()
by_supplier["product_total"] = by_supplier.groupby("commodity_no")["price_bhd"].transform("sum")
by_supplier["share_%"] = by_supplier["price_bhd"] / by_supplier["product_total"] * 100
main = by_supplier.sort_values("share_%", ascending=False).drop_duplicates("commodity_no").set_index("commodity_no")
dependent = main[(main["share_%"] >= 60) & (main["product_total"] >= 15e6)].sort_values("product_total", ascending=False)
LABELS = {71131910: "Gold jewellery", 28182000: "Alumina", 26011100: "Iron ore", 71081210: "Gold ingots", 85171300: "Smartphones",
          27082000: "Pitch coke", 10063000: "Rice", 87032431: "Large SUVs", 84111200: "Jet engines"}
COUNTRY = {"AUSTRALIA": "Australia", "BRAZIL": "Brazil", "UNITED ARAB EMIRATES": "UAE", "CHINA": "China",
           "INDIA": "India", "JAPAN": "Japan", "FRANCE": "France"}
selections = {
    "a": dependent[dependent["region"] != "GCC"].head(6).index.tolist(),   # rule: six largest, main supplier outside the GCC
    "b": [28182000, 26011100, 71081210, 85171300, 27082000, 10063000],     # original editorial six, incl. gold
    "c": dependent.head(5).index.tolist(),                                   # rule: five largest imports, 60%+ from one country
}
print("\n[p8c] five largest single-supplier imports:\n", dependent.head(6)[["country_name", "share_%", "product_total"]])
for option, codes in selections.items():
    sel = dependent.loc[codes]
    sel_share = sel["product_total"].sum() / imports_2025["price_bhd"].sum() * 100
    print(f"\n[p8{option}] {[LABELS[c] for c in codes]} = {sel_share:.1f}% of Jan–Sep 2025 imports")
    print(sel[["country_name", "share_%"]].assign(value_m=sel["product_total"] / 1e6, change=products.loc[codes].values).round(1).to_string())
    fig = canvas(880, 690)
    bar_x0, bar_w = 0, 500
    for k, code in enumerate(codes):
        r = sel.loc[code]
        yc = 610 - k * (108 if len(codes) == 6 else 132)
        color = GREEN if r["region"] == "GCC" else RED
        text(fig, 0, yc + 24, f"<b>{LABELS[code]}</b>  <span style='color:{MUTED}'>{r['product_total'] / 1e6:,.0f}m</span>", 24)
        rect(fig, bar_x0, yc - 22, bar_x0 + bar_w, yc + 2, TRACK)
        rect(fig, bar_x0, yc - 22, bar_x0 + bar_w * r["share_%"] / 100, yc + 2, color)
        text(fig, bar_w + 18, yc - 10, f"{COUNTRY[r['country_name']]} <b>{r['share_%']:.0f}%</b>", 24, color)
        if products[code] < -40 and product_change_m[code] < -100:   # supply-failure rule, notebook 07 §6
            text(fig, bar_w + 18, yc + 22, "FELL SHARPLY IN 2026", 15, RED, HEAD)
        elif r["region"] == "GCC":   # one-country, but inside the Gulf: no Strait crossing needed
            text(fig, bar_w + 18, yc + 22, "INSIDE THE GULF", 15, GREEN, HEAD)
    x60 = bar_w * 0.6
    fig.add_shape(type="line", x0=x60, x1=x60, y0=0, y1=660, line=dict(color=INK, width=2, dash="dot"))
    text(fig, x60, 676, "60% from one country", 19, INK, anchor="center")
    save(fig, f"p08_concentration_{option}")

# --------------------------------------------------------------- page 10 · alumina in BHD
al = imports[imports["commodity_no"] == 28182000].pivot_table(index="country_name", columns="year", values="price_bhd", aggfunc="sum").fillna(0) / 1e6
four = ["INDONESIA", "SAUDI ARABIA", "INDIA", "VIETNAM"]
aus_loss = al.loc["AUSTRALIA", 2025] - al.loc["AUSTRALIA", 2026]
print(f"\n[p10] alumina total {al.sum().round(1).to_dict()}; Australia {al.loc['AUSTRALIA'].round(1).to_dict()} share "
      f"{(al.loc['AUSTRALIA'] / al.sum() * 100).round(1).to_dict()}")
print(f"[p10] four suppliers 2026 {al.loc[four, 2026].round(1).to_dict()} (2025 {al.loc[four, 2025].round(2).to_dict()}); "
      f"= {al.loc[four, 2026].sum():.1f}m, {al.loc[four, 2026].sum() / aus_loss * 100:.0f}% of Australia's loss ({aus_loss:.1f}m)")

fig = canvas(880, 290)
px_per_m = 640 / al[2025].sum()
SEG = [("AUSTRALIA", RED), ("INDONESIA", DARKBLUE), ("SAUDI ARABIA", GREEN), ("INDIA", ORANGE), ("VIETNAM", BLUE)]
for yc, year in [(215, 2025), (75, 2026)]:
    text(fig, 0, yc, str(year), 30, INK, HEAD)
    x = 110
    for country, color in SEG + [("OTHER", GREY)]:
        v = al[year].drop([c for c, _ in SEG]).sum() if country == "OTHER" else al.loc[country, year]
        if v <= 0.05:
            continue
        w = v * px_per_m
        rect(fig, x, yc - 38, x + w - 3, yc + 38, color)
        if country == "AUSTRALIA":
            text(fig, x + 20, yc, f"Australia <b>{v:,.0f}m</b>", 24, CREAM)
        x += w
    text(fig, x + 14, yc, f"{al[year].sum():,.0f}m", 26, INK, HEAD)
save(fig, "p10_alumina_suppliers")

# option B after review: 2026 bar outlined to the 2025 level, so the shortfall shows on the same chart
fig = canvas(880, 300)
x_full = 110 + al[2025].sum() * px_per_m
for yc, year in [(225, 2025), (80, 2026)]:
    text(fig, 0, yc, str(year), 30, INK, HEAD)
    x = 110
    for country, color in SEG + [("OTHER", GREY)]:
        v = al[year].drop([c for c, _ in SEG]).sum() if country == "OTHER" else al.loc[country, year]
        if v <= 0.05:
            continue
        w = v * px_per_m
        rect(fig, x, yc - 38, x + w - 3, yc + 38, color)
        if country == "AUSTRALIA":
            text(fig, x + 20, yc, f"Australia <b>{v:,.0f}m</b>", 24, CREAM)
        x += w
    if year == 2025:
        text(fig, x + 14, yc, f"{al[year].sum():,.0f}m", 26, INK, HEAD)
    else:   # the gap to the 2025 level
        fig.add_shape(type="rect", x0=x, x1=x_full - 3, y0=yc - 38, y1=yc + 38, line=dict(color=INK, width=2, dash="dash"), fillcolor="rgba(0,0,0,0)")
        gap = al[2025].sum() - al[2026].sum()
        text(fig, x_full + 11, yc, f"{al[2026].sum():,.0f}m", 26, INK, HEAD)   # total on the right, like 2025
        text(fig, (x + x_full) / 2, yc + 12, "half of 2025", 20, INK, anchor="center")
        text(fig, (x + x_full) / 2, yc - 16, f"{gap:,.0f}m still missing", 19, MUTED, anchor="center")
print(f"[p10b] 2026 = {al[2026].sum() / al[2025].sum() * 100:.0f}% of 2025; gap {al[2025].sum() - al[2026].sum():.0f}m")
save(fig, "p10_alumina_suppliers_b")

# --------------------------------------------------------------- page 5 · export drops
exp_region = compare_periods(df[df["trade_type"] == "export"], "region")
gas = compare_years(exports[exports["commodity_no"].isin([31021000, 29051100])], "commodity_no").set_index("commodity_no")["pct_change"]
print(f"\n[p5] exports by region\n{exp_region.round(1).to_string()}\n[p5] urea {gas[31021000]:.1f}%, methanol {gas[29051100]:.1f}%")
drops = compare_years(exports[exports["region"] == "Non-GCC"], ["country_name", "commodity_name"]).nsmallest(5, "change")
fig = canvas(880, 486)
axis_x, px_per_m = 230, 5.4
for k, (_, r) in enumerate(drops.iterrows()):
    yc = 440 - k * 96
    country = {"UNITED STATES OF AMERICA": "USA"}.get(r["country_name"], r["country_name"].title())
    product = "aluminium alloy" if "ALUMINIUM ALLOYS" in r["commodity_name"] else "urea" if "UREA" in r["commodity_name"] else r["commodity_name"].lower()
    text(fig, 0, yc + 14, f"<b>{country}</b>", 25)
    text(fig, 0, yc - 18, product, 19, MUTED)
    w = -r["change"] / 1e6 * px_per_m
    rect(fig, axis_x, yc - 18, axis_x + w, yc + 18, RED)
    text(fig, axis_x + w + 12, yc, signed(r["change"] / 1e6, unit="m"), 26, RED, HEAD)
fig.add_shape(type="line", x0=axis_x, x1=axis_x, y0=0, y1=486, line=dict(color=INK, width=3))
save(fig, "p05_export_drops")
