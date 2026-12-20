"""Orbit F1. Native FreeCAD solids in mm, no purchased hardware."""

import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "orbit"))
import json
import math

import assembly as a
from assembly import App, Part, V, beam, box, cad, disk, f, gear, join, m, polar

Z = V(0, 0, 1)
# Nominal diametral running allowance. Change only after testing the plate.
PLAY = 0.30
POWER_H = 16
DRIVE, PINION, FAST, INPUT = 152, 32, 136, 40
N = 12
assert DRIVE + PINION == m.SLOW + m.PINION and FAST + INPUT == m.FAST + m.INPUT


def bore(d, x=0, y=0):
    return disk(d / 2, -100, 300, x, y)


def hexagon(flat, z, h):
    points = [V(*polar(flat / math.sqrt(3), i * 60), z) for i in range(6)]
    return Part.Face(Part.makePolygon(points + points[:1])).extrude(V(0, 0, h))


def deck():
    # One continuous truss fixes all three shaft centers on a single bed.
    p = [
        box(0, -91, 28, 294, -8, 8),
        box(0, m.Y, 238, 26, -8, 8),
        box(0, 0, 126, 24, -8, 8),
        box(0, m.MID, 132, 16, -8, 8),
    ]
    for s in (-1, 1):
        p.extend(
            [
                box(55 * s, m.Y / 2, 16, -m.Y, -8, 8),
                beam(s * 55, m.MID, 13, -8, 8),
                beam(s * 90, m.Y - m.MID, 15, -8, 8).translated(V(0, m.MID, 0)),
            ]
        )
    for x, y in m.STUDS:
        p.extend([disk(7, 0, 15, x, y), disk(2.5, 15, 6, x, y)])
    for y, d, h, seat in [(0, 8, 39, 3), (m.MID, 8, 20, 3), (m.Y, 10, 63, 13)]:
        p.extend([disk(d / 2 + 1.4, 0, seat, 0, y), disk(d / 2, seat, h - seat, 0, y)])
    p.append(box(m.POST, m.Y, 12, 20, 0, 48))
    for s in (-1, 1):
        p.append(disk(2.5, 48, 15, m.POST, m.Y + 5 * s))
    return join(p)


def center():
    body = join([gear(INPUT, 3, 7, 0), disk(7.4, 10, 19), hexagon(12, 29, 11)])
    return body.cut(bore(8 + PLAY))


def sun():
    body = gear(m.SUN, 15, 7, 180 / m.SUN, m.SUN_MODULE).cut(bore(15.6))
    return body.cut([bore(5.3, x, y) for x, y in m.STUDS])


def train():
    transfer = join(
        [
            a.spoked(FAST, 3, 180 / FAST, 20.6, 10, 8 + PLAY),
            gear(PINION, 13, 8, 180 / PINION).cut(bore(8 + PLAY)),
        ]
    )
    drive = a.spoked(DRIVE, 13, 0, 21, 12, 10 + PLAY)
    return transfer, drive.cut(
        [bore(6.6, *polar(16, 90 + i * 360 / N)) for i in range(N)]
    )


def spring():
    # Preserve v5 root paths. Fill original bolt and pin holes before recutting.
    body = a.mainspring().common(box(0, 0, 260, 200, 48, POWER_H))
    body = join(
        [body, disk(19.8, 48, POWER_H), box(m.POST, 0, 11.8, 19.8, 48, POWER_H)]
    )
    return body.cut(
        [bore(10 + PLAY)]
        + [bore(6.6, 0, s * 16) for s in (-1, 1)]
        + [bore(5.3, m.POST, s * 5) for s in (-1, 1)]
    )


def clutch():
    # Print upside down. The bridge is both handle and lift-out dog clutch.
    return join(
        [box(0, 0, 10, 42, 64, 9)] + [disk(3, 17, 47, 0, s * 16) for s in (-1, 1)]
    )


def carrier():
    # Narrow both post necks. The original posts hit the wider central
    # hex socket and the tips of the lever at the new bearing heights.
    body = a.carrier().cut([disk(7.1, 0, 21, 0, -12), disk(6.1, 0, 23, 0, 18)])
    p = [body, disk(6, -12, 12, 0, -72)]
    for y, r, top, seat in [(-12, 5.4, 38, 30), (18, 3.3, 56, 42)]:
        p.extend(
            [
                disk(r, -12, seat - 1 + 12, 0, y),
                disk(3.1, seat - 1, 1, 0, y),
                disk(2, seat, top - seat, 0, y),
            ]
        )
    for s in (-1, 1):
        p.extend([disk(1.58, 45, 15, f.POST, 18 + 5 * s), disk(1.6, 55, 16, 80 * s, 0)])
    return join(p).cut(hexagon(12.3, -13, 14)).cut(bore(6 + PLAY, 0, -72))


