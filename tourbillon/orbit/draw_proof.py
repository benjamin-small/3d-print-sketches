"""Draw the plate map directly from the print geometry."""

import matplotlib

matplotlib.use("Agg")
from matplotlib import pyplot as plt
from matplotlib.collections import PolyCollection
from proof import OUT, plate

ink = "#153849"
teal = "#007977"
blue = "#3379a2"
red = "#c0492d"
gold = "#b5700b"
fig = plt.figure(figsize=(13.6, 8.5), facecolor="#f9f7f0")
ax = fig.add_axes([0.038, 0.051, 0.475, 0.81], aspect="equal")
ax.set_xlim(-10, 224)
ax.set_ylim(-10, 240)
ax.axis("off")
ax.add_patch(plt.Rectangle((-9, -9), 232, 248, fc="#eeede7", ec="#d7dbd8"))
for name, m in plate().items():
    color = (
        ink
        if "Coupon" in name
        else red
        if name in ("FlexStrip", "Spring")
        else (
            gold
            if name.startswith("Drive")
            else blue
            if name.startswith("Transfer")
            else teal
        )
    )
    ax.add_collection(
        PolyCollection(
            m.triangles[m.face_normals[:, 2] > 0.99, :, :2],
            facecolors=color,
            edgecolors=color,
            linewidths=0.22,
        )
    )
for yy, t, c in [
    (196, "3    DRIVE", gold),
    (158, "2    TRANSFER", blue),
    (120, "1    SUN", teal),
]:
    ax.text(0, yy + 8, t, color=c, fontsize=10, fontweight="bold")
ax.text(
    177,
    162,
    "PIVOT BAR",
    color=teal,
    rotation=90,
    fontsize=10,
    fontweight="bold",
    ha="center",
    va="center",
)
ax.text(
    211,
    156,
    "FLEX STRIP",
    color=red,
    rotation=90,
    fontsize=10,
    fontweight="bold",
    ha="center",
    va="center",
)
ax.text(0, 92, "TIMING SPRING", color=red, fontsize=10, fontweight="bold")


def text(x, y, s, sz=13, c=ink, b=False):
    fig.text(
        x,
        y,
        s,
        fontsize=sz,
        color=c,
        weight="bold" if b else "normal",
        va="top",
        linespacing=1.4,
    )


text(0.048, 0.956, "Orbit 05    /    PETG first plate", 26, ink, True)
text(0.53, 0.944, "H3C    PETG BASIC     •     0.4 MM     /     0.20 STANDARD", 13, teal, True)
text(0.53, 0.855, "Check the fits", 17, ink, True)
text(
    0.53,
    0.81,
    "Use the two navy coupons with the actual hardware.\nStart in the center column. Bearings should spin freely\nwithout rocking. The clutch pin should slide by hand.",
)
text(0.53, 0.68, "Roll the three pairs", 17, ink, True)
text(
    0.53,
    0.63,
    "Use two 3 mm shafts. Pivot the arm on the isolated\nhole in the bar. Count the small dots on each pair.\nUse the matching distance for the pinion.",
)
for i, (s, c) in enumerate(
    [
        ("1    Sun                 72.00 mm      nearest hole", teal),
        ("2    Transfer        105.75 mm      middle hole", blue),
        ("3    Drive             110.55 mm      farthest hole", gold),
    ]
):
    text(0.53, 0.495 - 0.041 * i, s, 13, c, True)
text(0.53, 0.34, "Check spring behavior", 17, ink, True)
text(
    0.53,
    0.29,
    "Inspect the small spiral for strings and fused coils.\nClamp the strip by its wide end. Bend across its 3 mm\nwidth with a 100 g load at a 100 mm span. Record\ndeflection at 10 seconds and again at one hour.",
)
text(
    0.53, 0.105, "11 pieces    /    214 × 230 mm    /    print at 100%", 13, teal, True
)
fig.savefig(OUT / "first-plate.png", dpi=125)
