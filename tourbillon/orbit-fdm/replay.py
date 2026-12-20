"""Re-use the v5 ribbon deformation and pack the recorded F1 motion."""

import json
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT.parent / "orbit"))
import playback


def prepare(work):
    view = work / "view"
    view.mkdir(exist_ok=True)
    groups = [
        ["Deck", "Sun"],
        ["Escape", "Planet", "Retainer", "Collar"],
        ["Lever"],
        ["Balance", "Impulse"],
        ["TimingSpring"],
        ["Transfer"],
        ["Drive", "Sleeve"],
        [],
        ["PowerSpring"],
        [],
        ["Clutch"],
        ["Carrier", "Crown", "CageInput"],
    ]
    ids = {k: i for i, names in enumerate(groups) for k in names}
    meshes = json.loads((work / "parts.json").read_text())
    for p in meshes:
        name = p["name"]
        p["rotor"] = ids[name]
        p["name"] = {"TimingSpring": "Spring", "PowerSpring": "Mainspring"}.get(
            name, name
        )
        if name == "Impulse":
            for v in p["verts"]:
                v[1] -= 9
        if name == "CageInput":
            for v in p["verts"]:
                v[2] -= 41
    source = work / "motion-cad.json"
    source.write_text(json.dumps(dict(meshes=meshes)))
    playback.m.H = 16
    playback.m.HERE = ROOT
    playback.prepare(source, view / "meshes.json")
    for item in [
        ROOT / "viewer/viewer.js",
        ROOT / "viewer/template.html",
        ROOT.parent / "orbit/viewer/drive.js",
        ROOT.parent / "viewer/bundle.cjs",
    ]:
        shutil.copy(item, view / item.name)


if __name__ == "__main__":
    prepare(Path(sys.argv[1]).resolve())
