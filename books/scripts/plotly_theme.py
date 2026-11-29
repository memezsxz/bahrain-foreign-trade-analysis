# made by ai
"""
Plotly theme matching the "metro map" presentation template.

Usage (Jupyter):
    %load_ext autoreload
    %autoreload 2
    from metro_theme import use_metro
    use_metro()                      # every figure uses the theme from now on

    # or, per figure only:
    fig.update_layout(template="metro")

Colors were sampled directly from the title slide.
"""
import plotly.graph_objects as go
import plotly.io as pio

# --- Brand palette (sampled from the slide) ---------------------------------
CREAM  = "#FCFAE5"   # slide background
INK    = "#211F20"   # text, arrow, station dots
RED    = "#EA5F5A"
BLUE   = "#61A8C4"
ORANGE = "#F3AB47"
GREEN  = "#4CA761"

GRID   = "#E9E5CC"   # cream, a few steps darker – recessive gridlines
MUTED  = "#6B675E"   # secondary text (tick labels, captions)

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
BODY_FONT  = "Archivo, Helvetica Neue, Arial, sans-serif"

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
            font=dict(family=TITLE_FONT, color=INK, size=30),
            x=0.0, xanchor="left", xref="paper",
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
            line=dict(width=4, shape="spline", smoothing=0.6),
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

# Registered on every (re)load, so autoreload picks up edits to this file.
pio.templates["metro"] = metro


def use_metro():
    """Make "metro" the default template for every figure from now on."""
    pio.templates.default = "metro"




if __name__ == "__main__":
    use_metro()
    # Quick preview
    from plotly.subplots import make_subplots
    months = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug"]
    fig = make_subplots(rows=1, cols=2, horizontal_spacing=0.1,
                        subplot_titles=("Riders by line", "Q3 revenue"))
    lines = {"Red": [12, 14, 13, 17, 19, 22, 21, 24],
             "Blue": [8, 9, 11, 12, 12, 14, 16, 17],
             "Orange": [5, 6, 6, 8, 10, 9, 11, 13],
             "Green": [3, 4, 5, 5, 6, 8, 9, 10]}
    for name, ys in lines.items():
        fig.add_scatter(x=months, y=ys, name=name, mode="lines+markers",
                        row=1, col=1)
    fig.add_bar(x=["North", "South", "East", "West"], y=[42, 35, 28, 19],
                marker_color=[RED, BLUE, ORANGE, GREEN], showlegend=False,
                row=1, col=2)
    fig.update_annotations(font=dict(family=TITLE_FONT, size=16), yshift=8)
    fig.update_layout(title="Presentation chart", width=1600, height=900)
    fig.write_image("metro_preview.png", scale=1)
    print("wrote metro_preview.png")
