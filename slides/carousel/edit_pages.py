"""Apply the Jan–Sep review edits to the carousel pages and build the option-B copies.

Run once from the repository root on the pages downloaded from the canvas:
    uv run python slides/carousel/edit_pages.py
Option A pages keep their file names; option B copies are written as <name>_B.dc.html.
Figures come from slides/carousel/charts.py (printed when it runs).
"""
import json
from pathlib import Path

PROJECT = Path(__file__).resolve().parent / "project"

BLOB = {
    "p02": "/_blob/040495734f26a87c835bd3cf49bacd63",
    "p03a": "/_blob/65e3a6637c50807a5c736ce6283e8be4",
    "p03b": "/_blob/3134df2107f9607f3c1960b1012d6404",
    "p04": "/_blob/21dd6047aad4212561cd8ed9a802ed7e",
    "p05": "/_blob/f53691b17fc227a5cd466308d033c14a",
    "p06": "/_blob/afb68b9c0d8ca1bd6aa5e2bbab66029c",
    "p07": "/_blob/72b64d4bdf3fd08c2602e6d27830ed52",
    "p08a": "/_blob/75ebc86ac8c08e6b0fd44a8dff7bef7f",
    "p08b": "/_blob/36e9db5685512fa2a170a24db0f1adea",
    "p09a": "/_blob/e896ccceff6016e78f83ee397f9609dd",
    "p09b": "/_blob/03a5156401ccf7142919d0dbd4690bf2",
    "p10": "/_blob/15bfc435c407747eec49b6ff79c34852",
}
MUTED = "#69655E"
SRC = f"font-size: 18px; line-height: 1.4; color: {MUTED}"


def edit(text, pairs):
    for old, new in pairs:
        assert text.count(old) == 1, (old[:120], text.count(old))
        text = text.replace(old, new)
    return text


def between(text, start, end, new):
    """Replace from `start` up to (not including) `end`."""
    i, j = text.index(start), text.index(end, text.index(start))
    return text[:i] + new + text[j:]


pages = {p.name: p.read_text() for p in PROJECT.glob("*.dc.html") if not p.name.endswith("_B.dc.html")}
out_a, out_b = {}, {}

# ---------------------------------------------------------------- cover
t = pages["Main.dc.html"]
t = between(t, '<div style="position: absolute; left: 96px; top: 236px;', "\n</div>\n</x-dc>", f'''<div style="position: absolute; left: 96px; top: 190px; width: 800px; display: flex; flex-direction: column">
    <svg aria-hidden="true" width="90" height="90" viewBox="0 0 100 100" style="display: block; margin-bottom: 28px">
      <polygon points="6,6 68,6 68,27 42,27 94,79 79,94 27,42 27,68 6,68" fill="#231F20"></polygon>
    </svg>
    <p style="margin: 0 0 14px; font-size: 26px; font-weight: 400; letter-spacing: 0.01em; white-space: nowrap">Bahrain's non-oil trade · Jan–Sep 2025 vs 2026 (YoY)</p>
    <h1 style="margin: 0; font-family: 'Arial Black', 'Archivo Black', sans-serif; font-weight: 900; font-size: 72px; line-height: 1.0; letter-spacing: -0.005em; text-transform: uppercase">Bahrain relies<br>on imports.</h1>
    <p style="margin: 14px 0 0; font-family: 'Arial Black', 'Archivo Black', sans-serif; font-weight: 900; font-size: 44px; line-height: 1.1; color: #FC2834">Hormuz showed how much.</p>
    <p style="margin: 24px 0 0; font-size: 28px; font-weight: 500; line-height: 1.35">Non-oil imports fell 30% between March and September 2026 compared with 2025.</p>
    <p style="margin: 30px 0 0; font-size: 25px; font-weight: 300; line-height: 1.45">The 2026 regional conflict raised concerns about Bahrain’s supply chain resilience. This study compares Bahrain’s foreign trade between January and September of 2025 and 2026, before and since the blockade began, to identify the most affected commodities, trading partners and potential supply chain vulnerabilities.</p>
    <p style="margin: 22px 0 0; font-size: 22px; font-weight: 400; line-height: 1.45">Strait of Hormuz: declared closed 2 Mar 2026¹ · partly reopened 18 Jun² · closed again from 8 Jul¹</p>
    <p style="margin: 30px 0 0; font-size: 27px; font-weight: 500">Research by Maryam Fadhel &amp; Batool Alsayed</p>
  </div>

  <p style="position: absolute; left: 96px; top: 1374px; width: 900px; margin: 0; {SRC}">¹ Wikipedia, “2026 Strait of Hormuz crisis” · ² CNBC, 18 Jun 2026, “Strait of Hormuz reopening may take weeks to ease shipping backlog”</p>
''')
out_a["Main.dc.html"] = out_b["Main.dc.html"] = t

