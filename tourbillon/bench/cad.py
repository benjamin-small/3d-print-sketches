"""Build revision 2 in the Python shipped with FreeCAD. No print settings."""

import FreeCAD as App
import Part
import json
import os
import sys
from pathlib import Path
from math import sin, cos, degrees, atan2, hypot, pi

import fit as f

ROOT = Path(__file__).parent.resolve()
V = App.Vector
Z = V(0, 0, 1)
GOLD, TEAL, NAVY, RED, STEEL, BRONZE = (
    "E8A742",
    "137783",
    "23384D",
    "D85229",
    "BBCAD1",
    "BE7739",
)


def disk(r, z, h, x=0, y=0):
    return Part.makeCylinder(r, h, V(x, y, z))


def box(x, y, w, l, z, h):
    return Part.makeBox(w, l, h, V(x - w / 2, y - l / 2, z))


def hole(x, y, diam):
    return disk(diam / 2, -10, 75, x, y)


def ring(r, diam, z, h, x=0, y=0):
    return disk(r, z, h, x, y).cut(hole(x, y, diam))


def beam(x, y, w, z, h):
    l = hypot(x, y)
    shape = box(0, l / 2, w, l, z, h)
    shape.rotate(V(), Z, degrees(atan2(-x, y)))
    return shape


def join(items):
    return items[0].fuse(items[1:]).removeSplitter()


def plate():
    p = box(0, 44, 144, 232, -8, 8)
    p = p.makeFillet(13, [e for e in p.Edges if e.BoundBox.ZLength > 7])
    # Cable exit and sheave pocket, open to the edge. Seat the axle from above.
    p = p.cut(box(f.PX, -64, 10.4, 24, -10, 20))
    parts = [
        p,
        disk(7, 0, 20, 0, f.D),
        disk(6, 0, 22, 0, f.B),
        box(f.POST, f.B, 11, 20, 0, 57),
    ]
    for s in (-1, 1):
        parts += [disk(3, 0, 38, *f.stop(s)), box(f.PX + s * 8.7, f.PY, 7, 14, 0, 6)]
    p = join(parts).cut(box(f.PX, f.PY, 26, 3.2, 0.5, 8))
    for y in f.AXES:
        p = p.cut(hole(0, y, f.AXLE))
    for s in (-1, 1):
        p = p.cut(disk(f.PILOT / 2, 47, 12, f.POST, f.B + s * 5))
        for y in (-30, 128):
            p = p.cut(hole(63 * s, y, 5.5))
    return p


def wheel(balance=False):
    r, w, h, z = (60, 9, 8, 42) if balance else (49, 10, 6, 15)
    items = [
        ring(r, 2 * (r - w), z, h),
        disk(f.HUB if balance else 15, z, h + (7 if balance else 0)),
    ]
    for i in range(4 if balance else 5):
        a = 2 * pi * i / (4 if balance else 5)
        items.append(beam((r - 3) * sin(a), -(r - 3) * cos(a), 6, z, h))
    p = join(items).cut(hole(0, 0, f.BEARING))
    if balance:
        p = p.cut(hole(0, -f.ROLLER, f.DOWEL))
        for x in (-10, 10):
            p = p.cut(hole(x, 0, f.PILOT))
        # The index notch is opposite the impulse pin.
        p = p.cut(disk(2, 41, 10, 0, 60))
    else:
        for i in range(f.N):
            p = p.cut(hole(*f.pin(i), f.DOWEL))
    return p


def barrel():
    spool = join([disk(17, 3, 2), disk(f.DRUM, 5, 10)]).cut(hole(0, 0, f.BEARING))
    for y in (-2, 2):
        spool = spool.cut(hole(-14.5, y, 1.8))
    return spool


