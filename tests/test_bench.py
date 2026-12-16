"""Validate the revision 2 gravity bench without a CAD or dynamics runtime in CI."""

import hashlib
import json
import math
from pathlib import Path
import unittest
import xml.etree.ElementTree as ET
import zipfile

import numpy as np
import trimesh

from tourbillon.bench import fit as f

ROOT = Path(__file__).resolve().parents[1] / "tourbillon" / "bench"
FILES = ROOT / "print-files"
PARTS = {
    "Bed",
    "PalletFork",
    "Barrel",
    "EscapeWheel",
    "Balance",
    "Sheave",
    "Spring",
    "Coupon",
}


def read(name):
    return json.loads((ROOT / name).read_text())


def turn(x, y, deg):
    a = math.radians(deg)
    return x * math.cos(a) - y * math.sin(a), x * math.sin(a) + y * math.cos(a)


class BenchTests(unittest.TestCase):
    def test_portable_geometry(self):
        report = read("verification.json")
        slices = read("slicing.json")
        self.assertFalse(report["physical_print_tested"])
        self.assertEqual(report["revision"], 2)
        self.assertEqual(set(report["parts"]), PARTS)
        self.assertEqual(set(slices["parts"]), PARTS)
        for name in sorted(PARTS):
            with self.subTest(part=name):
                spec = report["parts"][name]
                printed = slices["parts"][name]
                self.assertFalse(printed["warning"])
                self.assertEqual(printed["layers"], round(spec["size_mm"][2] / 0.2))
                self.assertGreater(printed["min_outer_wall_sections"], 0)
                path = FILES / (name + ".stl")
                self.assertEqual(
                    hashlib.sha256(path.read_bytes()).hexdigest(), spec["stl_sha256"]
                )
                stl = trimesh.load_mesh(path)
                with zipfile.ZipFile(FILES / (name + ".3mf")) as archive:
                    self.assertEqual(
                        set(archive.namelist()),
                        {"3D/3dmodel.model", "[Content_Types].xml", "_rels/.rels"},
                    )
                    model = ET.fromstring(archive.read("3D/3dmodel.model"))
                self.assertEqual(model.get("unit"), "millimeter")
                points = [
                    [float(v.get(k)) for k in "xyz"]
                    for v in model.iterfind(".//{*}vertex")
                ]
                triangles = [
                    [int(v.get(k)) for k in ("v1", "v2", "v3")]
                    for v in model.iterfind(".//{*}triangle")
                ]
                core = trimesh.Trimesh(points, triangles)
                for mesh in (stl, core):
                    self.assertTrue(mesh.is_volume)
                    self.assertAlmostEqual(mesh.bounds[0, 2], 0, places=5)
                    self.assertEqual(len(mesh.faces), spec["faces"])
                    np.testing.assert_allclose(
                        mesh.extents, spec["size_mm"], atol=0.001
                    )
                    self.assertAlmostEqual(mesh.volume, spec["volume_mm3"], delta=0.1)
                    walls = (mesh.triangles_center[:, 2] > 0.001) & (
                        mesh.face_normals[:, 2] < -0.71
                    )
                    self.assertLess(mesh.area_faces[walls].sum(), 0.02)
                np.testing.assert_allclose(stl.triangles, core.triangles, atol=0.00002)

    def test_saved_study(self):
        with zipfile.ZipFile(ROOT / "Bench-v2.FCStd") as doc:
            self.assertIsNone(doc.testzip())
            tree = ET.fromstring(doc.read("Document.xml"))
        solids = {
            n.get("name")
            for n in tree.find("Objects")
            if n.get("type") == "Part::Feature"
        }
        self.assertTrue((PARTS - {"Coupon"}) <= solids)
        result = read("intersections.json")
        self.assertEqual(len(solids), result["solids"])
        self.assertGreaterEqual(result["poses"], 80)
        self.assertEqual(result["unexpected_overlaps"], 0)
        sim = read("simulation.json")
        self.assertEqual(len(sim["cases"]), 14)
        for case in sim["cases"].values():
            self.assertTrue(case["passed"] and case["ordered"])
            self.assertGreaterEqual(case["intervals"], 120)
            self.assertLess(case["max_lever_deg"], f.BANK)
            self.assertLess(case["drop_mm"], 6.8 * 2 * math.pi * f.DRUM)
        before, after = sim["drive_off_peaks_deg"]
        self.assertLess(after, before * 0.5)
        stiffness = sim["spring"]
        beam_k = (
            stiffness["modulus_MPa"]
            * f.HEIGHT
            * f.WIDTH**3
            / 12000
            / stiffness["free_length_mm"]
        )
        self.assertAlmostEqual(stiffness["stiffness_Nm_rad"], beam_k, delta=0.0004)
        self.assertLess(stiffness["sag_mm_at_80pct_E"], 3)
        self.assertGreater(stiffness["minimum_coil_gap_mm"], 4)

    def test_motion_contacts(self):
        trace = read("motion.json")
        self.assertEqual(trace["angles"][0], f.INITIAL)
        self.assertEqual(len(trace["angles"]), trace["fps"] * 16)
        pins = [f.pin(j) for j in range(f.N)]
        for wheel, lever, balance in trace["angles"]:
            x, y = turn(0, -f.ROLLER, balance)
            x, y = turn(x, y + f.B - f.D, -lever)
            self.assertLess(abs(x), f.GAP + 0.06)
            self.assertTrue(f.ROOT + 2 < y < f.TIP - 2)
            for side in (-1, 1):
                x, y = turn(*f.pallet(side), lever)
                point = turn(x, y + f.D, -wheel)
                self.assertGreater(min(math.dist(point, p) for p in pins), 3.94)
                sx, sy = f.stop(side)
                self.assertGreater(abs(x * (sy - f.D) - y * sx) / math.hypot(x, y), 6.2)
        self.assertGreaterEqual(len(trace["hits"]), 30)
        for i, (t, p, s) in enumerate(trace["hits"]):
            self.assertEqual((p, s), ((3 * (i % 2) - i // 2) % f.N, (-1) ** i))
            # An impact can rebound before seating. Test a whole interval of
            # sustained contact, including the last partial event in the replay.
            start = math.ceil((t + 0.05) * trace["fps"])
            frames = trace["angles"][start : start + 10]
            self.assertGreaterEqual(len(frames), 2)
            for w, l, _ in frames:
                x, y = turn(*f.pallet(s), l)
                self.assertAlmostEqual(
                    math.dist((x, y + f.D), turn(*pins[p], w)), 4, delta=0.02
                )

    def test_pack(self):
        path = ROOT / "bench-v2-print-pack.zip"
        self.assertEqual(
            path.read_bytes(), (ROOT / "bench-print-pack.zip").read_bytes()
        )
        with zipfile.ZipFile(path) as archive:
            self.assertIsNone(archive.testzip())
            self.assertFalse(any("gcode" in k.lower() for k in archive.namelist()))
            for part in PARTS:
                for fmt in ("stl", "3mf"):
                    name = part + "." + fmt
                    self.assertEqual(archive.read(name), (FILES / name).read_bytes())
            for name in (
                "README.md",
                "fit-guide.svg",
                "preview.png",
                "verification.json",
                "slicing.json",
                "simulation.json",
                "intersections.json",
            ):
                self.assertEqual(archive.read(name), (ROOT / name).read_bytes())
