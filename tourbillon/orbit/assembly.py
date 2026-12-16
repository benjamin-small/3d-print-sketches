"""Build the rotating Orbit from shared escapement solids in FreeCAD."""

import FreeCAD as App
import Part
import FreeCADGui as Gui
import os, sys, tempfile
import motor as m
from motor import f, polar
import cad
from cad import (
    V,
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


def gear(n, z, h, phase, module=m.MODULE):
    path = [V(x, y, z) for x, y in profile(n, phase, module)]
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
    return p.cut([hole(*polar(16, 90 + i * 40), 4.55) for i in range(9)])


def upper():
    items = [box(0, 23, 171, 174, -8, 8), box(0, -37, 234, 54, -8, 8), disk(15, 0, 1)]
    for x, y in m.STUDS:
        items.append(disk(8, 0, 15, x, y))
    p = join(items).cut(hole(0, 0, 22.12))
    return p.cut(
        [hole(x, y, 3.4) for x, y in m.STUDS]
        + [hole(s * 104, y, 3.4) for s in [-1, 1] for y in [-48, -25]]
    )


def carrier():
    # Local origin is the rotating pivot at the carrier top.
    parts = [
        box(0, -26, 28, 108, -12, 12),
        box(0, 0, 168, 18, -12, 12),
        disk(7, 0, 20, 0, -12),
        disk(6, 0, 22, 0, 18),
        box(f.POST, 18, 11, 20, 0, 57),
        box(66.5, 14, 11, 30, -12, 12),
    ]
    for side in (-1, 1):
        x, y = f.stop(side)
        parts += [
            disk(3, 0, 38, x, y - 72),
            beam(side * 80, 0, 15, -12, 12),
            beam(x, y - 72, 14, -12, 12),
            disk(7, -12, 12, x, y - 72),
            box(side * 80, 0, 12, 17, -12, 79),
        ]
    p = join(parts).cut(disk(4.05, -14, 16)).cut(disk(5.06, -14, 16, 0, -72))
    for y in [-12, 18]:
        p = p.cut(hole(0, y, 3.1))
    for side in (-1, 1):
        p = p.cut(disk(1.35, 46, 13, f.POST, 18 + side * 5))
        p = p.cut(disk(1.35, 55, 14, 80 * side, 0))
    return p


def crown():
    p = ring(85, 150, 0, 5).cut([hole(80 * s, 0, 3.5) for s in [-1, 1]])
    # A visual index at the planet end follows the actual cage.
    p = join([p, box(0, -88, 10, 16, 0, 5), disk(5, 0, 5, 0, -96)])
    p = p.cut(hole(0, -96, 4))
    p.translate(V(0, 0, 67))
    return p


def sun():
    return (
        gear(104, 15, 7, 180 / 104, m.SUN_MODULE)
        .cut(hole(0, 0, 22.12))
        .cut([hole(x, y, 4.4) for x, y in m.STUDS])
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
                beam(s * 75, -73, 19, -8, 8).translated(V(0, m.Y, 0)),
                disk(12, -8, 8, s * 75, m.Y - 73),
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
        [disk(1.75, 45, 62, x, 0) for x in [-13, 13]] + [disk(2.2, 45, 65, 0, 16)]
    )


def arbor():
    p = ring(20, 16.12, 26, 22).cut(hole(0, 16, 4.4))
    return p.cut([disk(1.35, 36, 13, x, 0) for x in [-13, 13]])


def crank():
    arm = beam(*polar(110, -10), 9, 86, 6)
    return pierced(
        join(
            [
                disk(20, 86, 6),
                arm,
                disk(4.5, 86, 6, *polar(110, -10)),
                box(0, -2, 13, 22, 92, 18),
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
    ).cut(disk(6, 45, 48))
    return pierced(p).cut([disk(1.75, 45, 60, m.POST, y) for y in [-5, 5]])


def build(tmp):
    cad.Gui = Gui
    cad.ROOT = tmp
    records = cad.build()
    doc = App.ActiveDocument
    doc.Label = "Orbit 05"
    for obj in records[:]:
        if obj[0].startswith(
            (
                "Sheave",
                "CrossPin",
                "GuideBearing",
                "EndShim",
                "Barrel",
                "Bed",
                "Shaft1",
                "Thrust1",
                "Keeper1",
                "Bearing1",
                "EscapeWheel",
            )
        ):
            doc.removeObject(obj[0])
            records.remove(obj)
    groups = {0: doc.Frame, 1: doc.Escape}
    orbit = doc.addObject("App::Part", "Orbit")
    groups[11] = orbit
    doc.Controls.addProperty("App::PropertyAngle", "CageAngle", "Pose")
    orbit.setExpression(
        "Placement",
        "placement(vector(0 mm; 0 mm; 41 mm); rotation(vector(0; 0; 1); Controls.CageAngle))",
    )
    for i, g in enumerate([doc.Escape, doc.Fork, doc.Oscillator, doc.Flexure], 1):
        orbit.addObject(g)
        g.setExpression(
            "Placement",
            f"placement(vector(0 mm; {[-72, -12, 18, 18][i - 1]} mm; {i} * Controls.Lift); rotation(vector(0; 0; 1); Controls.{g.Name}Angle))",
        )
    for j, (name, i, part, color, pr) in enumerate(records):
        if i == 0:
            obj = doc.getObject(name)
            doc.Frame.removeObject(obj)
            orbit.addObject(obj)
            part = part.translated(V(0, -72, 0))
            obj.Shape = part
            records[j] = (name, 11, part, color, pr)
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
    add(0, "Sun", sun(), BRONZE, True)
    for k, (x, y) in enumerate(m.STUDS):
        add(
            0,
            "SunBolt" + str(k),
            join([disk(1.68, 6, 16, x, y), disk(3.6, 22, 3, x, y)]),
            STEEL,
        )
    add(11, "Carrier", carrier(), TEAL, True)
    add(11, "Crown", crown(), GOLD, True)
    for k, x in enumerate([-80, 80]):
        add(
            11,
            "CrownBolt" + str(k),
            join([disk(1.34, 60, 12, x, 0), disk(2.8, 72, 2.4, x, 0)]),
            STEEL,
        )
    add(11, "CageShaft", disk(4, -48, 48), STEEL)
    for j, z in enumerate([-6, 15]):
        add(0, "CageRace" + str(j), ring(11, 8, z, 7), STEEL)
    for j, (z, h) in enumerate([(1, 2), (10, 5), (22, 7)]):
        add(
            11,
            "CageSpacer" + str(j),
            disk(5.7, z - 41, h).cut(disk(4.05, z - 42, h + 2)),
            BRONZE,
        )
    add(11, "CageInput", gear(24, -38, 7, 0).cut(disk(4.05, -39, 10)), GOLD, True)
    for j, z in enumerate([-12, -4]):
        add(
            11,
            "PlanetRace" + str(j),
            disk(5, z, 4, 0, -72).cut(disk(1.5, z - 1, 6, 0, -72)),
            STEEL,
        )
    add(
        1,
        "Planet",
        gear(16, -26, 7, -42, m.SUN_MODULE).cut(disk(1.55, -27, 10)),
        GOLD,
        True,
    )
    add(1, "PlanetAxle", disk(1.5, -26, 47), STEEL)
    add(1, "UnderTube", disk(2.2, -18.6, 6.6).cut(disk(1.55, -19, 8)), BRONZE)
    add(1, "TopTube", ring(2.2, 3.1, 0, 2), BRONZE)
    add(1, "Boss", ring(8, 3.1, 2, 13), BRONZE, True)
    add(
        1,
        "EscapeWheel",
        join([cad.wheel(), disk(7, 15, 6)]).cut(hole(0, 0, 3.1)),
        GOLD,
        True,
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
    add(7, "LiftRing", pierced(disk(20, 84, 2).cut(disk(6, 82, 7))), TEAL, True)
    add(7, "Winder", crank(), BRONZE, True)
    add(8, "Mainspring", mainspring(), RED, True)
    add(
        9,
        "Bank",
        box(m.POST, 0, 12, 20, 84, 11).cut(
            [disk(1.75, 83, 14, m.POST, y) for y in (-5, 5)]
        ),
        TEAL,
        True,
    )
    add(
        10,
        "DrivePin",
        join([disk(2, 17, 75, 0, 16), disk(3.5, 92, 6, 0, 16)]),
        "D7EBED",
    )
    for i, y in enumerate((-5, 5)):
        add(
            9,
            "Clamp" + str(i),
            join([disk(1.34, 40, 55, m.POST, y), disk(2.8, 95, 2.4, m.POST, y)]),
            STEEL,
        )
        x = 13 if i else -13
        add(
            7,
            "Grip" + str(i),
            join([disk(1.34, 42, 50, x, 0), disk(2.8, 92, 2.4, x, 0)]),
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
    doc.saveAs(str(m.HERE / "Orbit-v5.FCStd"))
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
