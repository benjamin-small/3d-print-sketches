"""Build the two-deck Reserve from shared escapement solids in FreeCAD."""

import FreeCAD as App
import Part
import FreeCADGui as Gui
import os, sys, tempfile
import motor as m
from motor import f, polar
import cad
from cad import (
    V,
    Z,
    disk,
    box,
    ring,
    beam,
    join,
    hole,
    STEEL,
    BRONZE,
    NAVY,
    GOLD,
    TEAL,
    RED,
)
from teeth import profile


def gear(n, z, h, phase):
    path = [V(x, y, z) for x, y in profile(n, phase)]
    return Part.Face(Part.makePolygon(path + [path[0]])).extrude(V(0, 0, h))


def spoked(n, z, phase, hub, high, bore):
    r = n * m.MODULE / 2
    rim = gear(n, z, 7, phase).cut(hole(0, 0, 2 * (r - 10)))
    items = [rim, disk(hub, z, high)]
    for i in range(6):
        items.append(beam(*polar(r - 6, 60 * i), 8, z, 7))
    return join(items).cut(hole(0, 0, bore))


def slow():
    p = spoked(m.SLOW, 13, 0, 20, 12, 16.12)
    return p.cut([hole(*polar(16, 90 + i * 20), 3.55) for i in range(18)])


def upper():
    p = cad.plate().cut(box(0, -80, 160, 60, -10, 22))
    return join([p, box(0, -37, 234, 54, -8, 8)]).cut(
        [hole(s * 104, y, 3.4) for s in [-1, 1] for y in [-48, -25]]
    )


def lower():
    items = [
        box(0, -79, 234, 30, -8, 8),
        box(0, m.Y, 234, 30, -8, 8),
        box(0, (m.Y - 80) / 2, 40, -m.Y - 80, -8, 8),
        box(m.POST, m.Y, 12, 20, 0, 48),
    ]
    for s in [-1, 1]:
        items.extend(
            [
                box(s * 104, -125, 24, 122, -8, 8),
                beam(s * 75, -79, 19, -8, 8).translated(V(0, m.Y, 0)),
                disk(12, -8, 8, s * 75, m.Y - 79),
            ]
        )
    p = join(items).cut(hole(0, m.MID, f.AXLE)).cut(hole(0, m.Y, 5.1))
    for s in [-1, 1]:
        p = p.cut(disk(1.35, 36, 13, m.POST, m.Y + 5 * s))
        for y in [-78, -101]:
            p = p.cut(hole(s * 104, y, 3.4))
    return p


def strap(x):
    p = box(x, -63, 18, 96, 0, 5)
    return p.cut([hole(x, y, 4.4) for y in [-101, -78, -48, -25]])


def pierced(p):
    return p.cut(
        [disk(1.75, 45, 30, x, 0) for x in [-13, 13]] + [disk(1.7, 45, 35, 0, 16)]
    )


def arbor():
    p = ring(20, 16.12, 26, 22).cut(hole(0, 16, 3.4))
    return p.cut([disk(1.35, 36, 13, x, 0) for x in [-13, 13]])


def crank():
    arm = beam(*polar(110, -10), 9, 60, 6)
    return pierced(
        join(
            [
                disk(20, 60, 6),
                arm,
                disk(4.5, 60, 6, *polar(110, -10)),
                box(0, -2, 13, 22, 66, 15),
            ]
        )
    )


def mainspring():
    z, h = m.SEAT, m.H
    edges = []
    for s in (1, -1):
        curve = Part.BSplineCurve()
        curve.interpolate([V(*m.point(j / 720, s), z) for j in range(721)])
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
            disk(20, z, h),
            box(22, 0, 8, 6, z, h),
            disk(3, z, h, m.RI, 0),
            disk(3.5, z, h, m.RO, 0),
            box(88, 0, 44, 7, z, h),
            box(m.POST, 0, 12, 20, z, h),
        ]
    ).cut(hole(0, 0, 12))
    return pierced(p).cut([hole(m.POST, y, 3.5) for y in [-5, 5]])


