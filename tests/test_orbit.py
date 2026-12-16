"""Validate the revision 5 rotating cage without a CAD or dynamics runtime in CI."""

import hashlib
import json
import math
from pathlib import Path
import unittest
import xml.etree.ElementTree as ET
import zipfile

import manifold3d as md
import numpy as np
import trimesh

from tourbillon.bench import fit as f

ROOT = Path(__file__).resolve().parents[1] / "tourbillon" / "orbit"
FILES = ROOT / "print-files"
PARTS = set(
    "HeadDeck MotorDeck Splice0 Splice1 EscapeWheel CageInput Sun Planet Boss Carrier Crown PalletFork Balance Spring Transfer TransferPinion DriveGear WindingHub Winder Bank LiftRing Mainspring Coupon DriveCoupon".split()
)


def read(name):
    return json.loads((ROOT / name).read_text())


def turn(x, y, deg):
    a = math.radians(deg)
    return x * math.cos(a) - y * math.sin(a), x * math.sin(a) + y * math.cos(a)


class OrbitTests(unittest.TestCase):
    def test_portable_geometry(self):
        report = read("verification.json")
        slices = read("slicing.json")
        self.assertFalse(report["physical_print_tested"])
        self.assertEqual(report["revision"], 5)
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
        with zipfile.ZipFile(ROOT / "Orbit-v5.FCStd") as doc:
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
                self.assertGreater(v["last_s"], 3600)
        a, b = [sim["cases"][k] for k in ("nominal", "half_step")]
        self.assertAlmostEqual(a["last_s"], b["last_s"], delta=30)
        self.assertGreater(a["last_s"], 3600)
        self.assertGreater(sim["cases"]["combined"]["last_s"], 3600)
        self.assertEqual(
            [sim["cases"][k]["wind"] for k in ("combined_low", "combined_full")],
            [280, 320],
        )

    def test_gear_and_clutch_fit(self):
        checks = read("clearances.json")
        for gear, d in [("transfer", 105.75), ("driver", 110.55), ("sun", 72)]:
            self.assertEqual(len(checks[gear]), 3)
            for index, case in enumerate(checks[gear]):
                self.assertAlmostEqual(case["distance"], d + 0.15 * (index - 1))
                self.assertGreaterEqual(case["free_pitch_travel_each_side_mm"], 0.09)
                self.assertGreater(case["contact_ratio"], 1.3)
                self.assertGreaterEqual(case["positions"], 120)
        self.assertEqual(
            checks["pin_travel_mm"],
            checks["engagement_mm"] + checks["disengaged_gap_mm"],
        )
        self.assertEqual((320 * checks["clutch_positions"]) % 360, 0)
        self.assertAlmostEqual(
            checks["pin_load_N"],
            read("simulation.json")["main"]["deg_mNm_mJ"][160][1] / 16,
            places=3,
        )
        for key in (
            "arm_to_balance_mm",
            "cage_to_coil_mm",
            "inner_root_mm",
            "outer_root_mm",
            "vertical_mm",
            "stop_clearance_mm",
        ):
            self.assertGreater(checks[key], 2)
        cases = read("backlash.json")
        self.assertEqual(len(cases), 5)
        nominal = read("simulation.json")["cases"]["nominal"]
        self.assertGreater(cases[0]["catches"], 10000)
        self.assertAlmostEqual(cases[0]["last_s"], nominal["last_s"], delta=15)
        for c in cases[3:]:
            self.assertGreater(c["last_s"], 3600)
        for c in cases:
            self.assertTrue(c["ordered"])
            self.assertGreater(c["last_s"], 29)
            self.assertLess(c["max_separation_mm"], c["lash_mm"] + 0.02)

    def test_spring_and_replay(self):
        sim = read("simulation.json")
        spring = sim["main"]
        deg, torque, energy = np.array(spring["deg_mNm_mJ"]).T
        self.assertAlmostEqual(
            np.trapezoid(torque[:161], np.radians(deg[:161])), energy[160], delta=0.005
        )
        self.assertLess(spring["max_strain"], 0.01)
        self.assertGreater(spring["minimum_coil_gap_mm"], 4)
        self.assertGreater(
            read("slicing.json")["parts"]["Mainspring"]["min_continuous_outer_mm"], 2300
        )
        with np.load(ROOT / "trace.npz") as trace:
            angles, hits, fps = trace["angles"], trace["hits"], int(trace["fps"])
        self.assertEqual(fps, 25)
        cage, wheel, lever, balance, wind = angles.T
        np.testing.assert_allclose(wheel - 42, cage * 104 / 16, rtol=0, atol=0.001)
        np.testing.assert_allclose(
            cage, (320 - wind) * (168 / 16) * (152 / 24), rtol=0, atol=0.00001
        )
        self.assertTrue(np.all(wind > 0))
        self.assertGreater(cage[3600 * fps], 30 * 360)
        self.assertGreater(wind[3600 * fps], 140)
        np.testing.assert_allclose(angles[0], [0, *f.INITIAL, 320])
        self.assertEqual(len(hits), sim["cases"]["nominal"]["catches"])
        self.assertAlmostEqual(hits[-1, 0], sim["cases"]["nominal"]["last_s"])
        self.assertGreater(len(wind) / fps - hits[-1, 0], 4.9)
        self.assertLess(np.diff(hits[:, 0]).max(), 1.5)
        for j, (t, p, s) in enumerate(hits):
            self.assertEqual((p, s), ((3 * (j % 2) - j // 2) % 15, (-1) ** j))
            start = math.ceil((t + 0.025) * fps)
            gap = []
            for _, w, l, _, _ in angles[start : start + 6]:
                x, y = turn(*f.pallet(s), l)
                gap.append(math.dist((x, y + f.D), turn(*f.pin(int(p)), w)) - 4)
            self.assertLess(min(abs(g) for g in gap), 0.05)

    def test_petg_plate(self):
        plate = ROOT / "petg" / "Orbit-v5-first-plate.3mf"
        evidence = read("petg/first-plate.json")
        self.assertFalse(evidence["physical_print_tested"])
        self.assertEqual(
            hashlib.sha256(plate.read_bytes()).hexdigest(), evidence["sha256"]
        )
        self.assertFalse(evidence["slice"]["warning"])
        self.assertEqual(evidence["slice"]["layers"], 50)
        with zipfile.ZipFile(plate) as z:
            self.assertEqual(
                set(z.namelist()),
                {"3D/3dmodel.model", "[Content_Types].xml", "_rels/.rels"},
            )
            xml = ET.fromstring(z.read("3D/3dmodel.model"))
        self.assertEqual(xml.get("unit"), "millimeter")
        vertices = np.array(
            [[float(v.get(k)) for k in "xyz"] for v in xml.iterfind(".//{*}vertex")],
            dtype=np.float32,
        )
        triangles = np.array(
            [
                [int(v.get(k)) for k in ("v1", "v2", "v3")]
                for v in xml.iterfind(".//{*}triangle")
            ],
            dtype=np.uint32,
        )
        solid = md.Manifold(md.Mesh(vertices, triangles))
        self.assertEqual(solid.status(), md.Error.NoError)
        pieces = solid.decompose()
        self.assertEqual(len(pieces), 11)
        self.assertEqual(len(evidence["components"]), 11)
        np.testing.assert_allclose(np.ptp(vertices, axis=0), [214, 230, 10], atol=0.001)
        for name, box in evidence["components"].items():
            matched = [
                p
                for p in pieces
                if np.allclose(p.bounding_box(), np.ravel(box), atol=0.001)
            ]
            self.assertEqual(len(matched), 1, name)
            self.assertAlmostEqual(matched[0].bounding_box()[2], 0)
            if name in ("Coupon", "DriveCoupon", "Spring"):
                self.assertAlmostEqual(
                    matched[0].volume(),
                    read("verification.json")["parts"][name]["volume_mm3"],
                    delta=0.1,
                )
        self.assertEqual(
            [x["centers_mm"] for x in evidence["pairs"]], [72, 105.75, 110.55]
        )
        report = read("slicing.json")
        for key, expected in (
            ("machine", "Bambu Lab H3C 0.4 nozzle"),
            ("process", "0.20mm Standard @BBL H3C"),
            ("filament", "Bambu PETG Basic @BBL H3C"),
        ):
            self.assertEqual(report[key], expected)
            self.assertEqual(evidence[key], expected)
        self.assertEqual(report["sparse_infill_pattern"], "grid")
        self.assertEqual(report["wall_generator"], "classic")
        for name, n in [("Planet", 16), ("CageInput", 24), ("TransferPinion", 16)]:
            part = report["parts"][name]
            tip = part["radial_tip_error"]
            self.assertEqual(tip["tooth_layers"], part["layers"] * n)
            self.assertGreater(tip["other_layers_min_mm"], -0.08)
            self.assertLess(tip["other_layers_max_mm"], 0.08)

    def test_pack(self):
        path = ROOT / "orbit-v5-print-pack.zip"
        self.assertEqual(
            path.read_bytes(), (ROOT / "orbit-print-pack.zip").read_bytes()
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
                "petg/README.md",
                "petg/first-plate.png",
                "petg/first-plate.json",
                "petg/Orbit-v5-first-plate.3mf",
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
