"""Reopen the native assembly. Check the saved expressions and sampled poses."""
import FreeCAD as App
import Part
from itertools import combinations
import json
from pathlib import Path

import layout as L

ROOT = Path(__file__).resolve().parent


def check():
    doc = App.openDocument(str(ROOT/'Escapement.FCStd'))
    doc.recompute()
    controls = doc.Controls
    groups = [doc.Frame, doc.Wheel, doc.Lever, doc.Balance]
    parts = [(i, obj) for i, group in enumerate(groups) for obj in group.Group
             if obj.TypeId.startswith('Part::') and not obj.Name.endswith(('Bore', 'Blank'))]
    assert len(parts) == 31, [(i, obj.Name) for i, obj in parts]
    for _, obj in parts:
        assert obj.Shape.isValid() and len(obj.Shape.Solids) == 1, obj.Name
    assert abs(doc.BalanceRim.Shape.BoundBox.XLength - 60) < 1e-5
    controls.Lift = 5
    controls.BoreRadius = 1.8
    doc.recompute()
    for i, group in enumerate(groups[1:]):
        assert abs(group.Placement.Base.z - 5*(i+1)) < 1e-6
        assert abs(group.Placement.Base.y - L.AXES[i]) < 1e-6
    for obj in (doc.BalanceRimBore, doc.ForkBore, doc.EscapeRimBore):
        assert abs(obj.Radius.Value - 1.8) < 1e-6
    controls.BoreRadius = L.BORE_R
    controls.Lift = 0
    trace = json.loads((ROOT/'motion.json').read_text())
    poses = trace['angles'][::10]
    checks = 0
    for n, angles in enumerate(poses):
        controls.WheelAngle, controls.LeverAngle, controls.BalanceAngle = (v % 360 if v > 360 else v for v in angles)
        doc.recompute()
        for group, angle in zip(groups[1:], angles):
            expect = App.Rotation(App.Vector(0, 0, 1), angle)
            assert group.Placement.Rotation.isSame(expect, 1e-6), (group.Label, angle)
        placed = []
        for i, obj in parts:
            shape = obj.Shape.copy()
            shape.Placement = groups[i].Placement.multiply(obj.Placement)
            placed.append((i, obj.Name, shape, shape.BoundBox))
        for (i, a, s, b1), (j, b, t, b2) in combinations(placed, 2):
            if (i == j and n) or not b1.intersect(b2):
                continue
            # The two intentional interfaces are verified using planar distances
            # at full trace resolution in tests/test_escapement.py.
            if (a.startswith('Pin') and b in ('Entry', 'Exit')) or (a, b) == ('Fork', 'ImpulsePin'):
                continue
            # A coaxial circular support is invariant under its rotor's rotation.
            if n and a in ('Arbor', 'Shoulder', 'Arbor001', 'Shoulder001', 'Arbor002', 'Shoulder002'):
                if abs(s.BoundBox.Center.y - L.AXES[j-1]) < 1e-6:
                    continue
            if any(min(getattr(b1, k+'Max'), getattr(b2, k+'Max')) -
                   max(getattr(b1, k+'Min'), getattr(b2, k+'Min')) < 1e-6 for k in 'XYZ'):
                continue
            checks += 1
            overlap = s.common(t).Volume
            assert overlap < 1e-6, (n, a, b, overlap)
    print(f'Checked {len(parts)} solids, {len(poses)} poses and {checks} volume intersections.')
    App.closeDocument(doc.Name)


if __name__ == '__main__':
    check()