# ---------------------------------------------------------------- page 2
t = edit(pages["P02.dc.html"], [
    ("Non-oil trade value, Feb–Sep 2025, before the conflict", "Non-oil trade value, Jan–Sep 2025, before the conflict"),
    ('src="/_blob/c1c8f3eb1b661c5327e11fed4afcdc48" alt="Share of non-oil trade value, Feb–Sep 2025: imports 55.7% (BHD 4,061m), exports 37.3% (BHD 2,723m), re-exports 7.0% (BHD 512m)"',
     f'src="{BLOB["p02"]}" alt="Share of non-oil trade value, Jan–Sep 2025: imports 55.5% (BHD 4,558m), exports 37.4% (BHD 3,073m), re-exports 7.1% (BHD 583m)"'),
    ('top: 1130px; width: 760px; display: flex; flex-direction: column">', 'top: 1110px; width: 760px; display: flex; flex-direction: column">'),
    (">21%</p>", ">22%</p>"),
    ('of our imports were raw materials we process and export, <strong style="font-weight: 500">mainly alumina and iron ore</strong></p>',
     'of our imports were raw materials we process and export: <strong style="font-weight: 500">alumina and iron ore (19%)</strong>, plus petroleum coke, pitch coke and aluminium fluoride</p>'),
    ("\n\n</div>\n</x-dc>", f'\n\n  <p style="position: absolute; left: 96px; top: 1292px; width: 760px; margin: 0; {SRC}">All figures are trade values in BHD. Changes reflect both quantities and prices.</p>\n\n</div>\n</x-dc>'),
])
out_a["P02.dc.html"] = out_b["P02.dc.html"] = t

# ---------------------------------------------------------------- page 3 (option A: conflict period + footnote; B: phases)
t = edit(pages["P02B.dc.html"], [
    ("Monthly non-oil trade value in BHD, Feb 2025 – Sep 2026", "Monthly non-oil trade value in BHD, Jan 2025 – Sep 2026"),
])
img = t[t.index('<img src="/_blob/2d6395e341ee072165c7e68db9d63d6a"'):]
img = img[:img.index(">") + 1]
alt = ("Monthly non-oil trade value in BHD, January 2025 to September 2026, one line each for imports, exports and re-exports. "
       "All three fell in March 2026: imports from 523m to 221m, exports from 326m to 250m, re-exports from 71m to 17m.")
foot_a = (f'<p style="position: absolute; left: 96px; top: 1196px; width: 880px; margin: 0; {SRC}">* Conflict period: from the strikes on Iran on 28 Feb 2026. '
          'The Strait of Hormuz was declared closed on 2 Mar, partly reopened on 18 Jun and was closed again from 8 Jul; in Sep, traffic was still about a tenth of normal. '
          'Sources: Wikipedia, “2026 Strait of Hormuz crisis”; CNBC, 18 Jun 2026; WTO Strait of Hormuz Trade Tracker.</p>')
