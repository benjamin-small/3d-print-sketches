"""Check printable meshes, convert to millimetre STL and core 3MF, package both."""

import hashlib
import json
from pathlib import Path
import runpy
import sys
import zipfile
import manifold3d as md
import numpy as np
import trimesh

ROOT = Path(__file__).resolve().parent
OUT = ROOT / "print-files"
write_3mf = runpy.run_path(str(ROOT.parents[1] / "train-track/build_track.py"))[
    "write_3mf"
]


def check(mesh):
    solid = md.Manifold(
        md.Mesh(
            np.asarray(mesh.vertices, dtype=np.float32),
            np.asarray(mesh.faces, dtype=np.uint32),
        )
    )
    if (
        not mesh.is_volume
        or solid.status() != md.Error.NoError
        or len(solid.decompose()) != 1
    ):
        raise ValueError("Expected a single manifold solid")
    if abs(mesh.bounds[0, 2]) > 1e-5 or max(mesh.extents) > 240:
        raise ValueError("Check bed position and printer size")
    floating = (mesh.triangles_center[:, 2] > 0.001) & (mesh.face_normals[:, 2] < -0.71)
    if mesh.area_faces[floating].sum() > 0.02:
        raise ValueError("Steeper than 45 degrees from vertical")
    return float(mesh.area_faces[mesh.triangles_center[:, 2] < 0.001].sum())


def export(path):
    OUT.mkdir(exist_ok=True)
    report = dict(revision=2, unit="mm", physical_print_tested=False, parts={})
    for obj in json.loads(path.read_text())["meshes"]:
        if not obj["printed"]:
            continue
        name = obj["name"]
        m = trimesh.Trimesh(obj["verts"], obj["faces"])
        if name == "Sheave":
            m.apply_transform(
                trimesh.transformations.rotation_matrix(-np.pi / 2, [0, 1, 0])
            )
        m.apply_translation(-m.bounds[0])
        if abs(m.volume / obj["volume"] - 1) > 0.002:
            raise ValueError(name + " CAD to mesh volume deviation")
        contact = check(m)
        stl = OUT / (name + ".stl")
        m.export(stl)
        write_3mf(m, OUT / (name + ".3mf"), name)
        check(trimesh.load_mesh(stl))
        report["parts"][name] = dict(
            size_mm=m.extents.round(3).tolist(),
            bed_mm2=round(contact, 1),
            volume_mm3=round(m.volume, 2),
            faces=len(m.faces),
            stl_sha256=hashlib.sha256(stl.read_bytes()).hexdigest(),
        )
        print(name, m.extents.round(2), round(contact, 2))
    (ROOT / "verification.json").write_text(json.dumps(report, indent=2) + "\n")


def pack():
    path = ROOT / "bench-v2-print-pack.zip"
    with zipfile.ZipFile(path, "w", zipfile.ZIP_DEFLATED) as archive:
        for item in sorted(OUT.iterdir()):
            if item.suffix in (".stl", ".3mf"):
                archive.write(item, item.name)
        for name in [
            "README.md",
            "verification.json",
            "simulation.json",
            "slicing.json",
            "preview.png",
            "fit-guide.svg",
            "intersections.json",
        ]:
            archive.write(ROOT / name, name)
        archive.write(ROOT.parents[1] / "LICENSE", "LICENSE")
    (ROOT / "bench-print-pack.zip").write_bytes(path.read_bytes())


if __name__ == "__main__":
    if sys.argv[1:] == ["--pack"]:
        pack()
    else:
        export(Path(sys.argv[1]))
