"""Build the mainspring variant without writing to the Gravity project."""

import FreeCAD as App
import Part
import FreeCADGui as Gui
import os, sys, tempfile
import motor as m
import cad
from cad import V, disk, box, ring, beam, join, hole, STEEL, BRONZE, NAVY, GOLD
from motor import f, polar


def stand():
    pieces = [
        disk(20, -8, 8),
        box(0, 0, 205, 21, -8, 8),
        box(m.POST, 0, 12, 20, 0, m.SEAT),
        disk(2.5, 0, 17, *polar(60, 6)),
    ]
    for a in (120, 240, 20):
        x, y = polar(95, a)
        pieces.extend([beam(x, y, 17, -8, 8), disk(9, -8, 8, x, y)])
    p = join(pieces).cut(hole(0, 0, f.AXLE)).cut(hole(*polar(68, 20), 3.5))
    for y in (-5, 5):
        p = p.cut(disk(f.PILOT / 2, m.SEAT - 10, 12, m.POST, y))
    for a in (120, 180, 240, 20):
        p = p.cut(hole(*polar(95, a), 5.5))
    return p


def reel():
    components = [
        disk(83.2, 6, 2),
        disk(m.R, 8, 3),
        Part.makeCone(m.R, 81.8, 2, V(0, 0, 11)),
        disk(81.8, 13, 1),
    ]
    rim = join(components).cut(hole(0, 0, 150))
    parts = [rim, disk(14.5, 6, m.SEAT - 6)]
    for a in (0, 120, 240):
        parts.append(beam(*polar(77, a), 6, 6, 6))
    x, y = polar(68, 120)
    parts.append(disk(4.5, 6, 6, x, y))
    p = join(parts).cut(hole(x, y, 3.5)).cut(hole(0, 0, f.BEARING))
    # Lead from the groove to a stopper knot below the bottom flange.
    p = p.cut(disk(0.85, 5, 5, *polar(81.6, m.TAB)))
    for x in (-10, 10):
        p = p.cut(disk(f.PILOT / 2, m.SEAT - 10, 12, x, 0))
    return p


def mainspring():
    z, h = m.SEAT, m.H
    edges = []
    for s in (1, -1):
        curve = Part.BSplineCurve()
        curve.interpolate([V(*m.point(j / 540, s), z) for j in range(541)])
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
    strip = Part.Face(loop).extrude(V(0, 0, h))
    p = join(
        [
            strip,
            disk(14.5, z, h),
            box(17, 0, 10, 6, z, h),
            disk(3, z, h, m.RI, 0),
            disk(3.5, z, h, m.RO, 0),
            box(85, 0, 20, 7, z, h),
            box(m.POST, 0, 12, 20, z, h),
        ]
    ).cut(hole(0, 0, 12))
    for s in (-1, 1):
        p = p.cut(hole(s * 10, 0, 3.5)).cut(hole(m.POST, s * 5, 3.5))
    return p


def build(tmp):
    cad.Gui = Gui
    cad.ROOT = tmp
    records = cad.build()
    doc = App.ActiveDocument
    doc.Label = "Windup 03"
    for obj in records[:]:
        if obj[0].startswith(("Sheave", "CrossPin", "GuideBearing", "EndShim")):
            doc.removeObject(obj[0])
            records.remove(obj)
    groups = {}
    doc.Controls.addProperty("App::PropertyAngle", "ReelAngle", "Pose")
    for i, name in enumerate(["MotorStand", "TakeUp", "Power"], 5):
        g = doc.addObject("App::Part", name)
        groups[i] = g
        rot = "Controls.ReelAngle" if i == 6 else "0 deg"
        g.setExpression(
            "Placement",
            f"placement(vector({m.X} mm; {m.Y} mm; {i - 5} * Controls.Lift); rotation(vector(0; 0; 1); {rot}))",
        )

    def add(i, name, shape, color, printed=False):
        if len(shape.Solids) != 1 or not shape.isValid():
            raise ValueError(name)
        obj = doc.addObject("Part::Feature", name)
        groups[i].addObject(obj)
        obj.Shape = shape
        obj.ViewObject.ShapeColor = tuple(
            int(color[j : j + 2], 16) / 255 for j in (0, 2, 4)
        )
        obj.ViewObject.DisplayMode = "Shaded"
        obj.ViewObject.Deviation = 0.1
        records.append((name, i, shape, color, printed))

    add(5, "Stand", stand(), NAVY, True)
    add(6, "Reel", reel(), GOLD, True)
    add(7, "Mainspring", mainspring(), "B43D20", True)
    add(5, "Spindle", disk(1.5, -8, 50), STEEL)
    add(5, "Collar", ring(2.2, 3.1, 0, 6), BRONZE)
    add(5, "Retainer", ring(2.5, 3, 40.4, 1.6), NAVY)
    for j, z in enumerate((6, 36)):
        add(6, "MotorBearing" + str(j), ring(5, 3, z, 4), STEEL)
    for s in (-1, 1):
        for inner in (True, False):
            x, y = (s * 10, 0) if inner else (m.POST, s * 5)
            z = m.SEAT + m.H
            add(
                6 if inner else 7,
                ("Core" if inner else "Mount") + str(s + 2),
                join([disk(1.34, z - 12, 12, x, y), disk(2.8, z, 2.4, x, y)]),
                STEEL,
            )
    doc.recompute()
    assert not any("Invalid" in o.State for o in doc.Objects)
    view = Gui.getDocument(doc.Name).activeView()
    view.viewTop()
    view.fitAll()
    doc.saveAs(str(m.HERE / "Windup-v3.FCStd"))
    return records


if __name__ == "__main__":
    try:
        Gui.showMainWindow()
        Gui.getMainWindow().hide()
        from pathlib import Path

        with tempfile.TemporaryDirectory() as tmp:
            cad.export(build(Path(tmp)), sys.argv[1])
    except Exception:
        import traceback

        traceback.print_exc()
        os._exit(1)
    os._exit(0)
