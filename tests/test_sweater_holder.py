"""Geometric regression checks for the sweater battery holder, no hardware needed."""
import hashlib
import importlib.util
import itertools
import json
from pathlib import Path
import tempfile
import unittest
import xml.etree.ElementTree as ET
from zipfile import ZipFile

import trimesh

ROOT = Path(__file__).resolve().parents[1] / "sweater-battery"
spec = importlib.util.spec_from_file_location("build_holder", ROOT / "build_holder.py")
h = importlib.util.module_from_spec(spec)
spec.loader.exec_module(h)


class HolderTests(unittest.TestCase):
    def clear(self, a, b):
        self.assertAlmostEqual((a ^ b).volume(), 0, places=6)

    def test_stack_and_rim_insulation(self):
        case = h.base() + h.assembled_lid()
        for x in h.X:
            lower = h.ring().translate((x, 13, 2))
            cell = h.disk(x, 13, 10, 2.7, 5.9)
            upper = h.ring().translate((x, 13, 6))
            for a, b in itertools.combinations([case, lower, cell, upper], 2):
                self.clear(a, b)
            # The mask covers an annulus at the rim even over the metal channels.
            for z, mask in [(2, lower), (6, upper)]:
                rim = h.disk(x, 13, 10, z, z+.6) - h.disk(x, 13, 7, z, z+.6)
                self.assertAlmostEqual((rim - mask).volume(), 0, places=6)
            self.clear(case, h.box(x-1.5, 11, x+1.5, 29, 1.6, 1.8))
            for z0, z1 in [(1.6, 2.7), (5.9, 7)]:
                self.clear(case + lower + upper, h.box(x-1.5, 11, x+1.5, 15, z0, z1))
        self.clear(case, h.box(10, 11.5, 39, 14.5, 6.65, 6.85))

    def test_fastener_registration(self):
        tray, cover = h.base(), h.assembled_lid()
        self.clear(tray, cover)
        self.assertEqual(len(h.SCREWS), 6)
        for x, y in h.SCREWS:
            self.clear(cover, h.disk(x, y, 1.1, 6.6, 9))
            self.clear(tray, h.disk(x, y, .8, 1.6, 7))
            # At least 1 mm of plastic outside the screw major radius.
            boss = h.disk(x, y, 2, 2.6, 6.6) - h.disk(x, y, 1, 2.6, 6.6)
            self.assertAlmostEqual((boss - tray).volume(), 0, places=6)

    def test_switch_and_exit(self):
        case = h.base() + h.assembled_lid()
        # Check both ways of orienting the two shorter measured dimensions.
        for depth, height in [(3.55, 3.75), (3.75, 3.55)]:
            body = h.box(61-depth, 8.75, 61, 17.25, 2.4, 2.4+height)
            self.clear(case, body)
            for shift in [(.1, 0, 0), (-.8, 0, 0), (0, .4, 0), (0, -.4, 0), (0, 0, .8)]:
                self.assertGreater((case ^ body.translate(shift)).volume(), .01)
        self.clear(case, h.box(56.85, 8.55, 60.95, 17.45, 2.45, 6.55))
        self.clear(case, h.box(60, 10.2, 64, 15.8, 3, 5))
        self.clear(case, h.box(49, 9.7, 56.8, 16.3, 2, 6))
        self.clear(case, h.box(52.2, 29, 55.3, 36, 4.6, 6.4))

    def test_sample_matches_tray(self):
        part = h.switch_sample().translate((50, 6, 0))
        region = h.base() ^ h.box(50, 6, 62, 20, -1)
        self.assertAlmostEqual((region - part).volume() + (part - region).volume(), 0)
        self.assertTrue(h.mesh_of(part).is_volume)

    def test_print_pack_contents(self):
        current = ROOT / "sweater-print-pack.zip"
        self.assertEqual(current.read_bytes(), (ROOT / "sweater-v2-print-pack.zip").read_bytes())
        expected = {"README.md", "BUILD-LOG.md", "assembly.png", "slicing.json",
                    "verification.json", "LICENSE", "print-files/Tray.stl",
                    "print-files/Cover.stl", "print-files/Insulator_print_four.stl",
                    "print-files/sweater-v2.3mf", "print-files/switch-fit.3mf"}
        with ZipFile(current) as bundle:
            self.assertCountEqual(bundle.namelist(), expected)
            for name in expected:
                source = ROOT.parent if name == "LICENSE" else ROOT
                self.assertEqual(bundle.read(name), (source / name).read_bytes(), name)

    def test_model_only_pack(self):
        parts = h.layout()
        for a, b in itertools.combinations(parts.values(), 2):
            self.clear(a, b)
        with tempfile.TemporaryDirectory() as tmp:
            report = h.export(Path(tmp))
            folder = Path(tmp) / "print-files"
            for path in folder.glob("*.stl"):
                self.assertTrue(trimesh.load_mesh(path).is_volume)
            with ZipFile(folder / "sweater-v2.3mf") as bundle:
                self.assertEqual(len(bundle.namelist()), 3)
                xml = bundle.read("3D/3dmodel.model")
            model = ET.fromstring(xml)
            self.assertEqual(model.get("unit"), "millimeter")
            self.assertEqual(len(model.findall(".//{*}item")), 6)
            self.assertEqual(hashlib.sha256(xml).hexdigest(), report["model_xml_sha256"])
            for obj in model.findall(".//{*}object"):
                verts = [[float(v.get(k)) for k in "xyz"] for v in obj.findall(".//{*}vertex")]
                faces = [[int(f.get(k)) for k in ("v1", "v2", "v3")] for f in obj.findall(".//{*}triangle")]
                mesh = trimesh.Trimesh(verts, faces)
                self.assertTrue(mesh.is_volume)
                self.assertAlmostEqual(mesh.bounds[0, 2], 0)
                self.assertAlmostEqual(mesh.volume, parts[obj.get("name")].volume(), places=2)
        if (ROOT / "slicing.json").exists():
            with ZipFile(ROOT / "print-files/sweater-v2.3mf") as bundle:
                digest = hashlib.sha256(bundle.read("3D/3dmodel.model")).hexdigest()
            evidence = json.loads((ROOT / "slicing.json").read_text())
            self.assertEqual(digest, evidence["model_xml_sha256"])
            with ZipFile(ROOT / "print-files/switch-fit.3mf") as bundle:
                sample = hashlib.sha256(bundle.read("3D/3dmodel.model")).hexdigest()
            self.assertEqual(sample, evidence["sample_xml_sha256"])