def build(tmp):
    cad.Gui = Gui
    cad.ROOT = tmp
    records = cad.build()
    doc = App.ActiveDocument
    doc.Label = "Reserve 04"
    for obj in records[:]:
        if obj[0].startswith(
            ("Sheave", "CrossPin", "GuideBearing", "EndShim", "Barrel", "Bed")
        ):
            doc.removeObject(obj[0])
            records.remove(obj)
    groups = {0: doc.Frame, 1: doc.Escape}
    for i, name in enumerate(
        ["Transmission", "Driver", "Arbor", "Power", "MotorFrame", "Clutch"], 5
    ):
        g = doc.addObject("App::Part", name)
        groups[i] = g
        rot = "0 deg"
        if i in (5, 6, 7):
            doc.Controls.addProperty("App::PropertyAngle", name + "Angle", "Pose")
            rot = "Controls." + name + "Angle"
        if i == 10:
            doc.Controls.addProperty("App::PropertyLength", "PinLift", "Pose")
            rot = "Controls.ArborAngle"
        lift = "Controls.PinLift" if i == 10 else "0 mm"
        g.setExpression(
            "Placement",
            f"placement(vector(0 mm; {m.MID if i == 5 else m.Y} mm; {lift}); rotation(vector(0; 0; 1); {rot}))",
        )

    def add(i, name, shape, color, printed=False):
        if len(shape.Solids) != 1 or not shape.isValid():
            raise ValueError(name)
        print(name, flush=True)
        obj = doc.addObject("Part::Feature", name)
        groups[i].addObject(obj)
        obj.Shape = shape
        obj.ViewObject.ShapeColor = tuple(
            int(color[j : j + 2], 16) / 255 for j in (0, 2, 4)
        )
        obj.ViewObject.DisplayMode = "Shaded"
        obj.ViewObject.Deviation = 0.1
        records.append((name, i, shape, color, printed))

    add(0, "HeadDeck", upper(), NAVY, True)
    add(0, "MotorDeck", lower(), NAVY, True)
    for j, x in enumerate((-104, 104)):
        add(0, "Splice" + str(j), strap(x), TEAL, True)
        for k, y in enumerate((-101, -78, -48, -25)):
            add(
                0,
                f"Bolt{j}{k}",
                join([disk(1.68, -7, 12, x, y), disk(3.6, 5, 3, x, y)]),
                STEEL,
            )
    add(
        1, "EscapePinion", gear(16, 3, 12, -42).cut(hole(0, 0, f.BEARING)), BRONZE, True
    )
    add(5, "Transfer", spoked(m.FAST, 3, 180 / m.FAST, 8, 10, f.BEARING), TEAL, True)
    add(
        5,
        "TransferPinion",
        gear(16, 13, 8, 180 / 16).cut(hole(0, 0, f.BEARING)),
        BRONZE,
        True,
    )
    add(6, "DriveGear", slow(), GOLD, True)
    add(7, "WindingHub", arbor(), TEAL, True)
    add(7, "LiftRing", pierced(ring(20, 12, 58, 2)), TEAL, True)
    add(7, "Winder", crank(), BRONZE, True)
    add(8, "Mainspring", mainspring(), RED, True)
    add(
        9,
        "Bank",
        box(m.POST, 0, 12, 20, 58, 11).cut(
            [disk(1.75, 57, 14, m.POST, y) for y in (-5, 5)]
        ),
        TEAL,
        True,
    )
    add(
        10,
        "DrivePin",
        join([disk(1.5, 16, 50, 0, 16), disk(3, 66, 5, 0, 16)]),
        "D7EBED",
    )
    for i, y in enumerate((-5, 5)):
        add(
            9,
            "Clamp" + str(i),
            join([disk(1.34, 39, 30, m.POST, y), disk(2.8, 69, 2.4, m.POST, y)]),
            STEEL,
        )
        x = 13 if i else -13
        add(
            7,
            "Grip" + str(i),
            join([disk(1.34, 41, 25, x, 0), disk(2.8, 66, 2.4, x, 0)]),
            STEEL,
        )
    add(0, "IdlerAxis", disk(1.5, -8, 30, 0, m.MID), STEEL)
    add(0, "IdlerTube", ring(2.2, 3.1, 0, 3, 0, m.MID), BRONZE)
    add(0, "IdlerClip", ring(2.5, 3, 21.4, 0.6, 0, m.MID), NAVY)
    for j, z in enumerate((3, 17)):
        add(5, "IdlerRace" + str(j), ring(5, 3, z, 4), STEEL)
    add(9, "Spindle", disk(2.5, -8, 60), STEEL)
    add(9, "Tube", ring(3.5, 5.1, 0, 13), BRONZE)
    add(9, "Shim", ring(3.5, 5.1, 25, 1), BRONZE)
    add(9, "Clip", ring(3.6, 5, 48.4, 3.6), NAVY)
    for j, z in enumerate((13, 20, 26, 43)):
        add(6 + j // 2, "MainRace" + str(j), ring(8, 5, z, 5), STEEL)
    doc.recompute()
    assert not any("Invalid" in o.State for o in doc.Objects)
    view = Gui.getDocument(doc.Name).activeView()
    view.viewTop()
    view.fitAll()
    doc.saveAs(str(m.HERE / "Reserve-v4.FCStd"))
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