foot_b = (f'<p style="position: absolute; left: 96px; top: 1196px; width: 880px; margin: 0; {SRC}">Shading: closed from 2 Mar 2026 (after strikes on Iran on 28 Feb), partly reopened 18 Jun – 8 Jul, closed again from 8 Jul; in Sep, traffic was still about a tenth of normal. '
          'Sources: Wikipedia, “2026 Strait of Hormuz crisis”; CNBC, 18 Jun 2026; WTO Strait of Hormuz Trade Tracker.</p>')
for out, key, foot, extra in [(out_a, "p03a", foot_a, " The period since 28 February 2026 is shaded as the conflict period."),
                              (out_b, "p03b", foot_b, " Shading marks the blockade phases: closed from 2 March, partly reopened 18 June to 8 July, closed again from 8 July.")]:
    new_img = f'<img src="{BLOB[key]}" alt="{alt}{extra}" style="position: absolute; left: 96px; top: 360px; width: 880px; height: 820px">'
    out["P02B.dc.html"] = t.replace(img, new_img + "\n\n  " + foot)

# ---------------------------------------------------------------- page 4
t = edit(pages["P03.dc.html"], [
    ('white-space: nowrap">Non-oil trade value, Feb–Sep 2025 vs 2026 (YoY)', 'white-space: nowrap">Non-oil trade value (BHD m), Jan–Sep 2025 vs 2026 (YoY)'),
    ("Over a quarter of<br>our trade was lost", "Our trade value<br>fell by 23%"),
    ('src="/_blob/1968a2dff976735c98b4a0ff6dfbedb3" alt="Non-oil trade value, Feb–Sep 2025 vs 2026 (YoY): imports 4,061m to 3,002m (−26%), exports 2,723m to 1,957m (−28%), re-exports 512m to 417m (−19%)" style="position: absolute; left: 96px; top: 350px; width: 880px; height: 436px"',
     f'src="{BLOB["p04"]}" alt="Non-oil trade value, Jan–Sep 2025 vs 2026 (YoY): imports 4,558m to 3,530m (−23%; Jan–Feb +4%, Mar–Sep −30%), exports 3,073m to 2,293m (−25%; Jan–Feb −4%, Mar–Sep −32%), re-exports 583m to 494m (−15%; Jan–Feb +14%, Mar–Sep −24%)" style="position: absolute; left: 96px; top: 340px; width: 880px; height: 470px"'),
    ('<span style="color: #69655E">after</span>', '<span style="color: #69655E">latest month</span>'),
    ('January and February were at or slightly above 2025. <strong style="font-weight: 500">The whole loss came after the Strait of Hormuz was blocked.</strong>',
     'Trade in Jan–Feb was 1.8% above 2025. <strong style="font-weight: 500">Since the blockade began, Mar–Sep trade was 30.2% below.</strong>'),
])
out_a["P03.dc.html"] = out_b["P03.dc.html"] = t

