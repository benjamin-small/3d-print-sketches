"""Independent geometry checks on the committed study, no FreeCAD or MuJoCo in CI."""
import json
import math
from pathlib import Path
import unittest
from zipfile import ZipFile
from xml.etree import ElementTree

from tourbillon import layout as L


ROOT = Path(__file__).resolve().parents[1] / 'tourbillon'


def rotate(x, y, degrees):
    a = math.radians(degrees)
    return x*math.cos(a) - y*math.sin(a), x*math.sin(a) + y*math.cos(a)


class TestEscapement(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        trace = json.loads((ROOT/'motion.json').read_text())
        cls.frames = trace['angles']
        cls.hits = trace['hits']
        cls.fps = trace['fps']

    def test_document(self):
        with ZipFile(ROOT/'Escapement.FCStd') as archive:
            self.assertIsNone(archive.testzip())
            doc = ElementTree.fromstring(archive.read('Document.xml'))
        objects = {obj.attrib['name']: obj for obj in doc.find('ObjectData')}
        for group in ('Frame', 'Wheel', 'Lever', 'Balance'):
            self.assertIn(group, objects)
        pins = [k for k in objects if k.startswith('Pin') and k[3:].isdigit()]
        self.assertEqual(len(pins), L.PINS)
        for name, value in [('PinRadius', L.PIN_R), ('PalletRadius', L.PALLET_R),
                            ('RollerRadius', L.ROLLER_R), ('BoreRadius', L.BORE_R)]:
            prop = objects['Controls'].find(f"./Properties/Property[@name='{name}']")
            self.assertAlmostEqual(float(prop[0].attrib['value']), value)

    def test_alternating_catches(self):
        self.assertEqual(self.frames[0], list(L.START))
        self.assertEqual(len(self.frames), 16*self.fps)
        self.assertEqual(len(self.hits), 32)
        pins = list(L.pins())
        for i, (time, pin, side) in enumerate(self.hits):
            self.assertEqual(side, (-1)**i)
            if i >= 2:
                self.assertEqual(pin, (self.hits[i-2][1]-1) % L.PINS)
            # Allow 30 ms for impact rebound to settle before measuring the lock.
            frame = math.ceil((time + .03)*self.fps)
            wheel, lever, _ = self.frames[frame]
            x, y = rotate(*L.pallet(side), lever)
            contact = math.dist(rotate(*pins[pin], wheel), (x, y+L.LEVER_Y))
            self.assertAlmostEqual(contact, L.PIN_R+L.PALLET_R, delta=.05)
        self.assertAlmostEqual(self.frames[-1][0]-L.START[0], 16*24, delta=18)

    def test_contacts_and_stops(self):
        pins = list(L.pins())
        # Allow 0.05 mm of numerical contact compliance in replay samples.
        for wheel, lever, balance in self.frames:
            x, y = rotate(0, -L.ROLLER_OFFSET, balance)
            x, y = rotate(x, y+L.BALANCE_Y-L.LEVER_Y, -lever)
            self.assertLessEqual(abs(x), L.FORK_GAP+.05)
            self.assertLess(abs(y-L.FORK_Y), L.FORK_LENGTH/2 - L.ROLLER_R)
            for side in (-1, 1):
                px, py = rotate(*L.pallet(side), lever)
                point = rotate(px, py+L.LEVER_Y, -wheel)
                self.assertGreater(min(math.dist(point, p) for p in pins), L.PIN_R+L.PALLET_R-.05)
                sx, sy = L.stop(side)
                distance = abs(px*(sy-L.LEVER_Y)-py*sx) / math.hypot(px, py)
                self.assertGreater(distance, L.ARM_WIDTH/2+L.STOP_R)

    def test_report(self):
        results = json.loads((ROOT/'simulation.json').read_text())
        decay = results.pop('drive_removed_at_6s')
        self.assertLess(decay['final_deg'], decay['before_deg']/2)
        for case in ('nominal', 'half_step', 'less_drive', 'more_friction'):
            result = results[case]
            self.assertGreaterEqual(result['verified_intervals'], 120)
            self.assertAlmostEqual(result['mean_beat_s'], .5, delta=.03)
            self.assertLess(result['max_overlap_mm'], .05)
            self.assertLess(result['max_lever_deg'], 8.5)
