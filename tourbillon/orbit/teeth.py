"""Sample standard full-depth involutes with circular tooth thinning."""

from math import pi, tan, acos, cos, sin
from motor import MODULE, PA


def profile(n, phase=0, module=MODULE):
    rp = n * module / 2
    base = rp * cos(PA)
    root = rp - 1.25 * module
    tip = rp + module
    half = pi / (2 * n) - 0.065 / rp
    flank = []
    if root < base:
        flank.append((root, half + tan(PA) - PA))
    for k in range(7):
        r = max(root, base) + (tip - max(root, base)) * k / 6
        a = acos(min(1, base / r))
        flank.append((r, half + tan(PA) - PA - tan(a) + a))
    for i in range(n):
        c = 2 * pi * i / n + phase * pi / 180
        for side, points in ((-1, flank), (1, reversed(flank))):
            for r, angle in points:
                yield r * cos(c + side * angle), r * sin(c + side * angle)