# ---------------------------------------------------------------- page 6 (imports by region)
t = edit(pages["P04.dc.html"], [
    ("Imports value, Feb–Sep 2025 vs 2026 (YoY)", "Import value (BHD), Jan–Sep 2025 vs 2026 (YoY)"),
    (">+22%</p>", ">+26%</p>"),
    ('from <strong style="font-weight: 500">GCC neighbours</strong></p>',
     f'from <strong style="font-weight: 500">GCC neighbours</strong></p>\n        <p style="margin: 0; font-size: 22px; color: {MUTED}">Jan–Feb: +62% · Mar–Sep: +17%</p>'),
    (">−35%</p>", ">−32%</p>"),
    ('from <strong style="font-weight: 500">everyone else</strong></p>',
     f'from <strong style="font-weight: 500">everyone else</strong></p>\n        <p style="margin: 0; font-size: 22px; color: {MUTED}">Jan–Feb: −6% · Mar–Sep: −40%</p>'),
    ('<p style="position: absolute; left: 96px; top: 560px; margin: 0; font-size: 24px; color: #69655E">Biggest changes in imports by partner, BHD m</p>',
     '<p style="position: absolute; left: 96px; top: 520px; width: 860px; margin: 0; font-size: 24px; line-height: 1.35">GCC growth was <strong style="font-weight: 500">slower since the blockade began</strong> than before it: the rise had already started in late 2025.</p>\n'
     '  <p style="position: absolute; left: 96px; top: 610px; margin: 0; font-size: 24px; color: #69655E">Biggest changes in import value by partner, BHD m</p>'),
    ('src="/_blob/2e2a515342651698e559f8122ab8e6d9" alt="Biggest changes in imports by partner, Feb–Sep 2025 vs 2026 (YoY): UAE +82m (+25%), Saudi Arabia +72m (+32%), China −121m (−22%), Brazil −239m (−75%), Australia −256m (−67%)" style="position: absolute; left: 96px; top: 610px; width: 880px; height: 620px"',
     f'src="{BLOB["p06"]}" alt="Biggest changes in import value by partner, Jan–Sep 2025 vs 2026 (YoY): UAE +120m (+33%), Saudi Arabia +76m (+30%), China −106m (−17%), Brazil −247m (−73%), Australia −301m (−63%)" style="position: absolute; left: 96px; top: 656px; width: 880px; height: 560px"'),
    ('The GCC’s share of our import value rose from <strong style="font-weight: 500">16%</strong> to <strong style="font-weight: 500">27%</strong>.',
     'The GCC’s share of our import value rose from <strong style="font-weight: 500">16%</strong> to <strong style="font-weight: 500">26%</strong>. GCC imports were already 12–68% above the year before from Oct 2025 to Feb 2026.'),
    ('top: 1260px; width: 860px; margin: 0; font-size: 30px;', 'top: 1236px; width: 860px; margin: 0; font-size: 26px;'),
])
out_a["P04.dc.html"] = out_b["P04.dc.html"] = t

# ---------------------------------------------------------------- page 9 (YoY by origin; shading follows the page-3 option)
t = edit(pages["P10.dc.html"], [
    ("Imports from beyond the<br>Strait have not recovered", "Imports from beyond the Strait have not fully recovered"),
    ('font-size: 54px; line-height: 1.08">Imports', 'font-size: 50px; line-height: 1.08">Imports'),
    ('<p style="margin: 14px 0 0; font-size: 30px; font-weight: 300; line-height: 1.3">amid fears of the continuing conflict in the region</p>',
     f'<p style="margin: 14px 0 0; font-size: 22px; line-height: 1.35; color: {MUTED}">Starts in October 2025 to show the trend before the conflict.</p>'),
    ('<p style="margin: 0; font-size: 28px; font-weight: 500">Inside the Gulf</p>', '<p style="margin: 0; font-size: 28px; font-weight: 500">GCC suppliers</p>'),
    ('GCC suppliers, over the King Fahd Causeway or short sea routes', 'Saudi Arabia, UAE, Kuwait, Oman and Qatar'),
    ('<p style="margin: 0; font-size: 28px; font-weight: 500">Beyond the Strait</p>', '<p style="margin: 0; font-size: 28px; font-weight: 500">Other suppliers</p>'),
    ('Most other suppliers ship through the Strait of Hormuz', 'Every other country'),
])
img = t[t.index('<img src="/_blob/52df8699e9c4d7f9601b02a71f85f303"'):]
img = img[:img.index(">") + 1]
for out, key in [(out_a, "p09a"), (out_b, "p09b")]:
    out["P10.dc.html"] = t.replace(img, img.replace("/_blob/52df8699e9c4d7f9601b02a71f85f303", BLOB[key]))

