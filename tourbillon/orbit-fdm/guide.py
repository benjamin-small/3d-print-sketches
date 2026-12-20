"""Bench map from the trial geometry and a section through the axle."""

import matplotlib

matplotlib.use("Agg")
import trimesh
from matplotlib import pyplot as plt
from matplotlib.collections import PolyCollection

from build import FILES, ROOT, coupon

ink, red, gold, teal, slate = "#153849", "#c34325", "#bc7512", "#087d73", "#52728b"
fig = plt.figure(figsize=(12.4, 6.45), facecolor="#f7f6ef")


def label(x, y, s, c=ink, size=11, weight="normal"):
    fig.text(x, y, s, color=c, size=size, weight=weight, va="center")


label(0.043, 0.929, "Orbit F1   /   Printed pivot trials", ink, 22, "bold")
label(0.741, 0.925, "H3C   •   PETG BASIC   /   0.20 mm", teal, 11, "bold")
ax = fig.add_axes([0.03, 0.065, 0.406, 0.78], aspect="equal")
ax.set_xlim(-5, 122)
ax.set_ylim(-6, 132)
ax.axis("off")
ax.add_patch(plt.Rectangle((-4, -5), 125, 136, fc="#e9ebe5"))
for name, m in coupon(
    {
        k: trimesh.load_mesh(FILES / (k + ".stl"))
        for k in ["Planet", "Retainer", "Collar"]
    }
).items():
    c = (
        teal
        if name.endswith("notch") or name == "Posts"
        else gold
        if "pin" in name or name == "Planet"
        else red
        if name in ("Retainer", "Spare")
        else slate
    )
    ax.add_collection(
        PolyCollection(
            m.triangles[m.face_normals[:, 2] > 0.99, :, :2],
            facecolors=c,
            edgecolors=c,
            linewidths=0.18,
        )
    )
    if name.endswith("notch"):
        ax.text(
            70,
            m.bounds[0, 1] + 7,
            "+0." + str(int(name[0]) + 1) + " mm",
            size=11,
            weight="bold",
            color=teal,
        )
for y, d in [(84, "3.0"), (68, "2.9"), (52, "2.8")]:
    ax.text(108, y, d, va="center", color=ink, fontsize=10, weight="bold")
for j, d in enumerate([4, 6, 8, 10]):
    ax.add_patch(plt.Circle((10 + 15 * j, 53), d / 2, color="#68ccb9"))
    ax.text(
        10 + 15 * j,
        53,
        str(d),
        ha="center",
        va="center",
        fontsize=7,
        color=ink,
        weight="bold",
    )
ax.text(1, 40, "POINTER", color=slate, size=8, weight="bold")
ax.text(2, 20, "BRIDGE", color=slate, size=8, weight="bold")
ax.text(63, 25, "PLANET", color=gold, size=8, weight="bold")
ax.text(91, 13, "SLEEVE", color=slate, size=8, weight="bold", rotation=90)
ax.text(105, 31, "CLIPS", color=red, size=8, weight="bold")
label(0.465, 0.818, "01    Check sliding fit", teal, 14, "bold")
label(0.465, 0.761, "Lower each bar over the four posts, small holes to small posts.")
label(0.465, 0.717, "Which slides freely with the least wobble? Count the notches.")
label(0.465, 0.624, "02    Try the earlier gear samples", gold, 14, "bold")
label(
    0.465, 0.566, "Start with the 3.0 mm pair. Use the largest pins that turn freely."
)
label(0.465, 0.522, "Insert from below. The head notches identify each pair.")
label(0.465, 0.432, "03    Build the pivot stand", slate, 14, "bold")
label(0.465, 0.376, "Turn the bridge feet down. Insert the planet from below.")
label(0.465, 0.334, "Fit one clip in the groove, then the sleeve and pointer.")
b = fig.add_axes([0.455, 0.031, 0.25, 0.26], aspect="equal")
b.axis("off")


def rect(x, y, w, h, c):
    b.add_patch(plt.Rectangle((x, y), w, h, fc=c))


for sign in (-1, 1):
    rect(3.15 if sign > 0 else -28, -12, 24.85, 12, slate)
    rect(19 if sign > 0 else -28, -34, 9, 22, slate)
rect(-10.77, -26, 21.54, 7, gold)
rect(-3, -19, 6, 22, gold)
rect(-2.55, 3, 5.1, 17.6, gold)
rect(-5.3, 0, 10.6, 1.6, red)
rect(-4.6, 1.6, 9.2, 13.4, ink)
rect(-21, 15, 42, 6, slate)
b.set_xlim(-32, 32)
b.set_ylim(-37, 25)
for y, s, c in [
    (18, "Pointer", slate),
    (9, "Sleeve", ink),
    (1, "Clip", red),
    (-6, "Bridge", slate),
    (-22, "Planet", gold),
]:
    b.text(32, y, s, color=c, fontsize=9, va="center", weight="bold")
label(0.79, 0.213, "Turn the pointer gently.", ink, 10, "bold")
label(0.79, 0.165, "Check for sticking,", ink, 10)
label(0.79, 0.121, "tilt or clip movement.", ink, 10)
fig.savefig(ROOT / "first-test.png", dpi=112)
