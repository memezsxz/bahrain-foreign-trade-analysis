"""Charts for the carousel redesign (pilot slides).

    uv run python slides/carousel/charts_redesign.py

Same data and helpers as charts.py. New pieces:
- monthly lines are drawn on a month axis with a metro-line strip under it that marks
  the blockade phases (closed 2 Mar, partly reopened 18 Jun, closed again 8 Jul);
- every impact figure is "before" (Jan–Feb) vs "since the blockade" (Mar–Sep),
  each compared with the same months of 2025.
Prints every figure quoted on the slides.
"""
import sys
from pathlib import Path

import plotly.graph_objects as go

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "books"))
from scripts.analysis import load_trade, compare_periods, pct_change  # noqa: E402

OUT = Path(__file__).resolve().parent / "charts"
CREAM, INK, MUTED = "#FDF9E2", "#231F20", "#69655E"
RED, ORANGE, GREEN, GREY, TRACK = "#FC2834", "#FEA000", "#00AA59", "#BDB8A6", "#E8E2CD"
HEAD, BODY = "Archivo Black", "Inter"

df = load_trade()


def signed(x):
    return f"{'+' if x > 0 else '−' if x < 0 else ''}{abs(x):.0f}%"


def month_pos(month, day, first_month):
    """Position of a date on an axis whose integer ticks are month starts (first_month = 0)."""
    return (month - first_month) + (day - 1) / 30


def metro_strip(fig, start, closed, reopened, reclosed, end, y=-0.15, labels=True):
    """Timeline strip under the x-axis: grey before, red closed, orange partly open, red closed again."""
    for x0, x1, color in [(start, closed, GREY), (closed, reopened, RED), (reopened, reclosed, ORANGE), (reclosed, end, RED)]:
        fig.add_shape(type="line", x0=x0, x1=x1, y0=y, y1=y, xref="x", yref="paper", line=dict(color=color, width=12))
    for x, label, dy in [(closed, "Closed 2 Mar", -30), (reopened, "Partly reopened 18 Jun", -30), (reclosed, "Closed again 8 Jul", -58)]:
        fig.add_shape(type="circle", xref="x", yref="paper", x0=x - 0.09, x1=x + 0.09, y0=y - 0.016, y1=y + 0.016,
                      fillcolor=CREAM, line=dict(color=INK, width=4))
        if labels:   # the timeline is explained on the "How to read this" slide; later slides can omit labels
            fig.add_annotation(x=x, y=y, xref="x", yref="paper", text=label, showarrow=False, yshift=dy * 1.15,
                               font=dict(size=20, color=MUTED), xanchor="center")


def base_layout(fig, w, h, ticks, labels, y_range, ysuffix, show_y=True):
    fig.update_layout(
        width=w, height=h, paper_bgcolor=CREAM, plot_bgcolor=CREAM, showlegend=False,
        font=dict(family=BODY, color=INK, size=20), margin=dict(l=70, r=100, t=20, b=140),
        xaxis=dict(tickvals=ticks, ticktext=labels, showgrid=False, zeroline=False, showline=True, linecolor=INK, linewidth=3,
                   ticks="", tickfont=dict(size=19, color=MUTED), range=[-0.4, ticks[-1] + 0.4]),
        yaxis=dict(range=y_range, showgrid=True, gridcolor=TRACK, zeroline=False, ticksuffix=ysuffix,
                   tickfont=dict(size=18, color=MUTED), visible=show_y),
    )


def line(fig, x, y, color, width=5, dash=None):
    fig.add_trace(go.Scatter(x=x, y=y, mode="lines+markers", line=dict(color=color, width=width, dash=dash),
                             marker=dict(size=11, color=color, line=dict(color=CREAM, width=2))))


def end_label(fig, x, y, text, color):
    fig.add_annotation(x=x, y=y, text=text, showarrow=False, xanchor="left", xshift=16, font=dict(family=HEAD, size=24, color=color))


# ------------------------------------------------------------------ R04 · trade, 2026 vs 2025 by month
total = df.groupby("date")["price_bhd"].sum() / 1e6
months = list(range(1, 10))
y25 = [total[f"2025-{m:02d}-01"] for m in months]
y26 = [total[f"2026-{m:02d}-01"] for m in months]
periods = compare_periods(df.assign(all_trade="total"), "all_trade").loc["total"]
sep = pct_change(y26[-1], y25[-1])
print(f"[R04] total trade before (Jan–Feb) {periods['Jan–Feb']:+.1f}%, since (Mar–Sep) {periods['Mar–Sep']:+.1f}%, Jan–Sep {periods['Jan–Sep']:+.1f}%; Sep {sep:+.1f}%")