def lever():
    z, h = 30, 8
    items = [
        disk(8, z, h),
        box(0, 8, 6.4, 14, z, h),
        box(0, f.ROOT - 1.6, 2 * (2 + f.GAP + f.JAW), 3.2, z, h),
    ]
    for s in (-1, 1):
        x, y = f.pallet(s)
        items += [
            beam(x, y, 6.4, z, h),
            disk(4.8, z, h, x, y),
            box(
                s * (2 + f.GAP + f.JAW / 2),
                (f.ROOT + f.TIP) / 2,
                f.JAW,
                f.TIP - f.ROOT,
                z,
                h,
            ),
        ]
    shape = join(items).cut(hole(0, 0, f.BEARING))
    for s in (-1, 1):
        shape = shape.cut(hole(*f.pallet(s), f.DOWEL))
    return shape


def spring():
    z, h = 57, f.HEIGHT
    edges = []
    for path in f.perimeter():
        curve = Part.BSplineCurve()
        curve.interpolate([V(x, y, z) for x, y in path])
        edges.append(curve.toShape())
    a, b = edges
    loop = Part.Wire(
        [
            a,
            Part.makeLine(a.lastVertex().Point, b.lastVertex().Point),
            b.reversed(),
            Part.makeLine(b.firstVertex().Point, a.firstVertex().Point),
        ]
    )
    ribbon = Part.Face(loop).extrude(V(0, 0, h))
    pieces = [
        ribbon,
        disk(f.HUB, z, h),
        box(15, 0, 6, 5, z, h),
        disk(2.5, z, h, 18, 0),
        disk(3.5, z, h, 46, 0),
        box(56, 0, 20, 7, z, h),
        box(f.POST, 0, 11, 20, z, h),
    ]
    p = join(pieces).cut(hole(0, 0, 12))
    for s in (-1, 1):
        p = p.cut(hole(s * 10, 0, 3.5)).cut(hole(f.POST, s * 5, 3.5))
    return p


def sheave():
    items = [
        disk(9.8, 0, 0.8),
        Part.makeCone(9.8, 8, 2.2, V(0, 0, 0.8)),
        disk(8, 3, 2),
        Part.makeCone(8, 9.8, 2.2, V(0, 0, 5)),
        disk(9.8, 7.2, 0.8),
    ]
    return join(items).cut(hole(0, 0, f.BEARING))


def gauge():
    p = box(0, 0, 64, 32, 0, 8)
    for i, x in enumerate([-22, 0, 22]):
        p = p.cut(hole(x, 6, f.BEARING + (i - 1) * 0.10))
        p = p.cut(hole(x, -7, f.DOWEL + (i - 1) * 0.10))
        p = p.cut(hole(x + 6, -7, f.AXLE + (i - 1) * 0.10))
    p = p.cut(hole(-12, 6, f.PILOT))
    # Edge notch marks the small end of each row. A slot duplicates the fork.
    return p.cut(hole(-32, 6, 5)).cut(box(11, -13, 4 + 2 * f.GAP, 12, -1, 10))


def horizontal(shape, x, y, z):
    out = shape.copy()
    out.rotate(V(), V(0, 1, 0), 90)
    out.translate(V(x, y, z))
    return out


