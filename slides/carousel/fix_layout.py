"""Layout pass after review: shorter captions in clear space, all sources on page 11.

Applies the same replacements to option A and option B copies (whichever contain the text).
"""
from pathlib import Path

PROJECT = Path(__file__).resolve().parent / "project"
MUTED = "#69655E"
CAP = f"font-size: 20px; line-height: 1.4; color: {MUTED}"


def fix(stem, pairs, variants=("", "_B")):
    for v in variants:
        path = PROJECT / f"{stem}{v}.dc.html"
        t = path.read_text()
        for old, new in pairs:
            if old is None:
                continue
            assert t.count(old) == 1, (path.name, old[:100], t.count(old))
            t = t.replace(old, new)
        path.write_text(t)


def cut(stem, start, end, new, variants=("", "_B")):
    """Replace text from `start` through `end` (inclusive)."""
    for v in variants:
        path = PROJECT / f"{stem}{v}.dc.html"
        t = path.read_text()
        assert t.count(start) == 1, (path.name, start[:80])
        i = t.index(start)
        j = t.index(end, i) + len(end)
        path.write_text(t[:i] + new + t[j:])


# ---------------------------------------------------------------- cover
fix("Main", [
    ("The 2026 regional conflict raised concerns about Bahrain’s supply chain resilience. This study compares Bahrain’s foreign trade between January and September of 2025 and 2026, before and since the blockade began, to identify the most affected commodities, trading partners and potential supply chain vulnerabilities.",
     "This study compares Bahrain’s foreign trade between January and September of 2025 and 2026, before and since the blockade began, to find the commodities, partners and supply chains most affected."),
    ("Strait of Hormuz: declared closed 2 Mar 2026¹ · partly reopened 18 Jun² · closed again from 8 Jul¹",
     "Strait of Hormuz closed 2 Mar 2026, partly reopened 18 Jun, closed again 8 Jul"),
    ('<p style="margin: 22px 0 0; font-size: 22px; font-weight: 400; line-height: 1.45">Strait',
     f'<p style="margin: 22px 0 0; {CAP}">Strait'),
])
cut("Main", '\n  <p style="position: absolute; left: 96px; top: 1374px;', "</p>\n", "\n")

# ---------------------------------------------------------------- page 2
fix("P02", [
    ('of our imports were raw materials we process and export: <strong style="font-weight: 500">alumina and iron ore (19%)</strong>, plus petroleum coke, pitch coke and aluminium fluoride</p>',
     'of our imports were raw materials we process and export, <strong style="font-weight: 500">mainly alumina and iron ore (19%)</strong></p>'),
    (f'<p style="position: absolute; left: 96px; top: 1292px; width: 760px; margin: 0; font-size: 18px; line-height: 1.4; color: {MUTED}">All figures',
     f'<p style="position: absolute; left: 96px; top: 1290px; width: 760px; margin: 0; {CAP}">All figures'),
])

# ---------------------------------------------------------------- page 3 (A caption; B has the phases on the chart)
cut("P02B", '<p style="position: absolute; left: 96px; top: 1196px;', "</p>",
    f'<p style="position: absolute; left: 96px; top: 1200px; width: 880px; margin: 0; {CAP}">* From the strikes on Iran on 28 Feb 2026. The strait closed 2 Mar, partly reopened 18 Jun and closed again 8 Jul. Sources on page 11.</p>',
    variants=("",))
cut("P02B", '<p style="position: absolute; left: 96px; top: 1196px;', "</p>",
    f'<p style="position: absolute; left: 96px; top: 1200px; width: 880px; margin: 0; {CAP}">Blockade dates: sources on page 11.</p>',
    variants=("_B",))

# ---------------------------------------------------------------- page 6
fix("P04", [
    ('<p style="position: absolute; left: 96px; top: 520px; width: 860px; margin: 0; font-size: 24px; line-height: 1.35">GCC growth was <strong style="font-weight: 500">slower since the blockade began</strong> than before it: the rise had already started in late 2025.</p>\n', ""),
    ('<p style="position: absolute; left: 96px; top: 610px; margin: 0; font-size: 24px; color: #69655E">Biggest changes in import value by partner, BHD m</p>',
     '<p style="position: absolute; left: 96px; top: 586px; margin: 0; font-size: 24px; color: #69655E">Biggest changes in import value by partner, BHD m</p>'),
    ('style="position: absolute; left: 96px; top: 656px; width: 880px; height: 560px"', 'style="position: absolute; left: 96px; top: 630px; width: 880px; height: 560px"'),
    ('The GCC’s share of our import value rose from <strong style="font-weight: 500">16%</strong> to <strong style="font-weight: 500">26%</strong>. GCC imports were already 12–68% above the year before from Oct 2025 to Feb 2026.',
     'GCC share of our import value: <strong style="font-weight: 500">16% → 26%</strong>. GCC growth slowed after the blockade; the rise began in late 2025.'),
    ('top: 1236px; width: 860px; margin: 0; font-size: 26px;', 'top: 1210px; width: 780px; margin: 0; font-size: 26px;'),
])

