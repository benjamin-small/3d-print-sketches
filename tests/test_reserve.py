"""Validate the revision 4 geared bench without a CAD or dynamics runtime in CI."""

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

ROOT = Path(__file__).resolve().parents[1] / "tourbillon" / "reserve"
FILES = ROOT / "print-files"
PARTS = set(
    "HeadDeck MotorDeck Splice0 Splice1 EscapeWheel EscapePinion PalletFork Balance Spring Transfer TransferPinion DriveGear WindingHub Winder Bank LiftRing Mainspring Coupon DriveCoupon".split()
)


def read(name):
    return json.loads((ROOT / name).read_text())


def turn(x, y, deg):
    a = math.radians(deg)
    return x * math.cos(a) - y * math.sin(a), x * math.sin(a) + y * math.cos(a)


class ReserveTests(unittest.TestCase):
    def test_portable_geometry(self):
        report = read("verification.json")
        slices = read("slicing.json")
        self.assertFalse(report["physical_print_tested"])
        self.assertEqual(report["revision"], 4)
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
        with zipfile.ZipFile(ROOT / "Reserve-v4.FCStd") as doc:
            self.assertIsNone(doc.testzip())
            tree = ET.fromstring(doc.read("Document.xml"))
        solids = {
            n.get("name")
            for n in tree.find("Objects")
            if n.get("type") == "Part::Feature"
        }
        self.assertTrue((PARTS - {"Coupon", "DriveCoupon"}) <= solids)
        result = read("intersections.json")
        self.assertEqual(len(solids), result["solids"])
        self.assertGreaterEqual(result["poses"], 50)
        self.assertEqual(result["unexpected_overlaps"], 0)
        sim = read("simulation.json")
        self.assertEqual(len(sim["cases"]), 9)
        for key, v in sim["cases"].items():
            self.assertTrue(v["ordered"])
            self.assertLess(v["peak_lever_deg"], f.BANK)
            self.assertLess(v["max_overlap_mm"], 0.06)
            if key == "disconnected":
                self.assertEqual(v["catches"], 0)
            else:
                self.assertGreater(v["last_s"], 600)
        a, b = [sim["cases"][k] for k in ("nominal", "half_step")]
        self.assertEqual(a["catches"], b["catches"])
        self.assertAlmostEqual(a["last_s"], b["last_s"], delta=5)
        self.assertGreater(a["last_s"], 1100)

    def test_gear_and_clutch_fit(self):
        checks = read("clearances.json")
        for gear, n in [("transfer", 152), ("driver", 168)]:
            self.assertEqual(len(checks[gear]), 3)
            for index, case in enumerate(checks[gear]):
                self.assertAlmostEqual(case["distance"], (n + 16) * 0.6 + 0.15 * index)
                self.assertGreater(case["contact_ratio"], 1.3)
                self.assertGreaterEqual(case["positions"], 120)
        self.assertEqual(
            checks["pin_travel_mm"],
            checks["engagement_mm"] + checks["disengaged_gap_mm"],
        )
        self.assertEqual((320 * checks["clutch_positions"]) % 360, 0)
        self.assertLess(checks["pin_load_N"], 9)
        for key in (
            "inner_root_mm",
            "outer_root_mm",
            "vertical_mm",
            "stop_clearance_mm",
        ):
            self.assertGreater(checks[key], 2)
        cases = read("backlash.json")
        self.assertEqual(len(cases), 7)
        nominal = read("simulation.json")["cases"]["nominal"]
        self.assertEqual(cases[-1]["catches"], nominal["catches"])
        self.assertAlmostEqual(cases[-1]["last_s"], nominal["last_s"], delta=5)
        for c in cases:
            self.assertTrue(c["ordered"])
            self.assertGreater(c["last_s"], 29)
            self.assertLess(c["max_separation_mm"], c["lash_mm"])

    def test_spring_and_replay(self):
        sim = read("simulation.json")
        spring = sim["main"]
        deg, torque, energy = np.array(spring["deg_mNm_mJ"]).T
        self.assertAlmostEqual(
            np.trapezoid(torque[:161], np.radians(deg[:161])), energy[160], delta=0.005
        )
        self.assertLess(spring["max_strain"], 0.008)
        self.assertGreater(spring["minimum_coil_gap_mm"], 4)
        self.assertGreater(
            read("slicing.json")["parts"]["Mainspring"]["min_continuous_outer_mm"], 2300
        )
        trace = read("motion.json")
        wheel, lever, balance, wind = np.array(trace["angles"]).T
        np.testing.assert_allclose(
            wheel - 42, (320 - wind) * 168 / 16 * 152 / 16, atol=0.00006
        )
        self.assertTrue(np.all(wind > 0))
        self.assertEqual(trace["angles"][0][:3], f.INITIAL)
        self.assertEqual(len(trace["hits"]), sim["cases"]["nominal"]["catches"])
        self.assertEqual(trace["hits"][-1][0], sim["cases"]["nominal"]["last_s"])
        self.assertGreater(len(wind) / trace["fps"] - trace["hits"][-1][0], 3.9)
        for j, (t, p, s) in enumerate(trace["hits"]):
            self.assertEqual((p, s), ((3 * (j % 2) - j // 2) % 15, (-1) ** j))
            start = math.ceil((t + 0.025) * trace["fps"])
            gap = []
            for w, l, _, _ in trace["angles"][start : start + 6]:
                x, y = turn(*f.pallet(s), l)
                gap.append(math.dist((x, y + f.D), turn(*f.pin(p), w)) - 4)
            self.assertLess(min(abs(g) for g in gap), 0.05)

    def test_pack(self):
        path = ROOT / "reserve-v4-print-pack.zip"
        self.assertEqual(
            path.read_bytes(), (ROOT / "reserve-print-pack.zip").read_bytes()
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
                "stack.svg",
                "clearances.json",
                "backlash.json",
                "preview.png",
                "verification.json",
                "slicing.json",
                "simulation.json",
                "intersections.json",
            ):
                self.assertEqual(archive.read(name), (ROOT / name).read_bytes())
