"""Reserve v4. Millimetres and degrees. Positive wind is clockwise."""

from math import sin, cos, pi, atan2, radians
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "bench"))
import fit as f

W, H = 2.6, 10
RI, RO = 26, 66
SPAN = RO - RI
SWEEP = 8 * pi
POST = 110
SEAT = 48
WIND = 320
MODULE = 1.2
PA = radians(22.5)
PINION = 16
FAST = 152
SLOW = 168
RATIO = FAST * SLOW / PINION**2
MID = -(FAST + PINION) * MODULE / 2 - 0.15
Y = MID - (SLOW + PINION) * MODULE / 2 - 0.15


def polar(r, deg):
    return r * cos(radians(deg)), r * sin(radians(deg))


def point(t, s=0):
    a = t * SWEEP
    r = RI + SPAN * t
    b = a - atan2(SPAN, r * SWEEP)
    return r * cos(a) + s * W / 2 * cos(b), -r * sin(a) - s * W / 2 * sin(b)