# ---------------------------------------------------------------- page 7 (commodities)
t = edit(pages["P05.dc.html"], [
    ("Import value, Feb–Sep 2025 vs 2026 (YoY)", "Import value, Jan–Sep 2025 vs 2026 (YoY)"),
    ("Raw materials<br>fell the most", "Mineral products<br>fell the most"),
    ('src="/_blob/a8845b3070771cb332d754e5006df3bf" alt="Change in imports by commodity group, Feb–Sep 2025 vs 2026 (YoY): mineral products −70% (iron ore −82%), transport −37% (SUVs and jeeps), machinery −29% (aircraft engine parts −69%), chemicals −29% (alumina −49%), food −22% (refined sugar −69%), animal products +2% (butter, cheese and chicken)"',
     f'src="{BLOB["p07"]}" alt="Change in import value by commodity group, Jan–Sep 2025 vs 2026 (YoY): mineral products −68% (iron ore −82% by value, −83% by weight), transport −34% (SUVs and jeeps −45%), chemicals −30% (alumina −50% by value, −40% by weight), machinery −22% (aircraft engine parts −53%), food −20% (refined sugar −65%), animal products +5% (butter, cheese and chicken)"'),
    ('top: 1050px; width: 754px; display: flex; flex-direction: column">', 'top: 1036px; width: 754px; display: flex; flex-direction: column">'),
    (">−70%</p>", ">−68%</p>"),
    ('fell the most, driven by iron ore <strong style="font-weight: 500">(−82%)</strong>.',
     'fell the most, driven by iron ore <strong style="font-weight: 500">(−82% by value, −83% by weight)</strong>.'),
    ("\n\n</div>\n</x-dc>", f'\n\n  <p style="position: absolute; left: 230px; top: 1196px; width: 754px; margin: 0; {SRC}">Shown: the five categories with the largest falls in import value, plus animal products, the one food group that rose.</p>\n\n</div>\n</x-dc>'),
])
out_a["P05.dc.html"] = out_b["P05.dc.html"] = t

# ---------------------------------------------------------------- page 8 (option A: six largest from outside the GCC; B: original six incl. gold)
base = edit(pages["P06.dc.html"], [
    ("Imports Feb–Sep 2025, before the conflict", "Imports Jan–Sep 2025, before the conflict"),
    (">23%</p>", ">24%</p>"),
])
img = base[base.index('<img src="/_blob/36f02a760bec5f71cde54364601dc297"'):]
img = img[:img.index(">") + 1]
gcc_legend = '<span style="display: flex; align-items: center; gap: 10px"><span aria-hidden="true" style="width: 20px; height: 20px; border-radius: 50%; background: #00AA59"></span>GCC supplier</span>'
old_box = 'of our imports were these six products, <strong style="font-weight: 500">each relying on one country for 60% or more</strong></p>'
out_a["P06.dc.html"] = edit(base, [
    (img, f'<img src="{BLOB["p08a"]}" alt="The six largest imports from outside the GCC that got 60% or more from one country, Jan–Sep 2025: alumina 463m, Australia 96% (fell sharply in 2026); iron ore 400m, Brazil 71% (fell sharply in 2026); smartphones 84m, China 74%; large SUVs 79m, Japan 72%; jet engines 43m, France 66%; pitch coke 30m, China 67%" style="position: absolute; left: 96px; top: 380px; width: 880px; height: 690px">'),
    ("\n      " + gcc_legend, ""),
    (old_box, 'of our imports were the <strong style="font-weight: 500">six largest imports from outside the GCC that each got 60% or more from one country</strong></p>'),
])
out_b["P06.dc.html"] = edit(base, [
    (img, f'<img src="{BLOB["p08b"]}" alt="Six products where one country supplied 60% or more of imports, Jan–Sep 2025: alumina 463m, Australia 96% (fell sharply in 2026); iron ore 400m, Brazil 71% (fell sharply in 2026); gold ingots 95m, UAE 83%; smartphones 84m, China 74%; pitch coke 30m, China 67%; rice 21m, India 87%" style="position: absolute; left: 96px; top: 380px; width: 880px; height: 690px">'),
    (old_box, 'of our imports were these six products, <strong style="font-weight: 500">each relying on one country for 60% or more</strong></p>'),
    ("\n\n</div>\n</x-dc>", f'\n\n  <p style="position: absolute; left: 96px; top: 1290px; width: 820px; margin: 0; {SRC}">Gold is a one-country concentration, but its main supplier, the UAE, is inside the Gulf, so it was not exposed to the Strait.</p>\n\n</div>\n</x-dc>'),
])