def planet():
    # Bearing land, C-clip groove and self-supporting ramp to the upper key.
    return join(
        [
            gear(m.PLANET, -26, 7, -42, m.SUN_MODULE),
            disk(3, -19, 18.6),
            disk(2.4, -0.4, 1.85),
            Part.makeCone(2.4, 3, 0.9, V(0, 0, 1.45)),
            disk(3, 2.35, 0.65),
            hexagon(5.1, 3, 17.6),
        ]
    )


def clip():
    return disk(5.3, 0, 1.6).cut(bore(5.0)).cut(box(3, 0, 6, 4.4, -1, 4))


def escape():
    p = [cad.wheel(), disk(7, 15, 6)]
    for i in range(f.N):
        p.extend([disk(2.4, 15, 6, *f.pin(i)), disk(2, 21, 6, *f.pin(i))])
    return join(p).cut(hexagon(5.35, 14, 8))


def fork():
    p = [cad.lever(), disk(6, 30, 8)]
    for s in (-1, 1):
        p.extend([disk(2.4, 30, 8, *f.pallet(s)), disk(2, 22, 8, *f.pallet(s))])
    return join(p).cut(bore(4 + PLAY))


def balance():
    p = [cad.wheel(True), disk(14, 42, 15)]
    for s in (-1, 1):
        p.append(disk(1.58, 57, 3, s * 10, 0))
    return (
        join(p)
        .cut(bore(4 + PLAY))
        .cut(bore(4.2, 0, -f.ROLLER))
        .cut(disk(3.25, 55, 4, 0, -f.ROLLER))
    )


def parts():
    # Local coordinates, assembled origin, rotation, flip for the print bed.
    transfer, drive = train()
    B, G, T, R, W = "203C50", "F6B745", "169182", "DF583B", "B7D5D3"

    def item(name, p, color, y=0, z=0, angle=0, flip=False, x=0):
        return name, p, color, (x, y, z), angle, flip

    yield item("Deck", deck(), B)
    yield item("CageInput", center(), G)
    yield item("Sun", sun(), W)
    yield item("Transfer", transfer, T, m.MID)
    yield item("Drive", drive, G, m.Y)
    yield item("Sleeve", disk(7, 25, 23).cut(bore(10 + PLAY)), T, m.Y)
    yield item("PowerSpring", spring(), R, m.Y)
    yield item("Clutch", clutch(), W, m.Y, flip=True)
    yield item("Carrier", carrier(), T, z=41)
    yield item("Planet", planet(), G, -72, 41, 42)
    # The conical shoulder reaches radius 2.5 at the top of the retainer.
    yield item("Retainer", clip(), R, -72, 41)
    yield item("Collar", disk(4.6, 1.6, 13.4).cut(bore(6.3)), W, -72, 41)
    yield item("Escape", escape(), G, -72, 41, 42)
    yield item("Lever", fork(), R, -12, 41, flip=True)
    yield item("Balance", balance(), T, 18, 41)
    yield item(
        "Impulse",
        join([disk(2, 34, 21), disk(3, 55, 1.6)]),
        G,
        18 - f.ROLLER,
        41,
        flip=True,
    )
    yield item("TimingSpring", cad.spring(), R, 18, 41)
    yield item("Crown", a.crown(), G, z=41)


def build():
    doc = App.newDocument("OrbitF1")
    data = []
    for name, p, color, xyz, angle, flip in parts():
        if len(p.Solids) != 1 or not p.isValid():
            raise ValueError(name)
        print(name, flush=True)
        p = p.Solids[0]
        v, t = p.tessellate(0.015)
        data.append(
            dict(
                name=name,
                color=color,
                xyz=xyz,
                angle=angle,
                flip=flip,
                volume=p.Volume,
                verts=[[round(k, 6) for k in pt] for pt in v],
                faces=t,
            )
        )
        feature = doc.addObject("Part::Feature", name)
        feature.Shape = p
        feature.Placement = App.Placement(V(*xyz), App.Rotation(Z, angle)).multiply(
            feature.Placement
        )
        feature.addProperty("App::PropertyString", "Finish", "Print")
        feature.Finish = color
    doc.recompute()
    doc.saveAs(str(HERE / "Orbit-F1.FCStd"))
    Path(sys.argv[1]).write_text(json.dumps(data))


if __name__ == "__main__":
    build()
