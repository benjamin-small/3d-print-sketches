"""Export bed-oriented parts, pivot trials and local H3C slice evidence."""

import hashlib
import json
import sys
import tempfile
import zipfile
from pathlib import Path

import manifold3d as md
import numpy as np
import trimesh

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT.parent / "orbit"))
sys.path.insert(1, str(ROOT.parent / "bench"))
from check_slice import FILAMENT, MACHINE, PROCESS
from check_slice import check as slice_one
from export import write_3mf

M = md.Manifold
C = md.CrossSection
FILES = ROOT / "print-files"


def solid(mesh):
    obj = M(
        md.Mesh(np.array(mesh.vertices, np.float32), np.array(mesh.faces, np.uint32))
    )
    assert mesh.is_volume and obj.status() == md.Error.NoError
    assert len(obj.decompose()) == 1
    return obj


def validate(mesh):
    solid(mesh)
    assert abs(mesh.bounds[0, 2]) < 1e-4 and all(mesh.extents < [320, 310, 300])
    over = (mesh.triangles_center[:, 2] > 0.001) & (mesh.face_normals[:, 2] < -0.71)
    assert mesh.area_faces[over].sum() < 0.02
    return round(float(mesh.area_faces[mesh.triangles_center[:, 2] < 0.001].sum()), 2)


def cyl(d, h, x=0, y=0, z=0):
    return M.cylinder(h, d / 2, circular_segments=96).translate((x, y, z))


def block(x, y, h, z=0):
    return M.cube((x, y, h)).translate((-x / 2, -y / 2, z))


def coupon(models):
    layout = {}

    def add(name, part, x, y):
        if isinstance(part, M):
            raw = part.to_mesh()
            part = trimesh.Trimesh(raw.vert_properties[:, :3], raw.tri_verts)
        piece = part.copy()
        piece.apply_translation([x, y, 0] - piece.bounds[0])
        validate(piece)
        for other in layout.values():
            assert (
                np.max(
                    np.maximum(
                        piece.bounds[0] - other.bounds[1],
                        other.bounds[0] - piece.bounds[1],
                    )
                )
                >= 3.5
            ), name
        layout[name] = piece

    # Inverted bridge duplicates the carrier's 12 mm bearing land.
    bridge = block(56, 18, 12) - cyl(6.3, 14, z=-1)
    for sign in (-1, 1):
        bridge += block(9, 18, 22, 12).translate((sign * 23.5, 0, 0))
    add("Bridge", bridge, 0, 0)
    add("Planet", models["Planet"], 62, 0)
    add("Collar", models["Collar"], 90, 0)
    add("Retainer", models["Retainer"], 105, 0)
    add("Spare", models["Retainer"], 105, 16)
    hex_hole = M.cylinder(8, 5.35 / np.sqrt(3), circular_segments=6).translate(
        (0, 0, -1)
    )
    add("Pointer", (block(42, 10, 6) + cyl(15, 6)) - hex_hole, 0, 24)
    sizes = [4, 6, 8, 10]
    posts = block(64, 16, 3)
    for i, d in enumerate(sizes):
        posts += cyl(d, 13, i * 15 - 22, 0, 3)
    add("Posts", posts, 0, 45)
    for i, extra in enumerate([0.2, 0.3, 0.4]):
        row = block(64, 16, 9)
        for j, d in enumerate(sizes):
            row -= cyl(d + extra, 11, j * 15 - 22, 0, -1)
        for j in range(i + 1):
            row -= cyl(2.5, 11, -32, (j - i / 2) * 4, -1)
        add(f"{i + 1} notch", row, 0, 66 + 21 * i)
    # Trial shafts for the previously printed gear sectors and center bar.
    for i, d in enumerate([2.8, 2.9, 3.0]):
        for j in range(2):
            pin = cyl(9, 1.6) + cyl(d, 11, 0, 0, 1.6)
            for k in range(i + 1):
                ang = k * 2 * np.pi / (i + 1)
                pin -= cyl(2, 3, 4.5 * np.cos(ang), 4.5 * np.sin(ang), -0.5)
            add(f"{d:.1f} pin {j + 1}", pin, 76 + j * 17, 48 + 16 * i)
    return layout


def write(mesh, path):
    write_3mf(mesh, path, path.stem)
    with zipfile.ZipFile(path) as archive:
        assert set(archive.namelist()) == {
            "_rels/.rels",
            "[Content_Types].xml",
            "3D/3dmodel.model",
        }
    return hashlib.sha256(path.read_bytes()).hexdigest()


def export(data):
    FILES.mkdir(exist_ok=True)
    parts = {}
    models = {}
    for row in data:
        name = row["name"]
        mesh = trimesh.Trimesh(row["verts"], row["faces"])
        if row["flip"]:
            mesh.apply_transform(
                trimesh.transformations.rotation_matrix(np.pi, [1, 0, 0])
            )
        mesh.apply_translation(-mesh.bounds[0])
        assert abs(mesh.volume / row["volume"] - 1) < 0.002, name
        area = validate(mesh)
        models[name] = mesh
        sha = write(mesh, FILES / (name + ".3mf"))
        mesh.export(FILES / (name + ".stl"))
        validate(trimesh.load_mesh(FILES / (name + ".stl")))
        parts[name] = dict(
            size_mm=mesh.extents.round(3).tolist(), contact_mm2=area, sha256_3mf=sha
        )
    layout = coupon(models)
    plate = trimesh.util.concatenate(list(layout.values()))
    sha = write(plate, ROOT / "First-test.3mf")
    plate_info = dict(
        size_mm=plate.extents.round(3).tolist(),
        sha256_3mf=sha,
        positions_mm={n: p.bounds.round(3).tolist() for n, p in layout.items()},
    )
    return parts, plate_info


def slice_all(parts, plate):
    for name, record in [("First-test", plate), *parts.items()]:
        file = (ROOT if name == "First-test" else FILES) / (name + ".3mf")
        # Use the low-density v5 deck profile only on the one-piece deck.
        # Prefix the other names to avoid v5-specific tip and spiral checks.
        profile = "HeadDeck" if name == "Deck" else "F1-" + name
        with tempfile.TemporaryDirectory() as tmp:
            record["slice"] = slice_one(profile, Path(tmp), file)
            print(name, record["slice"], flush=True)


if __name__ == "__main__":
    parts, plate = export(json.loads(Path(sys.argv[1]).read_text()))
    slice_all(parts, plate)
    report = dict(
        revision="F1",
        units="mm",
        physical_print_tested=False,
        machine=MACHINE,
        process=PROCESS,
        filament=FILAMENT,
        parts=parts,
        first_plate=plate,
    )
    (ROOT / "verification.json").write_text(json.dumps(report, indent=2) + "\n")