# ---------------------------------------------------------------- page 10 (alumina)
t = edit(pages["P09.dc.html"], [
    ("Alumina import value, Feb–Sep 2025 vs 2026 (YoY)", "Alumina import value (BHD), Jan–Sep 2025 vs 2026 (YoY)"),
    ('font-size: 64px; line-height: 1.05">New suppliers are<br>helping us recover</h1>',
     'font-size: 50px; line-height: 1.08">New suppliers replaced about a quarter of Australia’s lost alumina</h1>'),
    ('Australia’s share of our alumina fell from <strong style="font-weight: 500">95%</strong> to <strong style="font-weight: 500">56%</strong> as new suppliers stepped in within months.',
     'Australian alumina fell by about <strong style="font-weight: 500">297m</strong>. Four other suppliers supplied <strong style="font-weight: 500">80m</strong> in 2026, cutting Australia’s share from <strong style="font-weight: 500">96%</strong> to <strong style="font-weight: 500">64%</strong>.'),
    ('margin: 30px 0 0; width: 780px; font-size: 30px;', 'margin: 24px 0 0; width: 860px; font-size: 28px;'),
    ('src="/_blob/4fab4c89fd6ffd19ba470f35103d692e" alt="Alumina imports by supplier, Feb–Sep 2025 vs 2026 (YoY): 2025 Australia 95%, other 5%. 2026 Australia 56%, Indonesia 13.5%, Saudi Arabia 12.8%, India 9.6%, Vietnam 5.8%, other 2.2%" style="display: block; width: 880px; height: 290px; margin-top: 44px"',
     f'src="{BLOB["p10"]}" alt="Alumina import value by supplier, Jan–Sep 2025 vs 2026 (YoY): 2025 total 463m, of which Australia 446m. 2026 total 234m: Australia 149m, Indonesia 26m, Saudi Arabia 25m, India 18m, Vietnam 11m, other 4m" style="display: block; width: 880px; height: 290px; margin-top: 30px"'),
    ('<span style="color: #69655E">26m</span>', '<span style="color: #69655E">26m, none in 2025</span>'),
    ('<span style="color: #69655E">25m, from 4m</span>', '<span style="color: #69655E">25m, 4m in 2025</span>'),
    ('<span style="color: #69655E">18m</span>', '<span style="color: #69655E">18m, almost none in 2025</span>'),
    ('<span style="color: #69655E">11m</span>', '<span style="color: #69655E">11m, none in 2025</span>'),
    ('<div style="margin-top: 60px; display: flex; align-items: center; gap: 30px">', '<div style="margin-top: 40px; display: flex; align-items: center; gap: 30px">'),
    ('of alumina from <strong style="font-weight: 500">Indonesia</strong>, up from little or nothing. Suppliers beyond the Strait helped too.</p>',
     'of alumina from <strong style="font-weight: 500">Indonesia</strong>, none in Jan–Sep 2025. Suppliers beyond the Strait helped too.</p>'),
    ("\n  </div>\n\n</div>\n</x-dc>",
     f'\n    <p style="margin: 26px 0 0; {SRC}">How it arrived is not in the trade data. Bahrain Customs says cargo was landed at Jeddah and Omani ports and trucked in; Alba drew extra alumina from Saudi Arabia’s Ma’aden. Sources: News of Bahrain, “Alternative routes kept cargo flowing”; Reuters via Kitco, 20 Mar 2026.</p>\n  </div>\n\n</div>\n</x-dc>'),
])
out_a["P09.dc.html"] = out_b["P09.dc.html"] = t