x = list(range(9))
fig = go.Figure()
line(fig, x, y25, GREY)
line(fig, x, y26, RED)
end_label(fig, 8, y25[-1], "2025", MUTED)
end_label(fig, 8, y26[-1], "2026", RED)
base_layout(fig, 880, 640, x, ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep"], [0, 1100], "m")
metro_strip(fig, -0.4, month_pos(3, 2, 1), month_pos(6, 18, 1), month_pos(7, 8, 1), 8.4)
fig.write_image(OUT / "r04_trade_by_month.png", scale=2)

# ------------------------------------------------------------------ R05 · imports by origin, monthly YoY
rm = df[df["trade_type"] == "import"].pivot_table(index="date", columns="region", values="price_bhd", aggfunc="sum")
yoy = pct_change(rm, rm.shift(12, freq="MS")).loc["2025-10-01":"2026-09-01"]
region = compare_periods(df[df["trade_type"] == "import"], "region")
print(f"[R05] imports by origin\n{region.round(1).to_string()}")
print(f"[R05] Sep 2026 YoY: GCC {yoy['GCC'].iloc[-1]:+.1f}%, others {yoy['Non-GCC'].iloc[-1]:+.1f}%")

x = list(range(12))
fig = go.Figure()
fig.add_hline(y=0, line=dict(color=INK, width=2, dash="dot"))
fig.add_annotation(x=0, y=0, text="same as a year earlier", showarrow=False, xanchor="left", yanchor="top", yshift=-6,
                   font=dict(size=17, color=MUTED))
line(fig, x, list(yoy["GCC"]), GREEN)
line(fig, x, list(yoy["Non-GCC"]), RED)
end_label(fig, 11, yoy["GCC"].iloc[-1], signed(yoy["GCC"].iloc[-1]), GREEN)
end_label(fig, 11, yoy["Non-GCC"].iloc[-1], signed(yoy["Non-GCC"].iloc[-1]), RED)
labels = ["Oct<br>2025", "Nov", "Dec", "Jan<br>2026", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep"]
base_layout(fig, 880, 560, x, labels, [-75, 80], "%", show_y=False)
fig.update_layout(margin=dict(l=20, b=110))
metro_strip(fig, -0.4, month_pos(3, 2, -2), month_pos(6, 18, -2), month_pos(7, 8, -2), 11.4, y=-0.17, labels=False)
fig.write_image(OUT / "r05_imports_by_origin.png", scale=2)
print("wrote charts/r04_trade_by_month.png, charts/r05_imports_by_origin.png")


# ================================================================== since-the-blockade charts (Mar–Sep vs 2025)
from scripts.analysis import compare_years  # noqa: E402

since = df[df["year"].isin([2025, 2026]) & df["month"].isin(range(3, 10))]
imp, exp = since[since["trade_type"] == "import"], since[since["trade_type"] == "export"]
DARKBLUE, BLUE = "#3266A6", "#43AAC7"


def canvas(w, h):
    fig = go.Figure()
    fig.update_layout(width=w, height=h, margin=dict(l=0, r=0, t=0, b=0), paper_bgcolor=CREAM, plot_bgcolor=CREAM, showlegend=False,
                      font=dict(family=BODY, color=INK, size=22),
                      xaxis=dict(range=[0, w], visible=False), yaxis=dict(range=[0, h], visible=False))
    return fig


def rect(fig, x0, y0, x1, y1, color):
    fig.add_shape(type="rect", x0=x0, y0=y0, x1=x1, y1=y1, fillcolor=color, line_width=0, layer="below")


def text(fig, x, y, s, size=24, color=INK, font=BODY, anchor="left"):
    fig.add_annotation(x=x, y=y, text=s, showarrow=False, xanchor=anchor, yanchor="middle", font=dict(family=font, size=size, color=color))


def m(v):
    return f"{'+' if v > 0 else '−'}{abs(v):,.0f}m"


# R06 · partners
p = compare_years(imp, ["country_name", "region"])
rows = [r for _, r in p[p["region"] == "GCC"].nlargest(2, "change").iterrows()] + [r for _, r in p.nsmallest(3, "change").iloc[::-1].iterrows()]
NAMES = {"UNITED ARAB EMIRATES": "UAE", "SAUDI ARABIA": "Saudi Arabia", "CHINA": "China", "BRAZIL": "Brazil", "AUSTRALIA": "Australia"}
print("\n[R06] " + "; ".join(f"{NAMES[r['country_name']]} {m(r['change'] / 1e6)} ({signed(r['pct_change'])})" for r in rows))
fig = canvas(880, 600)
ax = 560
for k, r in enumerate(rows):
    yc, w = 540 - k * 116, r["change"] / 1e6 * 1.45
    rect(fig, min(ax, ax + w), yc - 36, max(ax, ax + w), yc + 36, GREEN if w > 0 else RED)
    val = f"<b>{m(r['change'] / 1e6)}</b>  <span style='color:{MUTED}'>{signed(r['pct_change'])}</span>"
    if w > 0:
        text(fig, ax - 16, yc, NAMES[r["country_name"]], 28, anchor="right"); text(fig, ax + w + 16, yc, val, 26)
    else:
        text(fig, ax + 16, yc, NAMES[r["country_name"]], 28); text(fig, ax + w - 16, yc, val, 26, anchor="right")
fig.add_shape(type="line", x0=ax, x1=ax, y0=0, y1=600, line=dict(color=INK, width=3))
fig.write_image(OUT / "r06_partners.png", scale=2)

# R07 · categories (five largest falls in value)
cat = compare_years(imp, "commodity_category").set_index("commodity_category")
prod = compare_years(imp, "commodity_no").set_index("commodity_no")["pct_change"]
kg = imp.pivot_table(index="commodity_no", columns="year", values="weight_kg", aggfunc="sum")
kgc = pct_change(kg[2026], kg[2025])
jeeps = imp[imp["commodity_name"].str.contains("JEEPS", na=False)].groupby("year")["price_bhd"].sum()
five = cat.nsmallest(5, "change").sort_values("pct_change").index
SUB = {"Mineral Products": ("Mineral products", f"Iron ore {signed(prod[26011100])}"),
       "Transportation": ("Transport", f"SUVs and jeeps {signed(pct_change(jeeps[2026], jeeps[2025]))}"),
       "Machinery / Electrical": ("Machinery", f"Aircraft engine parts {signed(prod[84091000])}"),
       "Chemicals & Allied Industries": ("Chemicals", f"Alumina {signed(prod[28182000])}"),
       "Foodstuffs": ("Food", f"Refined sugar {signed(prod[17019911])}")}
print(f"[R07] {[(SUB[c][0], round(cat.loc[c, 'pct_change'], 1)) for c in five]}; iron ore by weight {kgc[26011100]:+.1f}%, alumina by weight {kgc[28182000]:+.1f}%")
fig = canvas(880, 600)
ax = 420
for k, c in enumerate(five):
    yc, pc = 540 - k * 120, cat.loc[c, "pct_change"]
    text(fig, 0, yc + 16, f"<b>{SUB[c][0]}</b>", 28); text(fig, 0, yc - 20, SUB[c][1], 22, MUTED)
    rect(fig, ax, yc - 24, ax - pc * 4.0, yc + 24, RED)
    text(fig, ax - pc * 4.0 + 14, yc, signed(pc), 30, RED, HEAD)
fig.add_shape(type="line", x0=ax, x1=ax, y0=20, y1=590, line=dict(color=INK, width=3))
fig.write_image(OUT / "r07_categories.png", scale=2)

# R08 · single-supplier products (share in Jan–Sep 2025, change since the blockade)
pre = df[(df["trade_type"] == "import") & (df["year"] == 2025) & df["month"].isin(range(1, 10))]
bs = pre.groupby(["commodity_no", "country_name", "region"])["price_bhd"].sum().reset_index()
bs["total"] = bs.groupby("commodity_no")["price_bhd"].transform("sum"); bs["share"] = bs["price_bhd"] / bs["total"] * 100
main = bs.sort_values("share", ascending=False).drop_duplicates("commodity_no").set_index("commodity_no")
six = main[(main["share"] >= 60) & (main["total"] >= 15e6) & (main["region"] != "GCC")].nlargest(6, "total")
LAB = {28182000: "Alumina", 26011100: "Iron ore", 85171300: "Smartphones", 87032431: "Large SUVs", 84111200: "Jet engines", 27082000: "Pitch coke"}
CTRY = {"AUSTRALIA": "Australia", "BRAZIL": "Brazil", "CHINA": "China", "JAPAN": "Japan", "FRANCE": "France"}
print(f"[R08] six = {six['total'].sum() / pre['price_bhd'].sum() * 100:.1f}% of Jan–Sep 2025 imports; "
      + "; ".join(f"{LAB[c]} {CTRY[r['country_name']]} {r['share']:.0f}% {r['total'] / 1e6:.0f}m since {signed(prod[c])}" for c, r in six.iterrows()))
fig = canvas(880, 660)
for k, (code, r) in enumerate(six.iterrows()):
    yc = 600 - k * 108
    text(fig, 0, yc + 22, f"<b>{LAB[code]}</b>  <span style='color:{MUTED}'>{CTRY[r['country_name']]} {r['share']:.0f}%</span>", 25)
    rect(fig, 0, yc - 22, 520, yc, TRACK); rect(fig, 0, yc - 22, 520 * r["share"] / 100, yc, RED)
    ch = prod[code]
    text(fig, 880, yc, signed(ch), 30, RED if ch < 0 else GREEN, HEAD, anchor="right")
fig.add_shape(type="line", x0=312, x1=312, y0=0, y1=636, line=dict(color=INK, width=2, dash="dot"))
text(fig, 312, 650, "60% from one country", 19, anchor="center")
text(fig, 880, 650, "since the blockade", 19, MUTED, anchor="right")
fig.write_image(OUT / "r08_single_suppliers.png", scale=2)

# R09 · alumina in BHD
al = imp[imp["commodity_no"] == 28182000].pivot_table(index="country_name", columns="year", values="price_bhd", aggfunc="sum").fillna(0) / 1e6
four = ["INDONESIA", "SAUDI ARABIA", "INDIA", "VIETNAM"]
loss = al.loc["AUSTRALIA", 2025] - al.loc["AUSTRALIA", 2026]
print(f"[R09] alumina {al[2025].sum():.0f}m -> {al[2026].sum():.0f}m; Australia {al.loc['AUSTRALIA', 2025]:.0f} -> {al.loc['AUSTRALIA', 2026]:.0f} (loss {loss:.0f}); "
      f"four suppliers {al.loc[four, 2026].sum():.0f}m (2025 {al.loc[four, 2025].sum():.1f}m) = {al.loc[four, 2026].sum() / loss * 100:.0f}% of the loss; "
      f"Australia share {al.loc['AUSTRALIA', 2025] / al[2025].sum() * 100:.0f}% -> {al.loc['AUSTRALIA', 2026] / al[2026].sum() * 100:.0f}%; {al.loc[four, 2026].round(1).to_dict()}")
fig = canvas(880, 290)
scale = 640 / al[2025].sum()
for yc, year in [(215, 2025), (75, 2026)]:
    text(fig, 0, yc, str(year), 30, INK, HEAD)
    x0 = 110
    for country, color in [("AUSTRALIA", RED), ("INDONESIA", DARKBLUE), ("SAUDI ARABIA", GREEN), ("INDIA", ORANGE), ("VIETNAM", BLUE), ("OTHER", GREY)]:
        v = al[year].drop(["AUSTRALIA"] + four).sum() if country == "OTHER" else al.loc[country, year]
        if v < 0.5:
            continue
        rect(fig, x0, yc - 38, x0 + v * scale - 3, yc + 38, color)
        if country == "AUSTRALIA":
            text(fig, x0 + 20, yc, f"Australia <b>{v:,.0f}m</b>", 24, CREAM)
        x0 += v * scale
    text(fig, x0 + 14, yc, f"{al[year].sum():,.0f}m", 26, INK, HEAD)
fig.write_image(OUT / "r09_alumina.png", scale=2)

# R10 · export drops
er = compare_periods(df[df["trade_type"] == "export"], "region")
gas = compare_years(exp[exp["commodity_no"].isin([31021000, 29051100])], "commodity_no").set_index("commodity_no")["pct_change"]
drops = compare_years(exp[exp["region"] == "Non-GCC"], ["country_name", "commodity_name"]).nsmallest(5, "change")
print(f"[R10] exports by region\n{er.round(1).to_string()}\n[R10] urea {gas[31021000]:+.1f}%, methanol {gas[29051100]:+.1f}%; drops "
      + "; ".join(f"{r['country_name'].title()} {m(r['change'] / 1e6)}" for _, r in drops.iterrows()))
fig = canvas(880, 470)
ax = 230
for k, (_, r) in enumerate(drops.iterrows()):
    yc = 425 - k * 92
    name = {"UNITED STATES OF AMERICA": "USA"}.get(r["country_name"], r["country_name"].title())
    text(fig, 0, yc, f"<b>{name}</b>", 26)
    w = -r["change"] / 1e6 * 6.4
    rect(fig, ax, yc - 22, ax + w, yc + 22, RED)
    text(fig, ax + w + 14, yc, m(r["change"] / 1e6), 28, RED, HEAD)
fig.add_shape(type="line", x0=ax, x1=ax, y0=0, y1=470, line=dict(color=INK, width=3))
fig.write_image(OUT / "r10_export_drops.png", scale=2)
print("wrote r06–r10 charts")
