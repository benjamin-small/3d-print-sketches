"""Optional short prints of the three independent experiments."""

import json
import tempfile
from pathlib import Path

import trimesh

from build import FILES, ROOT, coupon, slice_one, write

if __name__ == "__main__":
    data = json.loads((ROOT / "verification.json").read_text())
    layout = coupon(
        {
            name: trimesh.load_mesh(FILES / (name + ".stl"))
            for name in ["Planet", "Retainer", "Collar"]
        }
    )
    groups = {"Gear-pins": [], "Pivot-stand": [], "Clearances": []}
    for name, part in layout.items():
        key = (
            "Gear-pins"
            if "pin " in name
            else "Clearances"
            if name == "Posts" or "notch" in name
            else "Pivot-stand"
        )
        groups[key].append(part)
    data["subsets"] = {}
    for name, parts in groups.items():
        mesh = trimesh.util.concatenate(parts)
        mesh.apply_translation(-mesh.bounds[0])
        path = ROOT / (name + ".3mf")
        sha = write(mesh, path)
        with tempfile.TemporaryDirectory() as tmp:
            result = slice_one(name, Path(tmp), path)
        print(name, result)
        data["subsets"][name] = dict(
            sha256_3mf=sha, size_mm=mesh.extents.round(3).tolist(), slice=result
        )
    (ROOT / "verification.json").write_text(json.dumps(data, indent=2) + "\n")
