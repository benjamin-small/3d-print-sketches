"""Attach the curved beam's mode shape to the native spring vertices."""

import sys
import json
from pathlib import Path
import numpy as np
import fit as f
from flexure import compliance, self_weight, E


def prepare(src, dest):
    cad = json.loads(src.read_text())
    cad["meshes"] = [m for m in cad["meshes"] if m["rotor"] >= 0]
    beam = next(m for m in cad["meshes"] if m["name"] == "Spring")
    pts = np.array(beam["verts"])[:, :2]
    _, path, motion = compliance()
    # Project each point to its nearest section, including the local rotation
    # of the ribbon edges. Clamped faces follow their screw groups exactly.
    arm = np.gradient(motion, axis=0)
    tang = np.gradient(path, axis=0)
    phi = (arm * tang[:, ::-1] * [-1, 1]).sum(1) / (tang**2).sum(1)
    sag = -np.abs(self_weight(path, E))
    z = []
    shifts = []
    for chunk in np.array_split(pts, 100):
        nearest = ((chunk[:, None] - path) ** 2).sum(2).argmin(1)
        offset = chunk - path[nearest]
        move = motion[nearest] + offset[:, ::-1] * [-1, 1] * phi[nearest, None]
        norm = np.linalg.norm(chunk, axis=1)
        move[norm < 17] = chunk[norm < 17, ::-1] * [-1, 1]
        move[chunk[:, 0] > 42] = 0
        dz = sag[nearest]
        dz[(norm < 17) | (chunk[:, 0] > 42)] = 0
        z.extend(dz.tolist())
        shifts.extend(move.round(4).tolist())
    for v, dz in zip(beam["verts"], z):
        v[2] = round(v[2] + dz, 5)
    cad["bench"] = dict(
        mode=shifts,
        px=f.PX,
        py=f.PY,
        pz=f.PZ,
        r=f.DRUM + f.CORD / 2,
        guide=f.SHEAVE + f.CORD / 2,
        start=f.INITIAL[0],
    )
    dest.write_text(json.dumps(cad, separators=(",", ":")))


if __name__ == "__main__":
    prepare(Path(sys.argv[1]), Path(sys.argv[2]))
