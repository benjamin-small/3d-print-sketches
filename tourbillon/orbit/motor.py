"""Orbit v5. Millimetres and degrees. Positive wind is clockwise."""

from math import sin, cos, pi, atan2, radians
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "bench"))
import fit as f

W, H = 3.0, 36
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
INPUT = 24
SUN = 104
PLANET = 16
CAGE = 72
G = SUN / PLANET
DRIVE = FAST * SLOW / (PINION * INPUT)
RATIO = G * DRIVE
MID = -(FAST + INPUT) * MODULE / 2 - 0.15
Y = MID - (SLOW + PINION) * MODULE / 2 - 0.15


def polar(r, deg):
    return r * cos(radians(deg)), r * sin(radians(deg))


def point(t, s=0):
    a = t * SWEEP
    r = RI + SPAN * t
    b = a - atan2(SPAN, r * SWEEP)
    return r * cos(a) + s * W / 2 * cos(b), -r * sin(a) - s * W / 2 * sin(b)


SUN_MODULE = 2 * (CAGE - 0.15) / (SUN + PLANET)
STUDS = [(-37, 0), (37, 0), (0, 38)]
f.WIDTH = 1.60  # Local balance ribbon for this revision only.
