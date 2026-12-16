"""Spring motor dimensions, mm. +Z is up, clockwise winding is positive."""

from math import sin, cos, pi, atan2, radians
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "bench"))
import fit as f

W = 1.80
H = 7.2
RI, RO = 22, 75
SPAN = RO - RI
SWEEP = 6 * pi
POST = 96
R = 80
LINE = R + f.CORD / 2
X, Y = LINE + f.PX, -185
RATIO = -f.PX / LINE
WIND = 100
PIN = 60
TAB = 300
SEAT = 40


def polar(r, deg):
    return r * cos(radians(deg)), r * sin(radians(deg))


def point(t, s=0):
    a = t * SWEEP
    r = RI + SPAN * t
    b = a - atan2(SPAN, r * SWEEP)
    return r * cos(a) + s * W / 2 * cos(b), r * sin(a) + s * W / 2 * sin(b)
