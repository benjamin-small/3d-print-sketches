"""Sweater LED holder v2. All geometry in mm. Run from this directory."""
import hashlib
import json
from pathlib import Path
import xml.etree.ElementTree as ET
from zipfile import ZipFile, ZIP_DEFLATED

import manifold3d as md
import numpy as np
import trimesh

ROOT = Path(__file__).resolve().parent
REVISION = 2
L, W = 62, 34
X = (13, 36)
Y = 13
CELL = 3.2
FLOOR = 2
MASK = 0.6
SLACK = 0.2
HEIGHT = round(FLOOR + 2 * MASK + CELL + SLACK, 3)
LID = 2
WELL_R, MASK_R, WINDOW_R = 10.4, 10.05, 5
GROOVE = 0.4
SCREWS = [(3.2, 3.2), (24.5, 3.2), (58.8, 3.2),
          (3.2, 30.8), (24.5, 21.5), (58.8, 30.8)]
PILOT, CLEARANCE = 1.65, 2.4
# Rotate the long axis along the case end. Allow either short-axis orientation.
SWITCH_Y, SWITCH_W, SWITCH_D, SWITCH_H = 13, 9, 4.2, 4.2
SLOT, PIN_WINDOW, BACK_STOP = 6, 6.8, 0.8
SWITCH_X = L - 1 - SWITCH_D
TOP = HEIGHT + 1


def box(x0, y0, x1, y1, z0, z1=TOP):
    return md.Manifold.cube((x1-x0, y1-y0, z1-z0)).translate((x0, y0, z0))


def disk(x, y, r, z0, z1=TOP):
    return md.Manifold.cylinder(z1-z0, r, circular_segments=96).translate((x, y, z0))


def blank(height):
    r = 4
    core = md.CrossSection.square((L-2*r, W-2*r)).translate((r, r))
    return core.offset(r, md.JoinType.Round, circular_segments=64).extrude(height)


def base():
    part = blank(HEIGHT)
    for x, y in SCREWS:
        part -= disk(x, y, PILOT/2, HEIGHT-5)
    for x in X:
        part -= disk(x, Y, WELL_R, FLOOR)
        # Flat tin fingers extend into the wiring trough, clear of the rims.
        part -= box(x-2, 9, x+2, 30.5, FLOOR-GROOVE)
        # Symbols in the well floor indicate the face to leave visible.
        part -= box(x-8, Y-.5, x-3, Y+.5, FLOOR-.4)
        if x == X[0]:
            part -= box(x-6, Y-2.5, x-5, Y+2.5, FLOOR-.4)
    # Solder joints live behind the cells. Leave a round post for a cord loop.
    trough = box(7, 24.8, 55.5, 31, 1.6) + box(48, 6.4, SWITCH_X-BACK_STOP, 31, 1.6)
    trough -= disk(51.5, 25.5, 1.5, 1)
    part -= trough
    part -= box(52, 30, 55.5, W+1, HEIGHT-2.2)
    # The cover traps the switch between four shoulders. Drop it in from above.
    for x0, x1, width, bottom in [
        (SWITCH_X-BACK_STOP, SWITCH_X, PIN_WINDOW, 1.6),
        (SWITCH_X, L-1, SWITCH_W, HEIGHT-SWITCH_H),
        (L-1, L+1, SLOT, HEIGHT-SWITCH_H),
    ]:
        part -= box(x0, SWITCH_Y-width/2, x1, SWITCH_Y+width/2, bottom)
    return part.simplify(1e-6)


def switch_sample():
    """Exact end of the tray, with a flat reference rim for checking lid clearance."""
    return (base() ^ box(50, 6, L+1, 20, -1)).translate((-50, -6, 0))


def lid():
    # Interior facing up for printing. Flip about X before fitting.
    part = blank(LID)
    for x, y in SCREWS:
        part -= disk(x, W-y, CLEARANCE/2, -1)
    return part - box(X[0]-4, W-Y-2, X[1]+4, W-Y+2, LID-GROOVE)


