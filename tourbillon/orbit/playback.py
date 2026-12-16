"""Attach solved centerline frames to the actual FreeCAD spring surface."""

import json, sys
from pathlib import Path
import numpy as np
import motor as m
from elastic import solve, self_weight, E
import deform
import manifold3d as md
import trimesh


def prepare(src, dest):
    # Reduce only the display mesh. Leave CAD, inertia and print data intact.
    source = json.loads(src.read_text())
    for o in source["meshes"]:
        if o["name"] in ("Mainspring", "Spring"):
            geom = trimesh.Trimesh(o["verts"], o["faces"])
            body = md.Manifold(
                md.Mesh(
                    np.asarray(geom.vertices, dtype=np.float32),
                    np.asarray(geom.faces, dtype=np.uint32),
                )
            ).simplify(0.012)
            assert (
                body.status() == md.Error.NoError
                and abs(body.volume() / o["volume"] - 1) < 0.003
            )
            mesh = body.to_mesh()
            o["verts"] = mesh.vert_properties.tolist()
            o["faces"] = mesh.tri_verts.tolist()
    dest.write_text(json.dumps(source))
    deform.prepare(dest, dest)
    cad = json.loads(dest.read_text())
    cad["axes"] = [-72, -12, 18, 18, m.MID] + [m.Y] * 5 + [0]
    pts = np.array(
        next(o for o in cad["meshes"] if o["name"] == "Mainspring")["verts"]
    )[:, :2]
    ref = solve(0)[0]
    # Closest cross-section. Use rigid frames at the two machined seats.
    nearest = []
    for xy in np.array_split(pts, 350):
        k = ((xy[:, None] - ref) ** 2).sum(2).argmin(1)
        k[np.linalg.norm(xy, axis=1) < 25] = 0
        k[xy[:, 0] > 65.9] = len(ref) - 1
        nearest.extend(k.tolist())
    frames = []
    for angle in range(0, 341, 5):
        xy, rot, _, _ = solve(angle)
        frames.append(
            np.column_stack([xy, np.cos(rot), np.sin(rot), -abs(self_weight(xy, E))])
            .round(6)
            .tolist()
        )
    cad["bench"].update(
        frames=frames,
        section=nearest,
        y=m.Y,
        table=json.loads((m.HERE / "simulation.json").read_text())["main"][
            "deg_mNm_mJ"
        ],
    )
    dest.write_text(json.dumps(cad, separators=(",", ":")))
    data = np.load(m.HERE / "trace.npz")
    # Frames are cage angle, relative escape, lever, balance and remaining wind.
    # Store interleaved floats to keep the stand-alone browser file small.
    import base64

    payload = dict(
        fps=int(data["fps"]),
        hits=data["hits"].round(5).tolist(),
        trace=base64.b64encode(data["angles"].astype("<f4").tobytes()).decode("ascii"),
    )
    (dest.parent / "motion.json").write_text(json.dumps(payload, separators=(",", ":")))


if __name__ == "__main__":
    prepare(Path(sys.argv[1]), Path(sys.argv[2]))
