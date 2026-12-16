"""Validate the revision 3 windup bench without a CAD or dynamics runtime in CI."""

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

ROOT = Path(__file__).resolve().parents[1] / "tourbillon" / "mainspring"
FILES = ROOT / "print-files"
PARTS = {
    "Bed",
    "PalletFork",
    "Barrel",
    "EscapeWheel",
    "Balance",
    "Reel",
    "Stand",
    "Mainspring",
    "Spring",
    "Coupon",
}


def read(name):
    return json.loads((ROOT / name).read_text())


def turn(x, y, deg):
    a = math.radians(deg)
    return x * math.cos(a) - y * math.sin(a), x * math.sin(a) + y * math.cos(a)


class WindupTests(unittest.TestCase):
    def test_portable_geometry(self):
        report = read("verification.json")
        slices = read("slicing.json")
        self.assertFalse(report["physical_print_tested"])
        self.assertEqual(report["revision"], 3)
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
        with zipfile.ZipFile(ROOT / "Windup-v3.FCStd") as doc:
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

            self.assertGreaterEqual(case["catches"], 24)
            self.assertLess(case["peak_lever_deg"], f.BANK)
            self.assertLess(case["max_slack_mm"], 1)
        self.assertEqual(sim["unpowered"]["catches"], 0)
        self.assertEqual(
            sim["cases"]["nominal"]["catches"], sim["cases"]["half_step"]["catches"]
        )
        self.assertGreaterEqual(sim["rundown"]["last_s"], 24)
        self.assertLess(sim["rundown"]["last_s"], 30)

    def test_spring_and_stop(self):
        report = read("simulation.json")["main"]
        self.assertLess(report["max_strain"], 0.003)
        self.assertLess(report["sag_mm_at_80pct_E"], 10)
        self.assertGreater(report["minimum_coil_gap_mm"], 5)
        deg, torque, energy = np.array(report["deg_mNm_mJ"]).T
        self.assertTrue((np.diff(torque) > 0).all())
        self.assertAlmostEqual(
            np.trapezoid(torque, np.radians(deg)), energy[-1], delta=0.001
        )
        self.assertAlmostEqual(torque[50] / 80.15, 0.155, delta=0.002)
        # Fixed post at 6° lies between spokes at 0° and 120°.
        half = math.degrees(math.asin((3 + 2.5) / 60))
        self.assertLess(half, 6)
        self.assertTrue(100 < 120 - 6 - half < 110)
        for name, minimum in [("Mainspring", 1800), ("Spring", 1150)]:
            self.assertGreater(
                read("slicing.json")["parts"][name]["min_continuous_outer_mm"], minimum
            )

    def test_motion_contacts(self):
        trace = read("motion.json")
        self.assertEqual(trace["angles"][0][:3], f.INITIAL)
        self.assertEqual(len(trace["angles"]), trace["fps"] * 32)
        pins = [f.pin(j) for j in range(f.N)]
        for wheel, lever, balance, wind, tension in trace["angles"]:
            self.assertTrue(0 < wind < 101)
            self.assertGreaterEqual(tension, 0)
            extension = (
                (100 - wind) * math.pi / 180 * 80.15
                - (wheel - 42) * math.pi / 180 * 12.15
                + 0.155
            )
            self.assertTrue(-0.15 < extension < 0.4)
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
        self.assertGreaterEqual(len(trace["hits"]), 50)
        for i, (t, p, s) in enumerate(trace["hits"]):
            self.assertEqual((p, s), ((3 * (i % 2) - i // 2) % f.N, (-1) ** i))

        rundown = read("simulation.json")["rundown"]
        self.assertEqual(len(trace["hits"]), rundown["catches"])
        self.assertEqual(trace["hits"][-1][0], rundown["last_s"])
        self.assertAlmostEqual(
            trace["angles"][-1][3], rundown["wind_left_deg"], delta=0.01
        )

    def test_gravity_preserved(self):
        base = ROOT.parent / "bench"
        hold = ROOT.parent / "gravity"
        for old, new in [
            ("Bench-v2.FCStd", "Gravity.FCStd"),
            ("bench-v2-print-pack.zip", "Gravity-v2-print-pack.zip"),
        ]:
            self.assertEqual((base / old).read_bytes(), (hold / new).read_bytes())
        for part in PARTS - {"Mainspring", "Reel", "Stand"}:
            name = part + ".stl"
            self.assertEqual(
                (base / "print-files" / name).read_bytes(), (FILES / name).read_bytes()
            )

    def test_pack(self):
        path = ROOT / "windup-v3-print-pack.zip"
        self.assertEqual(
            path.read_bytes(), (ROOT / "windup-print-pack.zip").read_bytes()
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
                "layout.svg",
                "preview.png",
                "verification.json",
                "slicing.json",
                "simulation.json",
                "intersections.json",
            ):
                self.assertEqual(archive.read(name), (ROOT / name).read_bytes())