def ring():
    return disk(0, 0, MASK_R, 0, MASK) - disk(0, 0, WINDOW_R, -1)


def assembled_lid():
    return lid().rotate((180, 0, 0)).translate((0, W, HEIGHT+LID))


def layout():
    parts = {"Tray": base(), "Cover": lid().translate((0, 40, 0))}
    for i in range(4):
        parts[f"Insulator_{i+1}"] = ring().translate((76 + 26*(i%2), 18+36*(i//2), 0))
    return parts


def mesh_of(part):
    raw = part.to_mesh()
    mesh = trimesh.Trimesh(np.asarray(raw.vert_properties)[:, :3], raw.tri_verts)
    if not mesh.is_volume or len(part.decompose()) != 1 or not mesh.nondegenerate_faces().all():
        raise ValueError("Invalid or disconnected part")
    return mesh


def write_plate(meshes, path):
    """Separate build items at bed level, Core 3MF without printer settings."""
    model = ET.Element("model", unit="millimeter",
                       xmlns="http://schemas.microsoft.com/3dmanufacturing/core/2015/02")
    resources = ET.SubElement(model, "resources")
    build = ET.SubElement(model, "build")
    for i, (name, mesh) in enumerate(meshes.items(), start=1):
        obj = ET.SubElement(resources, "object", id=str(i), type="model", name=name)
        node = ET.SubElement(obj, "mesh")
        verts = ET.SubElement(node, "vertices")
        faces = ET.SubElement(node, "triangles")
        for x, y, z in mesh.vertices:
            ET.SubElement(verts, "vertex", x=f"{x:.6f}", y=f"{y:.6f}", z=f"{z:.6f}")
        for a, b, c in mesh.faces:
            ET.SubElement(faces, "triangle", v1=str(a), v2=str(b), v3=str(c))
        ET.SubElement(build, "item", objectid=str(i))
    xml = ET.tostring(model, encoding="utf-8", xml_declaration=True)
    with ZipFile(path, "w", ZIP_DEFLATED) as out:
        out.writestr("[Content_Types].xml",
                     '<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">'
                     '<Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>'
                     '<Default Extension="model" ContentType="application/vnd.ms-package.3dmanufacturing-3dmodel+xml"/></Types>')
        out.writestr("_rels/.rels",
                     '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
                     '<Relationship Target="/3D/3dmodel.model" Id="r1" Type="http://schemas.microsoft.com/3dmanufacturing/2013/01/3dmodel"/></Relationships>')
        out.writestr("3D/3dmodel.model", xml)
    return hashlib.sha256(xml).hexdigest()


def export(root=ROOT):
    folder = root / "print-files"
    folder.mkdir(exist_ok=True)
    parts = {k: mesh_of(v) for k, v in layout().items()}
    digest = write_plate(parts, folder / f"sweater-v{REVISION}.3mf")
    sample = mesh_of(switch_sample())
    sample_digest = write_plate({"Switch_fit": sample}, folder / "switch-fit.3mf")
    for name in ("Tray", "Cover", "Insulator_1"):
        mesh = parts[name].copy()
        mesh.apply_translation(-mesh.bounds[0])
        mesh.export(folder / (name.replace("_1", "_print_four") + ".stl"))
    report = dict(revision=REVISION, model_xml_sha256=digest,
                  assembled_mm=[L, W, HEIGHT+LID], cell_diameter_mm=20, cell_height_mm=CELL,
                  cell_type="CR2032", switch_body_mm=[8.5, 3.55, 3.75],
                  switch_bay_mm=[SWITCH_W, SWITCH_D, SWITCH_H],
                  switch_slot_mm=SLOT, pin_window_mm=PIN_WINDOW,
                  sample_xml_sha256=sample_digest,
                  parts={k: dict(watertight=m.is_watertight, volume_mm3=round(m.volume, 3),
                                 dimensions_mm=m.extents.round(3).tolist()) for k, m in parts.items()})
    (root / "verification.json").write_text(json.dumps(report, indent=2) + "\n")
    return report


if __name__ == "__main__":
    print(json.dumps(export(), indent=2))
