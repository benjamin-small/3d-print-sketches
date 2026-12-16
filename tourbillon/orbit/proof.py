"""One model-only FDM plate with real v5 fits and reduced gear samples."""

import hashlib
import json
import tempfile
from pathlib import Path
import manifold3d as md
import trimesh
import numpy as np

from check_slice import MACHINE, FILAMENT, PROCESS, check as slice_plate
import motor as m
from teeth import profile
from export import check, write_3mf

OUT = m.HERE / "petg"
NAME = "Orbit-v5-first-plate"
C = md.CrossSection
PAIRS = [
    ("Sun", m.SUN, m.PLANET, m.SUN_MODULE, m.CAGE),
    ("Transfer", m.FAST, m.INPUT, m.MODULE, -m.MID),
    ("Drive", m.SLOW, m.PINION, m.MODULE, m.MID - m.Y),
]


def circle(r, x=0, y=0):
    return C.circle(r, 96).translate((x, y))


def slab(section, height=3.2):
    mesh = section.extrude(height).to_mesh()
    return trimesh.Trimesh(mesh.vert_properties[:, :3], mesh.tri_verts)


def gears(index, large, small, module):
    # Keep production involutes. Substitute a light arm, two common pivots
    # and matching dot counts so similar 16-tooth pinions stay identifiable.
    radius = large * module / 2
    arc = C([list(profile(large, 180 / large, module))])
    arc ^= C.square((18, 30)).translate((radius - 12, -15))
    arc += C.square((radius - 7, 10)).translate((0, -5)) + circle(5)
    pinion = C([list(profile(small, 0, module))])
    for i in range(index):
        arc -= circle(1, 11 + 5 * i)
        a = i * 2 * np.pi / index
        pinion -= circle(1, 5 * np.cos(a), 5 * np.sin(a))
    return arc - circle(1.55), pinion - circle(1.55)


def plate():
    parts = {}

    def add(name, part, x, y):
        check(part)
        part.apply_translation([x, y, 0])
        for other in parts.values():
            gap = np.maximum(
                other.bounds[0] - part.bounds[1], part.bounds[0] - other.bounds[1]
            )
            assert max(gap) > 3, (name, other.bounds)
        parts[name] = part

    for name, x, y in [("Spring", 0, 0), ("DriveCoupon", 120, 0), ("Coupon", 120, 72)]:
        add(name, trimesh.load_mesh(m.HERE / "print-files" / (name + ".stl")), x, y)
    bar = C.square((12, 122)).translate((-6, -6)) - circle(1.55)
    for i, (name, n, k, mod, d) in enumerate(PAIRS, 1):
        arm, gear = gears(i, n, k, mod)
        y = 120 + (i - 1) * 38
        add(name + "Sector", slab(arm), 6, y)
        add(name + "Sample", slab(gear), 132, y)
        bar -= circle(1.55, 0, d)
    add("Centers", slab(bar, 5), 162, 114)
    # Print on edge as for the mainspring. Bend across the 3 mm width.
    strip = C.square((3, 130)) + C.square((12, 25)).translate((-4.5, 0))
    add("FlexStrip", slab(strip, 10), 199, 77)
    return parts


if __name__ == "__main__":
    OUT.mkdir(exist_ok=True)
    pieces = plate()
    mesh = trimesh.util.concatenate(list(pieces.values()))
    path = OUT / (NAME + ".3mf")
    write_3mf(mesh, path, NAME)
    with tempfile.TemporaryDirectory() as d:
        result = slice_plate(NAME, Path(d), path)
    evidence = dict(
        unit="mm",
        physical_print_tested=False,
        sha256=hashlib.sha256(path.read_bytes()).hexdigest(),
        bounds=mesh.extents.round(4).tolist(),
        components={k: v.bounds.round(4).tolist() for k, v in pieces.items()},
        pairs=[
            dict(
                dots=i,
                stage=name,
                teeth=[n, k],
                centers_mm=round(d, 3),
                tip_mm=round(
                    2
                    * min(
                        abs(y)
                        for x, y in profile(k, 0, mod)
                        if x > (k / 2 + 1) * mod - 0.03
                    ),
                    4,
                ),
            )
            for i, (name, n, k, mod, d) in enumerate(PAIRS, 1)
        ],
        machine=MACHINE,
        filament=FILAMENT,
        process=PROCESS,
        slice=result,
    )
    (OUT / "first-plate.json").write_text(json.dumps(evidence, indent=2) + "\n")
    print(result)
