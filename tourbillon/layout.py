"""Stationary pin-wheel escapement, study 1. Local coordinates in mm."""
from math import cos, radians, sin

PINS = 15
PITCH = 22.0
PIN_R = 1.0
PALLET_R = 1.1
PALLET_ORBIT = PITCH + 1.2
# Pallets span 3.5 pitches, so a half-pitch alternates sides.
HALF_SPAN = radians(3.5 * 180 / PINS)
LEVER_Y = 30.0
BALANCE_Y = 45.0
BALANCE_R = 30.0
ROLLER_OFFSET = 4.5
ROLLER_R = 1.0
FORK_GAP = 0.10  # on each side
FORK_WIDTH = 1.6
FORK_LENGTH = 5.2
FORK_X = ROLLER_R + FORK_GAP + FORK_WIDTH / 2
FORK_Y = BALANCE_Y - LEVER_Y - ROLLER_OFFSET
ARM_WIDTH = 3.2
STOP_R = 1.5
SHAFT_R = 1.5
BORE_R = 1.7
START = (42.3, -5.0, 11.5)  # degrees, released from rest
AXES = (0.0, LEVER_Y, BALANCE_Y)


def pins():
    for i in range(PINS):
        a = radians(i * 360 / PINS)
        yield PITCH * cos(a), PITCH * sin(a)


def pallet(side):
    return (side * PALLET_ORBIT * sin(HALF_SPAN),
            PALLET_ORBIT * cos(HALF_SPAN) - LEVER_Y)


def stop(side):
    """Fixed post just beyond the working swing, above each lever arm."""
    from math import atan2
    x, y = pallet(1)
    a = atan2(y, x) + radians(8.5)
    offset = ARM_WIDTH / 2 + STOP_R
    return (side * (15 * cos(a) - offset * sin(a)),
            LEVER_Y + 15 * sin(a) + offset * cos(a))
