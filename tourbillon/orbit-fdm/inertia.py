"""Squared polar radii in mm² about the relevant axes."""

import json
import sys
from pathlib import Path

import trimesh

parts = Path(sys.argv[1])
table = {}
for p in json.loads(parts.read_text()):
    mesh = trimesh.Trimesh(p["verts"], p["faces"])
    if p["name"] == "Impulse":
        mesh.apply_translation([0, -9, 0])
    table[p["name"]] = float(
        mesh.moment_inertia[2, 2] / mesh.volume + sum(mesh.center_mass[:2] ** 2)
    )
(parts.parent / "inertias.json").write_text(json.dumps(table))