def build():
    doc = App.newDocument("PinWheelBench")
    values = doc.addObject("App::VarSet", "Controls")
    values.Label = "00   Inspection poses"
    groups = []
    records = []
    for i, name in enumerate(("Frame", "Escape", "Fork", "Oscillator", "Flexure")):
        part = doc.addObject("App::Part", name)
        groups.append(part)
        if not i:
            continue
        values.addProperty("App::PropertyAngle", name + "Angle", "Pose")
        setattr(values, name + "Angle", 42 if i == 1 else 0)
        if i == 1:
            values.addProperty("App::PropertyLength", "Lift", "Pose")
        y = [0, 0, f.D, f.B, f.B][i]
        part.setExpression(
            "Placement",
            f"placement(vector(0 mm; {y} mm; {i} * Controls.Lift); rotation(vector(0; 0; 1); Controls.{name}Angle))",
        )

    def add(i, name, p, color, printed=False):
        if len(p.Solids) != 1 or not p.isValid() or p.Volume <= 0:
            raise ValueError(name)
        obj = doc.addObject("Part::Feature", name)
        groups[i].addObject(obj)
        obj.Shape = p
        obj.ViewObject.ShapeColor = tuple(
            int(color[j : j + 2], 16) / 255 for j in (0, 2, 4)
        )
        obj.ViewObject.DisplayMode = "Shaded"
        obj.ViewObject.Deviation = 0.10
        records.append((name, i, p, color, printed))

    add(0, "Bed", plate(), NAVY, True)
    add(1, "EscapeWheel", wheel(), GOLD, True)
    add(1, "Barrel", barrel(), BRONZE, True)
    add(2, "PalletFork", lever(), GOLD, True)
    add(3, "Balance", wheel(True), TEAL, True)
    add(4, "Spring", spring(), RED, True)
    for i in range(f.N):
        add(1, "Pin%02d" % i, disk(2, 15, 12, *f.pin(i)), STEEL)
    for s in (-1, 1):
        add(2, "Entry" if s == 1 else "Exit", disk(2, 22, 16, *f.pallet(s)), RED)
    add(3, "Impulse", disk(2, 34, 16, 0, -f.ROLLER), RED)
    for i, (y, low, seat, upper) in enumerate(
        zip(f.AXES, [0, 20, 22], [3, 30, 42], [17, 34, 46]), 1
    ):
        end = [22, 40, 52][i - 1]
        add(0, f"Shaft{i}", disk(1.5, -8, end + 8, 0, y), STEEL)
        add(0, f"Thrust{i}", ring(2.2, 3.1, low, seat - low, 0, y), BRONZE)
        add(0, f"Keeper{i}", ring(2.5, 3, upper + 4.4, end - upper - 4.4, 0, y), NAVY)
        for j, z in enumerate([seat, upper]):
            add(i, f"Bearing{i}{j}", ring(5, 3, z, 4), STEEL)
    for s in (-1, 1):
        for inner in (True, False):
            x, y = (s * 10, 0) if inner else (f.POST, s * 5)
            screw = join([disk(1.34, 52, 8, x, y), disk(2.8, 60, 2.4, x, y)])
            add(
                3 if inner else 4,
                ("Hub" if inner else "Anchor") + str(s + 2),
                screw,
                STEEL,
            )

    def guide(p, x):
        return horizontal(p, f.PX + x, f.PY, f.PZ)

    add(0, "Sheave", guide(sheave(), -4), BRONZE, True)
    add(0, "CrossPin", guide(disk(1.5, 0, 24), -12), STEEL)
    for i, x in enumerate((-4, 0)):
        add(0, f"GuideBearing{i}", guide(ring(5, 3, 0, 4), x), STEEL)
        add(0, f"EndShim{i}", guide(ring(2.2, 3.1, 0, 1), -5 if i == 0 else 4), GOLD)
    doc.recompute()
    if any("Invalid" in o.State for o in doc.Objects):
        raise ValueError("Failed recompute")
    view = Gui.getDocument(doc.Name).activeView()
    if view:
        view.viewTop()
        view.fitAll()
    doc.saveAs(str(ROOT / "Bench-v2.FCStd"))
    return records


def export(records, dest):
    items = []
    for name, i, p, color, printed in records + [("Coupon", -1, gauge(), TEAL, True)]:
        if not p.isValid() or len(p.Solids) != 1:
            raise ValueError(name)
        p = p.Solids[0]
        v, t = p.tessellate(0.015)
        items.append(
            dict(
                name=name,
                rotor=i,
                color=color,
                printed=printed,
                verts=[[round(x, 6) for x in pt] for pt in v],
                faces=t,
                volume=p.Volume,
                polar=p.MatrixOfInertia.A33
                + p.Volume * (p.CenterOfMass.x**2 + p.CenterOfMass.y**2),
            )
        )
    with open(dest, "w") as out:
        json.dump(dict(axes=[0, f.D, f.B, f.B], meshes=items), out)


if __name__ == "__main__":
    if App.GuiUp or len(sys.argv) != 2:
        raise RuntimeError("Run from the terminal with an output JSON path")
    import FreeCADGui as Gui

    try:
        Gui.showMainWindow()
        Gui.getMainWindow().hide()
        export(build(), sys.argv[1])
    except Exception:
        import traceback

        traceback.print_exc()
        os._exit(1)
    # Avoid tearing down the embedded GUI during Python finalization.
    os._exit(0)
