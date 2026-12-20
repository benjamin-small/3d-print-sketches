"""Check printed interfaces, engaged pose and sweep of rigid parts."""

import itertools
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "orbit"))
import motor as m
import numpy as np
import trimesh
from check_fit import test_pair

from build import ROOT, solid


def check(data):
    bodies = {}
    rest = {}
    for part in data:
        name = part["name"]
        obj = solid(trimesh.Trimesh(part["verts"], part["faces"]))
        bodies[name] = obj
        rest[name] = obj.rotate((0, 0, part["angle"])).translate(part["xyz"])

    def overlap(a, b):
        return (a ^ b).volume()

    n = 0
    for first, second in itertools.combinations(rest, 2):
        vol = overlap(rest[first], rest[second])
        assert vol < 0.0001, (first, second, vol)
        n += 1

    # All other cage-height hardware stays at r<122, clear of the motor.
    # Full azimuth of planet against compound pinion and deck.
    for angle in range(0, 360, 2):
        p = (
            bodies["Planet"]
            .rotate((0, 0, 42 + angle * m.G))
            .translate((0, -72, 41))
            .rotate((0, 0, angle))
        )
        for other in ["Deck", "Transfer"]:
            assert overlap(p, rest[other]) < 1e-5, (angle, other)
    # Check actual clutch through all 12 index positions, withdrawn and seated.
    for i in range(12):
        clutch = (
            rest["Clutch"]
            .translate((0, -m.Y, 0))
            .rotate((0, 0, 30 * i))
            .translate((0, m.Y, 0))
        )
        for dz in range(0, 15, 2):
            for other in ["Drive", "Deck", "Sleeve"]:
                assert overlap(clutch.translate((0, 0, dz)), rest[other]) < 1e-5, (
                    i,
                    dz,
                    other,
                )
    # At the limits, the lever should reach a bank. Check its intended
    # working swing against stationary posts without assuming square shafts.
    for angle in np.linspace(-6, 6, 49):
        lever = bodies["Lever"].rotate((0, 0, angle)).translate((0, -12, 41))
        assert overlap(lever, rest["Carrier"]) < 1e-5, angle
    for angle in np.linspace(-12, 12, 49):
        rim = bodies["Balance"].rotate((0, 0, angle)).translate((0, 18, 41))
        assert overlap(rim, rest["Carrier"]) < 1e-5, angle

    tests = dict(
        assembly_pairs=n,
        planet_poses=180,
        clutch_poses=96,
        lever_poses=49,
        balance_poses=49,
        unexpected_overlaps=0,
        drive=test_pair(152, 32),
        transfer=test_pair(136, 40),
        planet=test_pair(m.SUN, m.PLANET, m.SUN_MODULE),
    )
    (ROOT / "fit.json").write_text(json.dumps(tests, indent=2) + "\n")


if __name__ == "__main__":
    check(json.loads(Path(sys.argv[1]).read_text()))