# ---------------------------------------------------------------- page 5 (exports, now after page 10)
t = edit(pages["P08.dc.html"], [
    ("Exports value, Feb–Sep 2025 vs 2026 (YoY)", "Export value (BHD), Jan–Sep 2025 vs 2026 (YoY)"),
    (">+0.3%</p>", ">−2%</p>"),
    ('to the <strong style="font-weight: 500">GCC</strong>, held flat</p>',
     f'to the <strong style="font-weight: 500">GCC</strong>, almost flat</p>\n        <p style="margin: 0; font-size: 22px; color: {MUTED}">Jan–Feb: −1% · Mar–Sep: −3%</p>'),
    ('color: #00AA59">−2%</p>', 'color: #231F20">−2%</p>'),
    (">−48%</p>", ">−42%</p>"),
    ('to <strong style="font-weight: 500">everyone else</strong></p>',
     f'to <strong style="font-weight: 500">everyone else</strong></p>\n        <p style="margin: 0; font-size: 22px; color: {MUTED}">Jan–Feb: −6% · Mar–Sep: −52%</p>'),
    ('We make <strong style="font-weight: 500">urea</strong> and <strong style="font-weight: 500">methanol</strong> from our own gas, which is not imported, but their exports still fell by over 75%. <strong style="font-weight: 500">Even our exports were hit.</strong>',
     'Even products made from local gas could not reach their markets: <strong style="font-weight: 500">urea and methanol exports fell by about three quarters.</strong>'),
    ("Biggest drops to non-GCC markets, by product (BHD m)", "Biggest drops to non-GCC markets, by country and product (BHD m)"),
    ('src="/_blob/0602fed88098a1285915da778d98085c" alt="Biggest export drops by market and product, Feb–Sep 2025 vs 2026 (YoY): USA aluminium alloy −87m, Spain aluminium alloy −58m, Mexico aluminium alloy −49m, Netherlands aluminium alloy −47m, Australia urea −43m"',
     f'src="{BLOB["p05"]}" alt="Biggest export drops by market and product, Jan–Sep 2025 vs 2026 (YoY): USA aluminium alloy −79m, Spain aluminium alloy −52m, Mexico aluminium alloy −49m, Netherlands aluminium alloy −44m, Australia urea −43m"'),
    ('margin-top: 64px; display: grid;', 'margin-top: 48px; display: grid;'),
    ('<p style="margin: 56px 0 0; font-size: 30px;', '<p style="margin: 44px 0 0; font-size: 30px;'),
    ('<p style="margin: 60px 0 0; font-size: 24px; color: #69655E">Biggest', '<p style="margin: 44px 0 0; font-size: 24px; color: #69655E">Biggest'),
    ('top: 200px; width: 860px;', 'top: 150px; width: 860px;'),
])
out_a["P08.dc.html"] = out_b["P08.dc.html"] = t

