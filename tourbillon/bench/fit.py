"""Pin-wheel bench, revision 2. Dimensions in millimetres, angles in degrees."""

from math import sin, cos, radians, pi, atan2

N = 15
R = 44
D = 60
B = 90
A = radians(42)
ORBIT = 46.25
ROLLER = 9
GAP = 0.22
JAW = 3.2
TIP = 25.6
ROOT = 15.8
AXES = (0, D, B)
WIDTH = 1.80
HEIGHT = 3.0
DRUM = 12
SHEAVE = 8
CORD = 0.30

# Positive Z points up from the plate. The mass falls off the -Y edge.
PX = -DRUM - CORD / 2
PY = -64
PZ = 2
BEARING = 10.12
DOWEL = 4.08
AXLE = 3.10
PILOT = 2.7
HUB = 14.5
POST = 66.5
INITIAL = [42.0, -4.6, 10.7]
PIN_R = 2
BANK = 8.5


def pallet(s):
    return s * ORBIT * sin(A), ORBIT * cos(A) - D


def stop(s):
    x, y = pallet(1)
    a = atan2(y, x) + radians(BANK)
    return s * (30 * cos(a) - 6.2 * sin(a)), D + 30 * sin(a) + 6.2 * cos(a)


def pin(i):
    return R * cos(i * 2 * pi / N), R * sin(i * 2 * pi / N)


def spiral(t):
    a = 6 * pi * t
    r = 18 + 28 * t
    return r * cos(a), r * sin(a)


def perimeter(n=540):
    # Normal offsets rather than radial steps preserve the beam width.
    for s in (1, -1):
        edge = []
        for j in range(n + 1):
            t = j / n
            x, y = spiral(t)
            a = 6 * pi * t - atan2(28, 6 * pi * (18 + 28 * t))
            edge.append((x + s * WIDTH / 2 * cos(a), y + s * WIDTH / 2 * sin(a)))
        yield edge
