"""Screen pinion outer-wall reach in a temporary Bambu Studio slice."""

import numpy as np, re
from math import atan2, ceil, cos, hypot, sin, tau
from collections import defaultdict


def paths(f):
    layer = 0
    wall = False
    x = y = 0
    for line in f.open():
        if line.startswith("; CHANGE_LAYER"):
            layer += 1
            wall = False
        if line.startswith("; FEATURE:"):
            wall = line.startswith("; FEATURE: Outer wall")
        if not line.startswith(("G0 ", "G1 ", "G2 ", "G3 ")):
            continue
        if not layer:
            continue
        d = {
            k: float(v)
            for k, v in re.findall("([XYEIJK])(-?[.0-9]+)", line.split(";")[0])
        }
        u, v = d.get("X", x), d.get("Y", y)
        if wall and d.get("E", 0) > 0 and (x != u or y != v):
            if "I" in d or "J" in d:
                a, b = d.get("I", 0), d.get("J", 0)
                diff = atan2(v - y - b, u - x - a) - atan2(-b, -a)
                sw = diff % tau if line.startswith("G3") else -((-diff) % tau)
                steps = ceil(abs(sw) * hypot(a, b) / 0.1)
                for i in range(steps):
                    t = sw * i / steps
                    yield (
                        layer,
                        x + a - a * cos(t) + b * sin(t),
                        y + b - a * sin(t) - b * cos(t),
                    )
            else:
                yield layer, x, y
            yield layer, u, v
        x, y = u, v


# Tooth count and outside radius in millimetres, for the v5 production pinions.
PINIONS = {
    "Planet": (16, 10.7775),
    "TransferPinion": (16, 10.8),
    "CageInput": (24, 15.6),
}


def measure(name, path, settings, layers):
    n, r = PINIONS[name]
    widths = [
        float(settings[k])
        for k in ("initial_layer_line_width", "outer_wall_line_width")
    ]
    data = defaultdict(list)
    for k, x, y in paths(path):
        data[k].append((x, y))
    err = []
    assert sorted(data) == list(range(1, layers + 1))
    # Fit a center by symmetry. Infer the tooth phase from the n-th harmonic
    # of the outer points to allow for the slicer's automatic bed rotation.
    for k, L in data.items():
        xy = np.array(L)
        c = (xy.max(axis=0) + xy.min(axis=0)) / 2
        z = (xy[:, 0] - c[0]) + 1j * (xy[:, 1] - c[1])
        th = np.angle(z) * n
        a = np.angle(np.exp(1j * th[abs(z) > r - 0.8]).mean())
        idx = np.rint((th - a) / tau).astype(int) % n
        reach = np.array(
            [max(abs(z[idx == i])) + widths[int(k != 1)] / 2 for i in range(n)]
        )
        err.append(reach - r)

    if np.max(np.abs(err[0])) > 0.25 or np.max(np.abs(err[1:])) > 0.08:
        raise ValueError(
            (name, "Check tooth tips and line widths", np.min(err), np.max(err))
        )
    return dict(
        tooth_layers=n * layers,
        first_layer_min_mm=round(float(np.min(err[0])), 4),
        other_layers_min_mm=round(float(np.min(err[1:])), 4),
        other_layers_max_mm=round(float(np.max(err[1:])), 4),
    )
