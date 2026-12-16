"""Add a fit coupon for the new motor hardware to FreeCAD mesh output."""

import FreeCAD as App
import sys, json
from pathlib import Path
import motor as m
import cad


def extra(path):
    p = cad.box(0, 0, 94, 66, 0, 6).cut(cad.hole(-47, 0, 6))
    for i, x in enumerate((-30, 0, 30)):
        p = p.cut(cad.hole(x, 18, 22.12 + (i - 1) * 0.1)).cut(
            cad.hole(x - 9, -23, 8.1 + (i - 1) * 0.1)
        )
        p = p.cut(cad.hole(x, -5, 16.12 + (i - 1) * 0.1))
        p = p.cut(cad.hole(x, -23, 5.1 + (i - 1) * 0.1))
        p = p.cut(cad.hole(x + 7, -23, [4.30, 4.40, 4.55][i]))
    if len(p.Solids) != 1 or not p.isValid():
        raise ValueError("DriveCoupon")
    v, t = p.tessellate(0.015)
    data = json.loads(path.read_text())
    data["meshes"] = [item for item in data["meshes"] if item["name"] != "DriveCoupon"]
    data["meshes"].append(
        dict(
            name="DriveCoupon",
            rotor=-1,
            color=cad.TEAL,
            printed=True,
            verts=[[round(x, 6) for x in pt] for pt in v],
            faces=t,
            volume=p.Volume,
            polar=0,
        )
    )
    path.write_text(json.dumps(data))


if __name__ == "__main__":
    extra(Path(sys.argv[1]))
