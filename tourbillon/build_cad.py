"""Build in FreeCAD's Python environment. See README for the Mac invocation."""
import FreeCAD as App
import Part

import json
import math
import os
from pathlib import Path
import sys

import layout as L

ROOT = Path(__file__).resolve().parent
V = App.Vector
Z = V(0, 0, 1)
BRASS = 'DA963B'
GOLD = 'F3CB73'
STEEL = '98ACBE'
RED = 'E54D30'
BLUE = '137D8A'
INK = '20374B'


def disc(r, z, h, x=0, y=0):
    return Part.makeCylinder(r, h, V(x, y, z))


def bar(x, y, w, length, z, h):
    return Part.makeBox(w, length, h, V(x-w/2, y-length/2, z))


def spoke(x, y, width, z, h):
    length = math.hypot(x, y)
    s = bar(0, length/2, width, length, z, h)
    s.rotate(V(), Z, math.degrees(math.atan2(-x, y)))
    return s


def rim(radius, width, count, z, h):
    ring = disc(radius, z, h).cut(disc(radius-width, z-1, h+2))
    pieces = [disc(3.6, z, h)]
    for i in range(count):
        a = i*2*math.pi/count
        r = radius-width/2
        pieces.append(spoke(r*math.sin(a), -r*math.cos(a), 2.8, z, h))
    return ring.fuse(pieces).removeSplitter()


