"""Render assembly instructions from horizontal sections through the actual parts."""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Circle, Rectangle, PathPatch
from matplotlib.path import Path
import numpy as np

import build_holder as h

ink, teal, copper, red = "#153445", "#006e67", "#b96919", "#cf3f35"
body, well, paper = "#8dd3c7", "#e9f4f1", "#fffefa"
fig = plt.figure(figsize=(12, 9), facecolor=paper)


def text(x, y, value, size=13, color=ink, bold=False):
    fig.text(x, y, value, va="top", fontsize=size, color=color,
             fontweight="bold" if bold else "normal")


def panel(x, y):
    ax = fig.add_axes((x, y, .45, .36))
    ax.set(xlim=(-1, 65), ylim=(-1, 38))
    ax.set_aspect("equal")
    ax.axis("off")
    return ax


def section(ax, model, z, color):
    paths = []
    for ring in model.slice(z).to_polygons():
        paths.append(Path(np.vstack((ring, ring[0])), closed=True))
    ax.add_patch(PathPatch(Path.make_compound_path(*paths), facecolor=color,
                           edgecolor=ink, lw=.8))


def rect(ax, x, y, w, height, color, edge=ink):
    ax.add_patch(Rectangle((x, y), w, height, facecolor=color, edgecolor=edge, lw=.8))


def circle(ax, x, y, r, fill, edge=ink, **kw):
    ax.add_patch(Circle((x, y), r, facecolor=fill, edgecolor=edge, lw=1, **kw))


def line(ax, points, color, width=4):
    ax.plot(*zip(*points), color=color, lw=width, solid_capstyle="round",
            solid_joinstyle="round", zorder=1.5)


def label(ax, x, y, value, color=ink, size=11):
    ax.text(x, y, value, color=color, ha="center", va="center",
            fontsize=size, fontweight="bold")


text(.043, .966, "SWEATER LIGHTS     /     02     •     ASSEMBLY", 11, teal, True)
text(.043, .926, "Two-cell switch housing", 27, bold=True)
text(.043, .867, "Two CR2032 cells. Verify the original series connection and output polarity before use.", 14)
text(.043, .818, "1    Wire the empty tray", 17, bold=True)
text(.525, .818, "2    Fit the lid bridge", 17, bold=True)
a, b = panel(.034, .425), panel(.515, .425)
tray = h.base()
section(a, tray, 1.4, well)
section(a, tray, 1.8, "#c7e6e2")
section(a, tray, 5.5, body)
for x in h.X:
    rect(a, x-1.5, 11, 3, 17, "#edb367")
    circle(a, x, 13, 5, "none", teal, ls="--")
    circle(a, x, 13, 1.25, copper)
    circle(a, x, 27, .9, paper)
line(a, [(13, 27), (15, 29.3), (49, 29.3), (52.9, 31), (52.9, 37)], ink)
line(a, [(36, 27), (46, 27), (49.3, 24), (49.3, 13), (57.45, 13)], red)
line(a, [(57.45, 15.5), (53.9, 15.5), (54.6, 24), (54.6, 37)], red)
rect(a, 57.45, 8.75, 3.55, 8.5, "#365765")
rect(a, 61, 12, 2.7, 2.3, ink)
label(a, 38.5, 36.4, "To sweater   −   +", size=10)
rect(a, 5, 12.5, 5, 1, ink)
rect(a, 7, 10.5, 1, 5, ink)
rect(a, 28, 12.5, 5, 1, ink)
section(b, h.lid(), 1, well)
section(b, h.lid(), 1.8, body)
rect(b, 10, 19.5, 29, 3, "#edb367")
for x in h.X:
    circle(b, x, 21, 5, "none", teal, ls="--")
    circle(b, x, 21, 1.25, copper)
label(b, 31, 6.8, "Inside face up   •   flip top to bottom", size=12)
text(.043, .409, "Two 3 × 17 mm strips. Left goes to LED −.\nRight goes through the switch to LED +.\nCheck the switch pins with a meter.", 12)
text(.525, .409, "One 3 × 29 mm strip links the upper faces.\nRaise all four contact tips on soft insulating\nfoam. Keep bare tips inside the dashed circles.", 12)
fig.add_artist(plt.Line2D([.043, .95], [.313, .313], color="#bad5cf", lw=1))
text(.043, .287, "3    Load the cells", 17, bold=True)
c = fig.add_axes((.043, .045, .38, .194))
c.set(xlim=(-13, 43), ylim=(-13, 13))
c.set_aspect("equal")
c.axis("off")
for x, sign, name in [(0, "+", "LEFT"), (28, "−", "RIGHT")]:
    circle(c, x, 0, 12, "#d8e4e8")
    circle(c, x, 0, 11.7, body)
    circle(c, x, 0, 5.9, "#eaf0f2")
    label(c, x, 0, sign, size=26)
    label(c, x, 8.5, name, size=9)
    label(c, x, -8.5, "UP", size=9)
text(.48, .275, "From the tray up", 13, teal, True)
text(.48, .233, "Ring  /  cell  /  ring   in each well", 16, bold=True)
text(.48, .185, "Keep all four rings flat. Fit all six screws.\nCheck the switched output with a voltmeter\nbefore connecting the sweater. Never solder\nto a cell or let a strip touch its rim.", 12)
fig.savefig(h.ROOT / "assembly.png", dpi=155)
