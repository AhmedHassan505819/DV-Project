"""Shared chart style for every notebook.

One palette and one set of matplotlib defaults keep all figures consistent and
accessible: the categorical order is validated for colour-vision deficiency
(adjacent-pair CVD Delta E >= 8), text never uses series colours, gridlines are
recessive, and there is never a second y-axis.
"""
from __future__ import annotations

from pathlib import Path

import matplotlib as mpl
import matplotlib.pyplot as plt

FIG_DIR = Path(__file__).resolve().parents[1] / "reports" / "figures"

# Categorical slots - always assigned in this fixed order, never cycled.
# For scatter/maps (all pairs visible at once) use only the first 3 slots.
CATEGORICAL = ["#257de0", "#f47230", "#00b894", "#f2a600",
               "#ee7fac", "#008a17", "#6a4ce2", "#ec4647"]

# Sequential (magnitude): one hue, light -> dark.
SEQUENTIAL_BLUE = ["#cce3fd", "#9dc8f7", "#6aabf1", "#338ced",
                   "#2370cd", "#1757ac", "#0e3d7e"]

# Diverging: blue <-> red with a neutral grey midpoint.
DIVERGING = ["#1757ac", "#519ced", "#b6d5f8", "#efefef", "#f9b9b9", "#ec4647", "#b32a2b"]

INK = "#191919"
INK_SECONDARY = "#666666"
GRID = "#e7e7e7"
AXIS = "#c2c2c2"
MUTED = "#c2c2c2"  # de-emphasised marks (context, "other")


def apply_style() -> None:
    """Set matplotlib/seaborn defaults used by every chart in the project."""
    mpl.rcParams.update({
        "figure.dpi": 110,
        "savefig.dpi": 200,
        "savefig.bbox": "tight",
        "figure.facecolor": "white",
        "axes.facecolor": "white",
        "font.family": ["Segoe UI", "DejaVu Sans", "sans-serif"],
        "font.size": 10,
        "axes.titlesize": 12,
        "axes.titleweight": "semibold",
        "axes.titlelocation": "left",
        "axes.titlecolor": INK,
        "axes.labelcolor": INK_SECONDARY,
        "axes.labelsize": 10,
        "axes.edgecolor": AXIS,
        "axes.linewidth": 0.8,
        "axes.spines.top": False,
        "axes.spines.right": False,
        "axes.grid": True,
        "axes.axisbelow": True,
        "grid.color": GRID,
        "grid.linewidth": 0.6,
        "xtick.color": INK_SECONDARY,
        "ytick.color": INK_SECONDARY,
        "xtick.labelsize": 9,
        "ytick.labelsize": 9,
        "legend.frameon": False,
        "legend.fontsize": 9,
        "lines.linewidth": 2,
        "axes.prop_cycle": mpl.cycler(color=CATEGORICAL),
    })


def save(fig: plt.Figure, name: str) -> Path:
    """Save a figure to reports/figures/<name>.png for the report and slides."""
    FIG_DIR.mkdir(parents=True, exist_ok=True)
    path = FIG_DIR / f"{name}.png"
    fig.savefig(path)
    return path


# ---------------------------------------------------------------------------
# Plotly (interactive charts) - the same palette and typography as matplotlib
# ---------------------------------------------------------------------------
HTML_DIR = Path(__file__).resolve().parents[1] / "reports" / "interactive"

# Plotly colour scales built from the same ramps.
PLOTLY_SEQUENTIAL = [[i / (len(SEQUENTIAL_BLUE) - 1), c] for i, c in enumerate(SEQUENTIAL_BLUE)]
PLOTLY_DIVERGING = [[i / (len(DIVERGING) - 1), c] for i, c in enumerate(DIVERGING)]


def plotly_template(name: str = "dv") -> str:
    """Register and activate a Plotly template matching apply_style().

    Recessive grid and axes, left-aligned titles, text in ink colours (never a
    series colour), categorical colours in the fixed validated order, and a
    readable hover label. Returns the template name.
    """
    import plotly.graph_objects as go
    import plotly.io as pio

    axis = dict(gridcolor=GRID, linecolor=AXIS, zerolinecolor=AXIS, tickcolor=AXIS,
                tickfont=dict(color=INK_SECONDARY, size=11), title=dict(font=dict(color=INK_SECONDARY, size=12)),
                showline=True, ticks="outside", ticklen=4)
    pio.templates[name] = go.layout.Template(layout=dict(
        font=dict(family="Segoe UI, -apple-system, Helvetica, Arial, sans-serif", color=INK, size=12),
        title=dict(x=0.01, xanchor="left", font=dict(size=16, color=INK)),
        paper_bgcolor="white", plot_bgcolor="white",
        colorway=CATEGORICAL,
        xaxis=dict(axis, showgrid=False), yaxis=dict(axis, showgrid=True, showline=False, ticks=""),
        legend=dict(font=dict(color=INK, size=11), bgcolor="rgba(255,255,255,0)"),
        hoverlabel=dict(bgcolor="white", bordercolor=AXIS, font=dict(color=INK, size=12)),
        colorscale=dict(sequential=PLOTLY_SEQUENTIAL, diverging=PLOTLY_DIVERGING),
        margin=dict(l=60, r=30, t=80, b=55),
    ))
    pio.templates.default = name
    return name


def save_html(fig, name: str) -> Path:
    """Save an interactive figure to reports/interactive/<name>.html (Plotly JS from CDN)."""
    HTML_DIR.mkdir(parents=True, exist_ok=True)
    path = HTML_DIR / f"{name}.html"
    fig.write_html(path, include_plotlyjs="cdn", full_html=True, auto_play=False,
                   config={"displaylogo": False, "responsive": True})
    return path
