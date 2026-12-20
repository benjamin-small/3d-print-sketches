"""F1 print files, trial kits and rigid-ratio scenario regression tests."""

import hashlib
import json
import unittest
import xml.etree.ElementTree as ET
import zipfile
from pathlib import Path

import manifold3d as md
import numpy as np
import trimesh

ROOT = Path(__file__).resolve().parents[1] / "tourbillon" / "orbit-fdm"


class PrintedOrbitTests(unittest.TestCase):
    def test_models(self):
        report = json.loads((ROOT / "verification.json").read_text())
        self.assertFalse(report["physical_print_tested"])
        self.assertEqual(len(report["parts"]), 18)
        self.assertIn("H3C", report["machine"])
        files = {
            ROOT / "print-files" / (name + ".3mf"): (row, 1)
            for name, row in report["parts"].items()
        }
        files[ROOT / "First-test.3mf"] = (report["first_plate"], 16)
        for name, count in [("Gear-pins", 6), ("Clearances", 4), ("Pivot-stand", 6)]:
            files[ROOT / (name + ".3mf")] = (report["subsets"][name], count)
        for path, (row, count) in files.items():
            with self.subTest(file=path.name):
                self.assertEqual(
                    hashlib.sha256(path.read_bytes()).hexdigest(), row["sha256_3mf"]
                )
                self.assertFalse(row["slice"]["warning"])
                self.assertEqual(row["slice"]["layers"], round(row["size_mm"][2] / 0.2))
                with zipfile.ZipFile(path) as z:
                    self.assertEqual(
                        set(z.namelist()),
                        {"_rels/.rels", "[Content_Types].xml", "3D/3dmodel.model"},
                    )
                    model = ET.fromstring(z.read("3D/3dmodel.model"))
                self.assertEqual(model.get("unit"), "millimeter")
                vertices = np.array(
                    [
                        [p.get(k) for k in ("x", "y", "z")]
                        for p in model.iterfind(".//{*}vertex")
                    ],
                    dtype=np.float32,
                )
                faces = np.array(
                    [
                        [p.get(k) for k in ("v1", "v2", "v3")]
                        for p in model.iterfind(".//{*}triangle")
                    ],
                    dtype=np.uint32,
                )
                obj = md.Manifold(md.Mesh(vertices, faces))
                self.assertEqual(obj.status(), md.Error.NoError)
                self.assertEqual(len(obj.decompose()), count)
                self.assertAlmostEqual(float(vertices[:, 2].min()), 0, places=4)
                np.testing.assert_allclose(
                    np.ptp(vertices, axis=0), row["size_mm"], atol=0.001
                )
                if count == 1:
                    stl = trimesh.load_mesh(path.with_suffix(".stl"))
                    self.assertTrue(stl.is_volume)
                    self.assertAlmostEqual(stl.volume / obj.volume(), 1, places=5)

    def test_checkpoints(self):
        fit = json.loads((ROOT / "fit.json").read_text())
        self.assertEqual(fit["assembly_pairs"], 153)
        self.assertEqual(fit["unexpected_overlaps"], 0)
        for gear, d in [("drive", 110.55), ("transfer", 105.75), ("planet", 72)]:
            self.assertAlmostEqual(fit[gear][1]["distance"], d)
            self.assertGreater(min(p["contact_ratio"] for p in fit[gear]), 1.2)
        sim = json.loads((ROOT / "simulation.json").read_text())
        self.assertAlmostEqual(sim["ratio"], 152 / 32 * 136 / 40)
        replay = sim["cases"]["mu0.16-wind270-dt0.0004"]
        with np.load(ROOT / "trace.npz") as trace:
            hits = trace["hits"]
            self.assertEqual(len(hits), replay["catches"])
            self.assertTrue(np.all(np.diff(hits[:, 0]) > 0))
            self.assertTrue(np.all(hits[1:, 2] == -hits[:-1, 2]))
            self.assertAlmostEqual(
                trace["angles"][-1, 0] / 360, replay["cage_turns"], places=4
            )
        self.assertLess(
            sim["cases"]["mu0.24-wind270-dt0.0004"]["catches"], replay["catches"]
        )

    def test_pack(self):
        archive = ROOT / "orbit-f1-print-pack.zip"
        self.assertEqual(
            archive.read_bytes(), (ROOT / "orbit-fdm-print-pack.zip").read_bytes()
        )
        with zipfile.ZipFile(archive) as pack:
            names = pack.namelist()
            self.assertEqual(sum(n.endswith(".3mf") for n in names), 22)
            self.assertEqual(sum(n.endswith(".stl") for n in names), 18)
            for name in names:
                self.assertFalse(name.endswith(".gcode"))
                if name != "LICENSE":
                    self.assertEqual(pack.read(name), (ROOT / name).read_bytes())