# ---------------------------------------------------------------- page 11 (what we learned)
t = edit(pages["P11.dc.html"], [
    (">+22%</p>", ">+17%</p>"),
    ("in imports from the GCC, while the rest of the world fell 35%.",
     "Imports from the GCC grew 17% since the blockade began, continuing a rise that started in late 2025."),
    ("with the King Fahd Causeway as a backup route for essentials.",
     "with the King Fahd Causeway as a backup route for essentials. It is Bahrain’s only road link and was closed for hours on 7 Apr 2026 as a precaution (AP).¹"),
    (">23%</p>", ">24%</p>"),
    ("of imports were six products that each relied on one country.", "of imports were six products that each relied on one country for 60% or more."),
    (">−48%</p>", ">−42%</p>"),
    ("in exports to non-GCC markets, while exports to the GCC held flat.",
     "in exports to non-GCC markets (−52% since the blockade began), while exports to the GCC were almost flat."),
    ("Alternatives helped, near or far", "Alternatives helped, but replaced only about a quarter of Australia’s lost alumina"),
    (">56%</p>", ">64%</p>"),
    ("is Australia’s share of our alumina now, down from 95%.", "is Australia’s share of our alumina in 2026, down from 96%."),
    ("Data: Bahrain Open Data Portal, Information &amp; eGovernment Authority (iGA) · Feb–Sep 2025 vs 2026 (YoY)",
     "Data: Bahrain Open Data Portal, Information &amp; eGovernment Authority (iGA) · Jan–Sep 2025 vs 2026 (YoY) · trade values in BHD; 2026 figures as published, may be revised · non-oil: crude oil and fuel exports excluded"),
    ('</p>\n  </div>\n\n</div>\n</x-dc>',
     f'</p>\n    <p style="margin: 0; {SRC}">Blockade dates: Wikipedia, “2026 Strait of Hormuz crisis”; CNBC, 18 Jun 2026. ¹ AP, 7 Apr 2026, “Bridge linking Saudi Arabia to Bahrain closed over Iranian threats”.</p>\n  </div>\n\n</div>\n</x-dc>'),
    ('top: 1300px; width: 880px; display: flex; flex-direction: column; gap: 6px;', 'top: 1236px; width: 880px; display: flex; flex-direction: column; gap: 6px;'),
])
out_a["P11.dc.html"] = out_b["P11.dc.html"] = t
out_a["P12.dc.html"] = out_b["P12.dc.html"] = pages["P12.dc.html"]

# ---------------------------------------------------------------- write
for name, html in out_a.items():
    (PROJECT / name).write_text(html)
for name, html in out_b.items():
    (PROJECT / name.replace(".dc.html", "_B.dc.html")).write_text(html)

# canvas index: reading order with page 9 after page 6 and page 5 after page 10, two canvas pages
ORDER = [("Main", "01 · Cover"), ("P02", "02 · Most of our trade is imports"), ("P02B", "03 · Trade dropped when the Strait was blocked"),
         ("P03", "04 · Our trade value fell by 23%"), ("P04", "05 · Imports from beyond the Strait fell"),
         ("P10", "06 · Imports from beyond the Strait have not fully recovered"), ("P05", "07 · Mineral products fell the most"),
         ("P06", "08 · Many imports depended on one country"), ("P09", "09 · New suppliers replaced about a quarter of Australia’s lost alumina"),
         ("P08", "10 · Exports beyond the Strait fell"), ("P11", "11 · What we learned"), ("P12", "12 · See the full research")]
index = json.loads((PROJECT / "canvas.json").read_text())
index["pages"] = [{"id": "option-a", "name": "Option A"}, {"id": "option-b", "name": "Option B"}]
index["boards"], index["order"] = {}, []
for suffix, page in [("", "option-a"), ("_B", "option-b")]:
    for k, (stem, title) in enumerate(ORDER):
        name = f"{stem}{suffix}.dc.html"
        index["boards"][name] = {"x": k * 1160, "y": 0, "w": 1080, "h": 1440, "title": title, "page": page}
        index["order"].append(name)
index["notes"] = {
    "title-a": {"x": 0, "y": -300, "kind": "title1", "maxW": 13840, "page": "option-a",
                "text": "Option A · gold removed (six largest from outside the GCC) · one “Conflict period” shade with footnote"},
    "title-b": {"x": 0, "y": -300, "kind": "title1", "maxW": 13840, "page": "option-b",
                "text": "Option B · gold kept (original six, with a note) · blockade phases marked on the charts"},
}
(PROJECT / "canvas.json").write_text(json.dumps(index, indent=2, ensure_ascii=False))
print("pages:", sorted(out_a), "+ _B copies")
