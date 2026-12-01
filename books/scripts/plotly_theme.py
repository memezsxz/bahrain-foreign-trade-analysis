# made by ai
"""
Plotly theme matching the "metro map" presentation template.

Usage (Jupyter, kernel started in books/):
    from scripts.plotly_theme import use_metro
    use_metro()                      # every figure uses the theme from now on

    # or, per figure only:
    fig.update_layout(template="metro")

use_metro() also stores every figure twice in the notebook: as an interactive
Plotly figure (shown in JupyterLab) and as a static PNG (shown on GitHub, which
cannot run the Plotly JavaScript).

Colors updated to the exact theme values in the .pptx (theme1.xml / media SVGs).
"""
import plotly.graph_objects as go
import plotly.io as pio

# --- Brand palette (sampled from the slide) ---------------------------------
CREAM  = "#FDF9E2"   # slide background = theme bg2/lt2 in the .pptx
INK    = "#231F20"   # text, arrow, station dots
RED    = "#FC2834"
BLUE   = "#43AAC7"
ORANGE = "#FEA000"
GREEN  = "#00AA59"

DARKBLUE = "#3266A6"   # theme accent6


def tint(color, amount):
    """Mix a theme colour toward the background. amount=1 is the colour, 0 the background."""
    c = [int(color.lstrip("#")[i:i + 2], 16) for i in (0, 2, 4)]
    b = [int(CREAM.lstrip("#")[i:i + 2], 16) for i in (0, 2, 4)]
    return "#%02X%02X%02X" % tuple(round(amount * x + (1 - amount) * y) for x, y in zip(c, b))


GRID     = tint(INK, 0.09)   # recessive gridlines / empty tracks
TRACK    = GRID
NEUTRAL  = tint(INK, 0.18)   # "everything else" bars
NEUTRAL2 = tint(INK, 0.30)
MUTED    = tint(INK, 0.68)   # secondary text, 5.5:1 on the background
def pale(color):             # ring-station fills
    return tint(color, 0.22)



# Order chosen so neighbouring series stay distinguishable for colour-blind
# viewers (red and green are never adjacent).
COLORWAY = [RED, BLUE, ORANGE, GREEN, INK]

# Sequential (magnitude) and diverging (polarity) scales from the same hues
SEQUENTIAL = [[0, "#EAF4F8"], [0.5, BLUE], [1, "#1F5A73"]]
DIVERGING  = [[0, "#1F5A73"], [0.25, BLUE], [0.5, "#E6E2CF"],
              [0.75, RED], [1, "#9E2B27"]]

# The slide uses a heavy grotesque; Archivo Black / Arial Black are the closest
# widely-available matches. Swap in your exact brand font if you have it.
TITLE_FONT = "Archivo Black, Arial Black, Helvetica Neue, Arial, sans-serif"
BODY_FONT  = "Inter, Helvetica Neue, Arial, sans-serif"

_axis = dict(
    showgrid=True, gridcolor=GRID, gridwidth=1,
    zeroline=False,
    showline=True, linecolor=INK, linewidth=2,
    ticks="outside", tickcolor=INK, ticklen=5, tickwidth=2,
    tickfont=dict(color=MUTED, size=13),
    title=dict(font=dict(family=TITLE_FONT, color=INK, size=14), standoff=12),
    automargin=True,
)

metro = go.layout.Template(
    layout=go.Layout(
        colorway=COLORWAY,
        paper_bgcolor=CREAM,
        plot_bgcolor=CREAM,
        font=dict(family=BODY_FONT, color=INK, size=14),
        title=dict(
            font=dict(family=TITLE_FONT, color=INK, size=24),
            x=0.02, xanchor="left", xref="container",
            y=0.95, yanchor="top",
        ),
        xaxis=dict(_axis, showgrid=False),
        yaxis=dict(_axis, showline=False, ticks=""),
        legend=dict(
            orientation="h", x=0, xanchor="left", y=1.06, yanchor="bottom",
            bgcolor="rgba(0,0,0,0)",
            font=dict(family=TITLE_FONT, size=13, color=INK),
            title_text="",
        ),
        hoverlabel=dict(
            bgcolor=INK, bordercolor=INK,
            font=dict(family=BODY_FONT, color=CREAM, size=13),
        ),
        hovermode="x unified",
        margin=dict(l=70, r=40, t=140, b=60),
        bargap=0.25, bargroupgap=0.08,
        barcornerradius=4,
        colorscale=dict(sequential=SEQUENTIAL, sequentialminus=SEQUENTIAL,
                        diverging=DIVERGING),
        coloraxis=dict(colorbar=dict(outlinewidth=0, thickness=14,
                                     tickfont=dict(color=MUTED))),
        annotationdefaults=dict(font=dict(family=BODY_FONT, color=INK),
                                arrowcolor=INK, arrowwidth=2),
        shapedefaults=dict(line=dict(color=INK, width=2)),
    ),
    data=dict(
        # Thick "metro line" strokes with ink station dots, like the slide
        scatter=[go.Scatter(
            line=dict(width=4, shape="linear"),  # linear: no smoothing overshoot in analytical charts
            # No marker colour here: Plotly Express would read it as the
            # series colour and paint every line black.
            marker=dict(size=10, line=dict(color=CREAM, width=2)),
        )],
        bar=[go.Bar(marker=dict(line=dict(color=CREAM, width=2)))],
        pie=[go.Pie(marker=dict(line=dict(color=CREAM, width=3)),
                    textfont=dict(family=TITLE_FONT, color=INK))],
        heatmap=[go.Heatmap(colorscale=SEQUENTIAL, xgap=2, ygap=2)],
        box=[go.Box(line=dict(width=2), marker=dict(size=6))],
        histogram=[go.Histogram(marker=dict(line=dict(color=CREAM, width=2)))],
    ),
)

# Default size for exploratory figures (figures that set their own width/height keep it)
metro.layout.width = 1000
metro.layout.height = 600

# Registered on every (re)load, so autoreload picks up edits to this file.
pio.templates["metro"] = metro


def use_metro(static_png: bool = True):
    """Make "metro" the default template for every figure from now on.

    static_png=True renders each figure as interactive Plotly + a PNG fallback,
    so outputs remain visible when the notebook is viewed on GitHub.
    """
    pio.templates.default = "metro"
    if static_png:
        pio.renderers.default = "plotly_mimetype+png"
        pio.renderers["png"].scale = 2   # 2x pixels so the PNG stays sharp on high-density screens
