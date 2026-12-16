"""Measure continuous extruded outer perimeters in temporary Bambu slices."""

from math import atan2, hypot, tau
import re


def longest(path):
    values = []
    wall = False
    run = 0
    x = y = 0
    for line in path.open():
        if line.startswith("; CHANGE_LAYER"):
            values.append(0)
            wall = False
        if line.startswith("; FEATURE:"):
            wall = line.startswith("; FEATURE: Outer wall")
            run = 0
        if not line.startswith(("G0 ", "G1 ", "G2 ", "G3 ")):
            continue
        d = {
            k: float(v)
            for k, v in re.findall(r"([XYIJE])(-?[.\d]+)", line.split(";")[0])
        }
        u, v = d.get("X", x), d.get("Y", y)
        if wall and d.get("E", 0) > 0 and values:
            if "I" in d or "J" in d:
                a, b = d.get("I", 0), d.get("J", 0)
                angle = atan2(v - y - b, u - x - a) - atan2(-b, -a)
                run += hypot(a, b) * (
                    (angle if line.startswith("G3") else -angle) % tau
                )
            else:
                run += hypot(u - x, v - y)
            values[-1] = max(run, values[-1])
        elif u != x or v != y or d.get("E", 0) < 0:
            run = 0
        x, y = u, v
    return [round(l, 1) for l in values]