# ---------------------------------------------------------------- page 7
cut("P05", '\n\n  <p style="position: absolute; left: 230px; top: 1196px;', "</p>", "")
fix("P05", [
    ('Mineral products<br>fell the most</h1>',
     f'Mineral products<br>fell the most</h1>\n    <p style="margin: 12px 0 0; {CAP}">The five largest falls in value, plus animal products</p>'),
    ('<img src="/_blob/72b64d4bdf3fd08c2602e6d27830ed52"', '<img src="/_blob/72b64d4bdf3fd08c2602e6d27830ed52"'),
    ('style="position: absolute; left: 96px; top: 360px; width: 880px; height: 660px"', 'style="position: absolute; left: 96px; top: 376px; width: 880px; height: 660px"'),
    ('top: 1036px; width: 754px; display: flex; flex-direction: column">', 'top: 1060px; width: 754px; display: flex; flex-direction: column">'),
])

# ---------------------------------------------------------------- page 8 (B note)
cut("P06", '<p style="position: absolute; left: 96px; top: 1290px;', "</p>",
    f'<p style="position: absolute; left: 96px; top: 1286px; width: 820px; margin: 0; {CAP}">Gold’s main supplier, the UAE, is inside the Gulf, so it was not exposed to the Strait.</p>',
    variants=("_B",))

# ---------------------------------------------------------------- page 10 (alumina)
fix("P09", [
    ('font-size: 50px; line-height: 1.08">New suppliers replaced about a quarter of Australia’s lost alumina</h1>',
     'font-size: 50px; line-height: 1.08; width: 780px">New suppliers replaced about a quarter of Australia’s lost alumina</h1>'),
])
cut("P09", '\n    <p style="margin: 26px 0 0; font-size: 18px;', "</p>",
    f'\n    <p style="margin: 28px 0 0; {CAP}">The trade data does not show the route. Bahrain Customs reported cargo landed at Jeddah and Omani ports and trucked in.</p>')

# ---------------------------------------------------------------- page 5 (exports): kicker clear of the rail
fix("P08", [
    ('top: 150px; width: 860px;', 'top: 184px; width: 860px;'),
    ('<p style="margin: 44px 0 0; font-size: 30px;', '<p style="margin: 40px 0 0; font-size: 30px;'),
    ('Even products made from local gas could not reach their markets: <strong style="font-weight: 500">urea and methanol exports fell by about three quarters.</strong>',
     'Even products made from local gas could not reach their markets: <strong style="font-weight: 500">urea and methanol fell by about 75%.</strong>'),
    ('<p style="margin: 44px 0 0; font-size: 24px; color: #69655E">Biggest', '<p style="margin: 36px 0 0; font-size: 24px; color: #69655E">Biggest'),
])

# ---------------------------------------------------------------- page 11
fix("P11", [
    ("Imports from the GCC grew 17% since the blockade began, continuing a rise that started in late 2025.",
     "in GCC imports since the blockade began, continuing a rise that started in late 2025."),
    ("Build regional supply: more GCC sourcing, with the King Fahd Causeway as a backup route for essentials. It is Bahrain’s only road link and was closed for hours on 7 Apr 2026 as a precaution (AP).¹",
     "More GCC sourcing, with a backup plan: the King Fahd Causeway, our only road link, was briefly closed on 7 Apr."),
    ("in exports to non-GCC markets (−52% since the blockade began), while exports to the GCC were almost flat.",
     "in exports to non-GCC markets, while exports to the GCC were almost flat."),
    ("Alternatives helped, but replaced only about a quarter of Australia’s lost alumina", "New suppliers replaced only a quarter"),
    ("is Australia’s share of our alumina in 2026, down from 96%.", "is Australia’s share of our alumina in 2026, down from 96%."),
    ("Data: Bahrain Open Data Portal, Information &amp; eGovernment Authority (iGA) · Jan–Sep 2025 vs 2026 (YoY) · trade values in BHD; 2026 figures as published, may be revised · non-oil: crude oil and fuel exports excluded",
     "Data: iGA, Bahrain Open Data Portal · Jan–Sep 2025 vs 2026 (YoY) · trade values in BHD, 2026 figures may be revised · non-oil excludes crude oil and fuel"),
    ("Blockade dates: Wikipedia, “2026 Strait of Hormuz crisis”; CNBC, 18 Jun 2026. ¹ AP, 7 Apr 2026, “Bridge linking Saudi Arabia to Bahrain closed over Iranian threats”.",
     "Sources: Wikipedia, “2026 Strait of Hormuz crisis”; CNBC, 18 Jun 2026; WTO Hormuz Trade Tracker; AP, 7 Apr 2026 (causeway); Bahrain Customs via News of Bahrain (routes)"),
])
print("layout pass applied")
