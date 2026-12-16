"""Independent interference check of the saved FreeCAD file with its native kernel."""

import FreeCAD as App
import Part
from itertools import combinations
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent


def check():
    doc = App.openDocument(str(HERE / "Windup-v3.FCStd"))
    doc.recompute()
    groups = [
        doc.Frame,
        doc.Escape,
        doc.Fork,
        doc.Oscillator,
        doc.Flexure,
        doc.MotorStand,
        doc.TakeUp,
        doc.Power,
    ]
    items = [
        (i, obj)
        for i, g in enumerate(groups)
        for obj in g.Group
        if obj.TypeId == "Part::Feature"
    ]
    for _, obj in items:
        assert len(obj.Shape.Solids) == 1 and obj.Shape.isValid(), obj.Name
    trace = json.loads((HERE / "motion.json").read_text())["angles"]
    # Include extremal poses as well as regular samples.
    ids = set(range(0, len(trace), 40))
    for axis in (1, 2):
        for op in (min, max):
            ids.add(op(range(len(trace)), key=lambda j: trace[j][axis]))
    poses = [[42, 0, 0, 0, 0]] + [trace[j] for j in sorted(ids)]
    count = 0
    print("Checking", len(items), "solids", len(poses), "poses", flush=True)
    for n, (a, b, c, wind, _) in enumerate(poses):
        doc.Controls.ReelAngle = -wind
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
                if i == 6 and j == 7 and a.startswith("Core") and b == "Mainspring":
                    continue
                if i == 5 and j == 6 and a in ("Spindle", "Retainer", "Collar"):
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
