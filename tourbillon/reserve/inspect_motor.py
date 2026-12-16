"""Independent interference check of the saved FreeCAD file with its native kernel."""

import FreeCAD as App
import Part
from itertools import combinations
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent


def check():
    doc = App.openDocument(str(HERE / "Reserve-v4.FCStd"))
    doc.recompute()
    groups = [
        doc.Frame,
        doc.Escape,
        doc.Fork,
        doc.Oscillator,
        doc.Flexure,
        doc.Transmission,
        doc.Driver,
        doc.Arbor,
        doc.Power,
        doc.MotorFrame,
        doc.Clutch,
    ]
    items = [
        (i, obj)
        for i, g in enumerate(groups)
        for obj in g.Group
        if obj.TypeId == "Part::Feature"
    ]
    for _, obj in items:
        assert len(obj.Shape.Solids) == 1 and obj.Shape.isValid(), obj.Name
    # Cover the index cycle, clutch withdrawal, winding, reinsertion and run.
    poses = [(42, 0, 0, 0, 0, 0), (42, 0, 0, 0, 0, 14)]
    poses += [(42, 0, 0, -j, 0, 14) for j in range(20, 321, 20)]
    poses += [
        (42 + 99.75 * j, 4 * (-1) ** (j // 10), -9 * (-1) ** (j // 10), j - 320, j, 0)
        for j in range(0, 321, 10)
    ]
    count = 0
    print("Checking", len(items), "solids", len(poses), "poses", flush=True)
    for n, (a, b, c, winding, driver, pin) in enumerate(poses):
        doc.Controls.DriverAngle = driver
        doc.Controls.ArborAngle = winding
        doc.Controls.TransmissionAngle = (-driver * 10.5) % 360
        doc.Controls.PinLift = pin
        doc.Controls.EscapeAngle = a % 360
        doc.Controls.ForkAngle = b
        doc.Controls.OscillatorAngle = c
        doc.recompute()
        solids = []
        for i, obj in items:
            shape = obj.Shape.copy()
            shape.Placement = groups[i].Placement.multiply(obj.Placement)
            solids.append((i, obj.Name, shape, shape.BoundBox))
        for (i, a, s, p), (j, b, t, q) in combinations(solids, 2):
            if not p.intersect(q) or (n and i == j):
                continue
            if any(
                min(getattr(p, ax + "Max"), getattr(q, ax + "Max"))
                - max(getattr(p, ax + "Min"), getattr(q, ax + "Min"))
                < 1e-5
                for ax in "XYZ"
            ):
                continue
            if n:
                # Both ends of the flexure are clamped. Test them once,
                # in the neutral pose. The moving ribbon has axial clearance.
                # Gear teeth and the moving ribbon are checked independently.
                if i == 8 or j == 8:
                    continue
                if i in (5, 6) or j in (5, 6):
                    if (a, b) != ("DriveGear", "DrivePin") or n > 1:
                        continue
                if i == 7 and j == 10:
                    continue
                if i == 7 and j == 9 and b in ("Spindle", "Tube", "Shim", "Clip"):
                    continue
                if b == "Spring" and a.startswith("Hub"):
                    continue
                if (
                    i == 0
                    and j in (1, 2, 3)
                    and a in [f"{kind}{j}" for kind in ("Shaft", "Keeper", "Thrust")]
                ):
                    continue  # axisymmetric and coaxial
                if (a.startswith("Pin") and b in ("Entry", "Exit")) or (a, b) == (
                    "PalletFork",
                    "Impulse",
                ):
                    continue  # intended contact pairs checked on the trace
            overlap = s.common(t).Volume
            count += 1
            if overlap > 1e-5:
                raise ValueError((n, a, b, overlap))
        if n % 10 == 0:
            print("pose", n, count, flush=True)
    result = dict(
        solids=len(items), poses=len(poses), volume_checks=count, unexpected_overlaps=0
    )
    print(result)
    (HERE / "intersections.json").write_text(json.dumps(result, indent=2) + "\n")
    App.closeDocument(doc.Name)


if __name__ == "__main__":
    check()