def build():
    doc = App.newDocument('Escapement')
    settings = doc.addObject('App::VarSet', 'Controls')
    settings.Label = '00   Motion and fits'
    groups = []
    solids = []

    def variable(name, value, kind='Length'):
        settings.addProperty('App::Property'+kind, name, 'Motion' if kind == 'Angle' or name == 'Lift' else 'Fits')
        setattr(settings, name, value)

    for name, value in zip(('WheelAngle', 'LeverAngle', 'BalanceAngle'), L.START):
        variable(name, value, 'Angle')
    variable('Lift', 0)
    variable('BoreRadius', L.BORE_R)
    variable('PinRadius', L.PIN_R)
    variable('PalletRadius', L.PALLET_R)
    variable('RollerRadius', L.ROLLER_R)
    for i, name in enumerate(('Frame', 'Wheel', 'Lever', 'Balance')):
        group = doc.addObject('App::Part', name)
        group.Label = ('01   Test stand', '02   Escape wheel', '03   Pallet lever', '04   Balance')[i]
        groups.append(group)
        if i:
            group.setExpression('Placement',
                f'placement(vector(0 mm; {L.AXES[i-1]} mm; {i} * Controls.Lift); '
                f'rotation(vector(0; 0; 1); Controls.{name}Angle))')

    def add(index, name, color, shape=None, cylinder=None, bore=None):
        if cylinder:
            x, y, z, h, radius = cylinder
            obj = doc.addObject('Part::Cylinder', name)
            obj.Placement = App.Placement(V(x, y, z), App.Rotation())
            obj.Height = h
            if isinstance(radius, str):
                obj.setExpression('Radius', 'Controls.'+radius)
            else:
                obj.Radius = radius
        else:
            obj = doc.addObject('Part::Feature', name+'Blank' if bore else name)
            obj.Shape = shape
        groups[index].addObject(obj)
        if bore:
            z, h = bore
            cutter = doc.addObject('Part::Cylinder', name+'Bore')
            groups[index].addObject(cutter)
            cutter.Placement = App.Placement(V(0, 0, z-1), App.Rotation())
            cutter.Height = h+2
            cutter.setExpression('Radius', 'Controls.BoreRadius')
            cut = doc.addObject('Part::Cut', name)
            groups[index].addObject(cut)
            cut.Base, cut.Tool = obj, cutter
            obj.Visibility = cutter.Visibility = False
            obj = cut
        obj.ViewObject.ShapeColor = tuple(int(color[j:j+2], 16)/255 for j in (0, 2, 4))
        obj.ViewObject.DisplayMode = 'Shaded'
        obj.ViewObject.Deviation = .15
        solids.append((obj, index, color))

    plate = bar(0, L.BALANCE_Y/2, 72, L.BALANCE_Y, -4, 4).fuse(
        [disc(36, -4, 4, 0, y) for y in (0, L.BALANCE_Y)]).removeSplitter()
    for y in (0, L.BALANCE_Y):
        for x in (-30, 30):
            plate = plate.cut(disc(1.8, -5, 6, x, y))
    add(0, 'Plinth', INK, plate)
    for y, top, seat in zip(L.AXES, (5.5, 13, 18.4), (2, 10, 14)):
        add(0, 'Arbor', STEEL, cylinder=(0, y, 0, top, L.SHAFT_R))
        # A full-length sleeve here would foul the tips of the fork.
        low = 13 if y == L.BALANCE_Y else 0
        spacer = disc(3, low, seat-low, 0, y).cut(disc(L.SHAFT_R, -1, seat+2, 0, y))
        add(0, 'Shoulder', BLUE, spacer)
    for side in (-1, 1):
        add(0, 'Bank', STEEL, cylinder=(*L.stop(side), 0, 12.6, L.STOP_R))
    add(1, 'EscapeRim', BRASS, rim(24.5, 5, 5, 2, 3), bore=(2, 3))
    for i, (x, y) in enumerate(L.pins()):
        add(1, f'Pin{i:02}', STEEL, cylinder=(x, y, 5, 4, 'PinRadius'))

    z, h = 10, 2.5
    root = L.FORK_Y - L.FORK_LENGTH/2
    arms = [bar(0, root/2, L.ARM_WIDTH, root, z, h),
            bar(0, root-.8, 2*L.FORK_X+L.FORK_WIDTH, 1.6, z, h)]
    for side in (-1, 1):
        x, y = L.pallet(side)
        arms.extend([spoke(x, y, L.ARM_WIDTH, z, h), disc(2.1, z, h, x, y),
                     bar(side*L.FORK_X, L.FORK_Y, L.FORK_WIDTH, L.FORK_LENGTH, z, h)])
        add(2, 'Entry' if side == 1 else 'Exit', RED, cylinder=(x, y, 5.6, 4.4, 'PalletRadius'))
    add(2, 'Fork', GOLD, disc(3.6, z, h).fuse(arms).removeSplitter(), bore=(z, h))
    add(3, 'BalanceRim', BLUE, rim(L.BALANCE_R, 3.4, 3, 14, 4), bore=(14, 4))
    add(3, 'ImpulsePin', RED, cylinder=(0, -L.ROLLER_OFFSET, 9.7, 4.3, 'RollerRadius'))
    add(3, 'Index', RED, bar(0, -28.3, 2, 3.2, 18, .35))
    doc.recompute()
    for obj in doc.Objects:
        if 'Invalid' in obj.State:
            raise RuntimeError(f'{obj.Name}: {obj.State}')
    for obj, _, _ in solids:
        if len(obj.Shape.Solids) != 1 or not obj.Shape.isValid() or obj.Shape.Volume <= 0:
            raise RuntimeError(obj.Name)
    return doc, solids


def main():
    Gui.showMainWindow()
    Gui.getMainWindow().hide()
    doc, solids = build()
    view = Gui.getDocument(doc.Name).activeView()
    if view:
        view.viewTop()
        view.fitAll()
    doc.saveAs(str(ROOT/'Escapement.FCStd'))
    print('Saved', len(solids), 'valid solids', flush=True)
    # Optional triangulation for a review viewer, in each rotor's local frame.
    if len(sys.argv) == 2:
        meshes = []
        for obj, index, color in solids:
            verts, faces = obj.Shape.tessellate(.035)
            meshes.append(dict(name=obj.Name, rotor=index, color=color,
                               verts=[[round(x, 5) for x in v] for v in verts], faces=faces))
        with open(sys.argv[1], "w") as stream:
            json.dump(dict(axes=L.AXES, meshes=meshes), stream)
    App.closeDocument(doc.Name)


if __name__ == '__main__':
    # This standalone process embeds the FreeCAD GUI for native view properties.
    # This CLI owns the process. Avoid Qt and Coin teardown during finalization.
    if App.GuiUp:
        raise RuntimeError('Run from the shell with FreeCAD’s Python, outside the GUI.')
    import FreeCADGui as Gui
    try:
        main()
    except Exception:
        import traceback
        traceback.print_exc()
        os._exit(1)
    os._exit(0)
