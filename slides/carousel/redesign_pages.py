"""Write the redesigned carousel pages R01, R03, R06–R12 (R02, R04, R05 are the pilot pages).

    uv run python slides/carousel/redesign_pages.py [--local]

Template per slide: kicker (1 line) · headline (a finding, ≤ 2 lines) · one hero (number or chart) ·
one takeaway sentence. No footnotes: method on R02, sources on R12. Figures come from charts_redesign.py.
Chart images are referenced as CHART:<file>; --local points them at slides/carousel/charts for preview.py,
otherwise at the uploaded /_blob/ ids listed in blobs.txt.
"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
PROJECT, CHARTS = HERE / "project", HERE / "charts"
LOCAL = "--local" in sys.argv
BLOB = {name: f"/_blob/{blob}" for blob, name in (l.split() for l in (HERE / "blobs.txt").read_text().splitlines() if l.strip())}


def chart(name):
    return (CHARTS / name).as_uri() if LOCAL else BLOB[name]


HEAD = '''<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<title>{title}</title>
<script src="./support.js"></script>
</head>
<body>
<x-dc>
<helmet>
<link rel="preconnect" href="https://fonts.googleapis.com">
<link href="https://fonts.googleapis.com/css2?family=Archivo+Black&amp;family=Inter:wght@300;400;500&amp;display=swap" rel="stylesheet">
<style>
body{{margin:0}}
a{{color:#231F20}}a:hover{{color:#FC2834}}
</style>
</helmet>
<div style="width: 1080px; height: 1440px; position: relative; overflow: hidden; background: #FDF9E2; font-family: 'Inter', system-ui, sans-serif; color: #231F20">
'''
FOOT = '''
</div>
</x-dc>
<script type="text/x-dc" data-dc-script data-props='{"$preview":{"width":1080,"height":1440}}'>
class Component extends DCLogic {
  renderVals() {
    return {};
  }
}
</script>
</body>
</html>
'''
H = "font-family: 'Arial Black', 'Archivo Black', sans-serif; font-weight: 900"
KICK = "margin: 0; font-size: 28px; color: #69655E"
B = 'style="font-weight: 500"'


def dot(x, y, size=26):
    return f'<div aria-hidden="true" style="position: absolute; left: {x}px; top: {y}px; width: {size}px; height: {size}px; border-radius: 50%; background: #231F20"></div>'


def header(kicker, title, size=64, top=110, left=96, width=880, extra=""):
    return f'''  <div style="position: absolute; left: {left}px; top: {top}px; width: {width}px; display: flex; flex-direction: column">
    <p style="{KICK}">{kicker}</p>
    <h1 style="margin: 16px 0 0; {H}; font-size: {size}px; line-height: 1.05">{title}</h1>{extra}
  </div>
'''


def img(name, alt, top, h, left=96, w=880):
    return f'  <img src="{chart(name)}" alt="{alt}" style="position: absolute; left: {left}px; top: {top}px; width: {w}px; height: {h}px">\n'


def take(textv, top, left=96, width=860, size=30):
    return f'  <p style="position: absolute; left: {left}px; top: {top}px; width: {width}px; margin: 0; font-size: {size}px; font-weight: 300; line-height: 1.35">{textv}</p>\n'


def grid(rows):
    """Before → since comparison: rows of (label, dot colour, before, since, since colour)."""
    arrow = '<svg aria-hidden="true" width="36" height="22" viewBox="0 0 40 24"><path d="M0 12 H34 M24 2 L36 12 L24 22" fill="none" stroke="#231F20" stroke-width="4"></path></svg>'
    cells = '<span></span><p style="margin: 0; font-size: 20px; color: #69655E">Before · Jan–Feb</p><span></span><p style="margin: 0; font-size: 20px; color: #69655E">Since the blockade · Mar–Sep</p>\n'
    for name, dotc, before, sincev, bg in rows:
        cells += (f'      <p style="margin: 0; font-size: 28px; font-weight: 500; display: flex; align-items: center; gap: 12px"><span aria-hidden="true" style="width: 22px; height: 22px; border-radius: 50%; background: {dotc}"></span>{name}</p>\n'
                  f'      <div style="padding: 10px 20px; border-radius: 14px; background: #ECE6D2"><p style="margin: 0; {H}; font-size: 40px; line-height: 1.1; color: #8A857A">{before}</p></div>\n'
                  f'      {arrow}\n'
                  f'      <div style="padding: 10px 20px; border-radius: 14px; background: {bg}"><p style="margin: 0; {H}; font-size: 52px; line-height: 1.1; color: #FDF9E2">{sincev}</p></div>\n')
    return f'''
    <div style="margin-top: 36px; display: grid; grid-template-columns: 300px auto 36px auto; column-gap: 18px; row-gap: 14px; align-items: center; justify-content: start">
      {cells}    </div>'''


pages = {}

# ---------------------------------------------------------------- R01 · cover
pages["R01"] = HEAD.format(title="Cover – Bahrain relies on imports") + f'''
  <div aria-hidden="true" style="position: absolute; left: -60px; top: -240px; width: 470px; height: 380px; box-sizing: border-box; border-right: 48px solid #00AA59; border-bottom: 48px solid #00AA59; border-bottom-right-radius: 130px"></div>
  <div aria-hidden="true" style="position: absolute; left: 340px; top: 52px; width: 46px; height: 46px; border-radius: 50%; background: #231F20"></div>
  <div aria-hidden="true" style="position: absolute; left: 760px; top: 130px; width: 250px; height: 250px; border-radius: 50%; background: #FEA000"></div>
  <div aria-hidden="true" style="position: absolute; left: 0px; top: 1222px; width: 1140px; height: 56px; border-radius: 28px; background: #FC2834"></div>
  <div aria-hidden="true" style="position: absolute; left: 0px; top: 1306px; width: 1140px; height: 56px; border-radius: 28px; background: #FC2834"></div>
  <div aria-hidden="true" style="position: absolute; left: 930px; top: 330px; width: 260px; height: 1200px; box-sizing: border-box; border-top: 44px solid #43AAC7; border-left: 44px solid #43AAC7; border-top-left-radius: 120px"></div>
  {dot(616, 1228, 44)}
  {dot(616, 1312, 44)}

  <div style="position: absolute; left: 96px; top: 330px; width: 800px; display: flex; flex-direction: column">
    <svg aria-hidden="true" width="90" height="90" viewBox="0 0 100 100" style="display: block; margin-bottom: 28px">
      <polygon points="6,6 68,6 68,27 42,27 94,79 79,94 27,42 27,68 6,68" fill="#231F20"></polygon>
    </svg>
    <p style="margin: 0 0 14px; font-size: 26px">Bahrain’s non-oil trade · 2025 vs 2026</p>
    <h1 style="margin: 0; {H}; font-size: 80px; line-height: 1.0; text-transform: uppercase">Bahrain relies<br>on imports.</h1>
    <p style="margin: 16px 0 0; {H}; font-size: 48px; line-height: 1.1; color: #FC2834">Hormuz showed how much.</p>
    <p style="margin: 40px 0 0; font-size: 30px; font-weight: 300; line-height: 1.4">Since the Strait of Hormuz closed in March 2026, <strong {B}>our imports fell 30%</strong>.</p>
    <p style="margin: 48px 0 0; font-size: 27px; font-weight: 500">Research by Maryam Fadhel &amp; Batool Alsayed</p>
  </div>
''' + FOOT

# ---------------------------------------------------------------- R03 · most of our trade is imports
pages["R03"] = HEAD.format(title="Most of our trade is imports") + f'''
  <div aria-hidden="true" style="position: absolute; left: 1000px; top: -20px; width: 30px; height: 1480px; background: #FC2834"></div>
  <div aria-hidden="true" style="position: absolute; left: 1044px; top: -20px; width: 30px; height: 1480px; background: #FC2834"></div>
  {dot(1002, 210)}
  {dot(1046, 210)}
  <div aria-hidden="true" style="position: absolute; left: 880px; top: 1290px; width: 240px; height: 240px; border-radius: 50%; background: #FEA000"></div>
''' + header("Non-oil trade value, Jan–Sep 2025, before the conflict", "Most of our trade<br>is imports") + img(
    "p02_trade_split.png", "Share of non-oil trade value, Jan–Sep 2025: imports 55.5% (BHD 4,558m), exports 37.4% (BHD 3,073m), re-exports 7.1% (BHD 583m)", 360, 720) + f'''
  <div style="position: absolute; left: 96px; top: 1120px; width: 760px; display: flex; flex-direction: column">
    <div aria-hidden="true" style="height: 14px; background: #231F20"></div>
    <div style="border: 3px solid #231F20; border-top: 0; padding: 24px 28px; display: flex; align-items: center; gap: 26px">
      <p style="margin: 0; flex: none; {H}; font-size: 76px; line-height: 0.9; color: #FC2834">22%</p>
      <p style="margin: 0; font-size: 28px; font-weight: 300; line-height: 1.35">of our imports were raw materials we process and export, <strong {B}>mainly alumina and iron ore</strong>.</p>
    </div>
  </div>
''' + FOOT

# ---------------------------------------------------------------- R06 · partners
pages["R06"] = HEAD.format(title="We lost most from Brazil and Australia") + f'''
  <div aria-hidden="true" style="position: absolute; left: 1000px; top: -20px; width: 30px; height: 1480px; background: #00AA59"></div>
  <div aria-hidden="true" style="position: absolute; left: 1044px; top: -20px; width: 30px; height: 1480px; background: #00AA59"></div>
  {dot(1002, 150)}
  {dot(1046, 150)}
  <div aria-hidden="true" style="position: absolute; left: -20px; top: 1370px; width: 1140px; height: 34px; background: #3266A6"></div>
  {dot(560, 1374)}
''' + header("Import value by partner, since the blockade vs 2025", "We lost most from<br>Brazil and Australia") + img(
    "r06_partners.png", "Biggest changes in import value by partner, March to September 2026 vs 2025: Saudi Arabia +72m (+37%), UAE +47m (+16%), China −138m (−29%), Australia −199m (−65%), Brazil −228m (−83%)", 380, 600) + take(
    f"Brazil and Australia supply the <strong {B}>iron ore and alumina</strong> behind our biggest exports.", 1050, width=820) + FOOT

# ---------------------------------------------------------------- R07 · categories
pages["R07"] = HEAD.format(title="Mineral products fell the most") + f'''
  <div aria-hidden="true" style="position: absolute; left: 897px; top: -169px; width: 260px; height: 260px; border-radius: 50%; background: #FEA000"></div>
  <div aria-hidden="true" style="position: absolute; left: -40px; top: 1340px; width: 1200px; height: 34px; background: #FC2834"></div>
  {dot(700, 1344)}
''' + header("Import value by category, since the blockade vs 2025", "Mineral products<br>fell the most") + img(
    "r07_categories.png", "The five categories with the largest falls in import value, March to September 2026 vs 2025: mineral products −79% (iron ore −90%), transport −46% (SUVs and jeeps −62%), machinery −33% (aircraft engine parts −75%), food −22% (refined sugar −57%), chemicals −22% (alumina −39%)", 380, 600) + f'''
  <div style="position: absolute; left: 96px; top: 1050px; width: 860px; display: flex; flex-direction: column">
    <div aria-hidden="true" style="height: 14px; background: #231F20"></div>
    <div style="border: 3px solid #231F20; border-top: 0; padding: 24px 28px; display: flex; align-items: center; gap: 26px">
      <p style="margin: 0; flex: none; {H}; font-size: 76px; line-height: 0.9; color: #FC2834">−92%</p>
      <p style="margin: 0; font-size: 28px; font-weight: 300; line-height: 1.35">iron ore <strong {B}>by weight</strong>, so this was lost supply, not just lower prices.</p>
    </div>
  </div>
''' + FOOT

# ---------------------------------------------------------------- R08 · single suppliers
pages["R08"] = HEAD.format(title="Six big imports depended on one far-away country") + f'''
  <div aria-hidden="true" style="position: absolute; left: 1010px; top: 60px; width: 200px; height: 1240px; box-sizing: border-box; border-left: 34px solid #43AAC7; border-top: 34px solid #43AAC7; border-bottom: 34px solid #43AAC7; border-top-left-radius: 100px; border-bottom-left-radius: 100px"></div>
  {dot(1014, 230)}
  <div aria-hidden="true" style="position: absolute; left: -40px; top: 1340px; width: 454px; height: 200px; box-sizing: border-box; border-top: 34px solid #FEA000; border-right: 34px solid #FEA000; border-top-right-radius: 100px"></div>
''' + header("Imports in Jan–Sep 2025, before the conflict", "Six big imports relied<br>on one far-away country", size=56, width=860) + img(
    "r08_single_suppliers.png", "The six largest imports from outside the GCC that got 60% or more from one country in Jan–Sep 2025, with their change since the blockade: alumina, Australia 96%, −39%; iron ore, Brazil 71%, −90%; smartphones, China 74%, −13%; large SUVs, Japan 72%, −69%; jet engines, France 66%, +15%; pitch coke, China 67%, −63%", 360, 660) + f'''
  <div style="position: absolute; left: 96px; top: 1090px; width: 860px; display: flex; align-items: center; gap: 30px">
    <p style="margin: 0; flex: none; {H}; font-size: 140px; line-height: 0.9">24%</p>
    <p style="margin: 0; font-size: 30px; font-weight: 300; line-height: 1.35">of our imports were these six products. <strong {B}>Four fell by half or more.</strong></p>
  </div>
''' + FOOT

# ---------------------------------------------------------------- R09 · alumina
legend = "".join(
    f'<div style="display: flex; align-items: center; gap: 12px"><span aria-hidden="true" style="width: 22px; height: 22px; border-radius: 50%; background: {c}; flex: none"></span><span><strong {B}>{n}</strong> <span style="color: #69655E">{v}</span></span></div>'
    for c, n, v in [("#3266A6", "Indonesia", "26m"), ("#00AA59", "Saudi Arabia", "24m, up from 4m"), ("#FEA000", "India", "18m"), ("#43AAC7", "Vietnam", "11m")])
pages["R09"] = HEAD.format(title="New suppliers replaced 40% of lost alumina") + f'''
  <div aria-hidden="true" style="position: absolute; left: 900px; top: -40px; width: 300px; height: 300px; box-sizing: border-box; border-left: 30px solid #00AA59; border-bottom: 30px solid #00AA59; border-bottom-left-radius: 100px"></div>
  {dot(902, 80)}
  <div aria-hidden="true" style="position: absolute; left: -20px; top: 1360px; width: 1120px; height: 30px; background: #3266A6"></div>
  {dot(420, 1362)}
  <div aria-hidden="true" style="position: absolute; left: 860px; top: 1270px; width: 240px; height: 240px; border-radius: 50%; background: #FEA000"></div>
''' + header("Alumina import value, since the blockade vs 2025", "New suppliers made up<br>40% of the lost alumina", size=56, width=800) + f'''
  <p style="position: absolute; left: 96px; top: 330px; width: 860px; margin: 0; font-size: 30px; font-weight: 300; line-height: 1.38">We lost <strong {B}>193m</strong> of Australian alumina. Four other countries sent <strong {B}>79m</strong>.</p>
''' + img("r09_alumina.png", "Alumina import value, March to September: 2025 total 287m, almost all from Australia (283m). 2026 total 174m: Australia 91m, Indonesia 26m, Saudi Arabia 24m, India 18m, Vietnam 11m, other 4m", 450, 290) + f'''
  <div style="position: absolute; left: 216px; top: 780px; display: flex; flex-direction: column; gap: 14px; font-size: 28px">{legend}</div>
''' + take(f"Indonesia, India and Vietnam sent us <strong {B}>no alumina</strong> before the blockade.", 1080, width=800) + FOOT

# ---------------------------------------------------------------- R10 · exports
pages["R10"] = HEAD.format(title="Our exports beyond the Strait halved") + f'''
  <div aria-hidden="true" style="position: absolute; left: -40px; top: -200px; width: 300px; height: 360px; box-sizing: border-box; border-right: 30px solid #FC2834; border-bottom: 30px solid #FC2834; border-bottom-right-radius: 90px"></div>
  {dot(232, 30)}
  <div aria-hidden="true" style="position: absolute; left: 880px; top: 1290px; width: 300px; height: 250px; box-sizing: border-box; border-left: 30px solid #FEA000; border-top: 30px solid #FEA000; border-top-left-radius: 90px"></div>
''' + header("Export value, vs the same months of 2025", "Our exports beyond<br>the Strait halved", top=190, extra=grid([
    ("To the GCC", "#00AA59", "−1%", "−3%", "#231F20"),
    ("To everyone else", "#FC2834", "−6%", "−52%", "#FC2834")])) + f'''
  <p style="position: absolute; left: 96px; top: 640px; margin: 0; font-size: 24px; color: #69655E">Biggest drops since the blockade: aluminium alloy, by country (BHD)</p>
''' + img("r10_export_drops.png", "Biggest export drops to non-GCC markets, March to September 2026 vs 2025, all unwrought aluminium alloy: USA −65m, Spain −51m, Mexico −46m, Italy −42m, Netherlands −40m", 690, 470) + take(
    f"Even urea and methanol, made from our own gas, <strong {B}>fell about 90%</strong>.", 1200, width=760) + FOOT

# ---------------------------------------------------------------- R11 · what we learned
items = [("#00AA59", "+17%", "GCC imports kept rising", "More GCC sourcing, with a plan B for the causeway, our only road link. It closed briefly on 7 Apr."),
         ("#FC2834", "24%", "One-country imports were the weak point", "A second supplier for anything over 60% from one country, starting with alumina and iron ore."),
         ("#3266A6", "−52%", "Far export markets fell away", "Other routes out for aluminium, urea and methanol."),
         ("#FEA000", "40%", "New suppliers filled part of the alumina gap", "Keep them after the strait reopens, and compare cost per tonne.")]
body = ""
for k, (c, n, t, nxt) in enumerate(items):
    y = 300 + k * 240
    body += f'''  <div aria-hidden="true" style="position: absolute; left: -20px; top: {y + 44}px; width: 220px; height: 52px; background: {c}"></div>
  <div style="position: absolute; left: 120px; top: {y}px; width: 140px; height: 140px; box-sizing: border-box; border-radius: 50%; border: 6px solid #FDF9E2; background: {c}; display: flex; align-items: center; justify-content: center">
    <p style="margin: 0; {H}; font-size: 34px; color: #FDF9E2">{n}</p>
  </div>
  <div style="position: absolute; left: 300px; top: {y + 8}px; width: 690px; display: flex; flex-direction: column; gap: 10px">
    <p style="margin: 0; font-size: 32px; font-weight: 500; line-height: 1.2">{t}</p>
    <p style="margin: 0; font-size: 25px; line-height: 1.38"><strong style="{H}; color: {c}">Next:</strong> {nxt}</p>
  </div>
'''
pages["R11"] = HEAD.format(title="What we learned") + f'''
  <div aria-hidden="true" style="position: absolute; left: 900px; top: -40px; width: 300px; height: 260px; box-sizing: border-box; border-left: 30px solid #43AAC7; border-bottom: 30px solid #43AAC7; border-bottom-left-radius: 100px"></div>
  {dot(902, 70)}
  <h1 style="position: absolute; left: 96px; top: 100px; margin: 0; {H}; font-size: 64px; line-height: 1.05">What we<br>learned</h1>
{body}  <p style="position: absolute; left: 96px; top: 1290px; width: 880px; margin: 0; padding-top: 20px; border-top: 3px solid #231F20; font-size: 26px; font-weight: 500">Research by Maryam Fadhel &amp; Batool Alsayed</p>
''' + FOOT

# ---------------------------------------------------------------- R12 · full research and sources
sources = [("Trade data", "Bahrain Open Data Portal, Information &amp; eGovernment Authority (iGA). 2026 figures as published; they may be revised. Non-oil: crude oil and fuel are not included."),
           ("Blockade dates", "Wikipedia, “2026 Strait of Hormuz crisis”; CNBC, 18 Jun 2026; WTO Strait of Hormuz Trade Tracker."),
           ("King Fahd Causeway", "AP, 7 Apr 2026, “Bridge linking Saudi Arabia to Bahrain closed over Iranian threats”."),
           ("Shipping routes", "Bahrain Customs, via News of Bahrain, “Alternative routes kept cargo flowing”; Reuters via Kitco, 20 Mar 2026.")]
src = "".join(f'<div style="display: flex; flex-direction: column; gap: 4px"><p style="margin: 0; font-size: 24px; font-weight: 500">{h}</p><p style="margin: 0; font-size: 21px; line-height: 1.4; color: #69655E">{t}</p></div>' for h, t in sources)
pages["R12"] = HEAD.format(title="See the full research") + f'''
  <div aria-hidden="true" style="position: absolute; left: -20px; top: 1330px; width: 1120px; height: 30px; background: #00AA59"></div>
  <div aria-hidden="true" style="position: absolute; left: -20px; top: 1386px; width: 1120px; height: 30px; background: #FC2834"></div>
  {dot(300, 1332)}
  {dot(760, 1388)}
''' + header("Code, data and the full analysis", "See the full<br>research", extra=f'''
    <p style="margin: 20px 0 0; {H}; font-size: 32px; color: #FC2834">bahrain-trade.projects.memef.dev</p>''', width=700) + f'''
  <img src="/_blob/d69b079a4f095fbd6709e613ccc926e4" alt="QR code linking to bahrain-trade.projects.memef.dev" style="position: absolute; left: 820px; top: 120px; width: 160px; height: 160px">
  <div style="position: absolute; left: 96px; top: 470px; width: 880px; display: flex; flex-direction: column; gap: 26px; padding-top: 30px; border-top: 3px solid #231F20">
    <p style="margin: 0; {H}; font-size: 34px">Sources</p>
    {src}
  </div>
''' + FOOT

for name, html in pages.items():
    (PROJECT / f"{name}.dc.html").write_text(html)
print("wrote", ", ".join(pages), "(local preview)" if LOCAL else "")
