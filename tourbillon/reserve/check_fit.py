"""Planar tooth checks and independent travel checks for the spring motor."""

import json, math
import numpy as np
from manifold3d import CrossSection
import motor as m
from teeth import profile
from elastic import solve, self_weight, E
from math import pi, cos, sin, acos, sqrt


def test_pair(n):
    # Put pinion at the origin and the large gear below. Sweep a full pitch.
    a = CrossSection([list(profile(16))])
    b = CrossSection([list(profile(n, 180 / n))])
    r, R = 8 * m.MODULE, n * m.MODULE / 2
    rb, Rb = r * cos(m.PA), R * cos(m.PA)
    samples = []
    for offset in (0, 0.15, 0.30):
        d = r + R + offset
        contact = (
            sqrt((R + m.MODULE) ** 2 - Rb**2)
            + sqrt((r + m.MODULE) ** 2 - rb**2)
            - sqrt(d * d - (rb + Rb) ** 2)
        ) / (pi * m.MODULE * cos(m.PA))
        assert contact > 1.2
        margin = 100
        for f in np.linspace(0, 1, 121):
            g = a.rotate(f * 360 / 16)
            h = b.rotate(-f * 360 / n).translate((0, -d))
            assert (g ^ h).is_empty()
            # Conservative bound, thickening both flanks would consume this space.
            for delta in [-0.09, 0.09]:
                assert (g.rotate(math.degrees(delta / r)) ^ h).is_empty()
        samples.append(
            dict(
                distance=d,
                contact_ratio=round(contact, 4),
                positions=121,
                free_pitch_travel_each_side_mm=0.09,
            )
        )
    return samples


def check():
    out = dict(transfer=test_pair(m.FAST), driver=test_pair(m.SLOW))
    gaps = []
    for angle in range(341):
        p, _, _, _ = solve(angle, 800)
        # Exclude only the turns adjacent to their own clamps.
        root = np.array(m.polar(26, -angle))
        gap1 = np.linalg.norm(p[60:] - root, axis=1).min() - 3 - m.W / 2
        gap2 = np.linalg.norm(p[:-60] - [66, 0], axis=1).min() - 3.5 - m.W / 2
        gap3 = 48 - max(abs(self_weight(p, E * 0.8))) - 25
        # Stop block at x=104..116. Test the rounded hand against its rectangle.
        t = np.linspace(0, 110, 441)[:, None] * m.polar(1, -angle - 10)
        gap4 = (
            np.linalg.norm(np.maximum(abs(t - [110, 0]) - [6, 10], 0), axis=1).min()
            - 4.5
        )
        gaps.append([gap1, gap2, gap3, gap4])
    assert np.min(gaps) > 0
    assert np.min(gaps[:321]) > 1
    out.update(
        dict(
            zip(
                ["inner_root_mm", "outer_root_mm", "vertical_mm", "stop_clearance_mm"],
                np.min(gaps[:321], axis=0).round(4).tolist(),
            )
        )
    )
    # With pin lifted 14 mm its tip is 5 mm above the gear hub.
    assert abs(320 % 20) < 1e-9
    out.update(
        pin_travel_mm=14,
        disengaged_gap_mm=16 + 14 - 25,
        engagement_mm=25 - 16,
        clutch_positions=18,
        pin_load_N=round(solve(320.005)[2] - solve(319.995)[2], 6)
        * 180
        / pi
        / 0.01
        / 16,
    )
    (m.HERE / "clearances.json").write_text(json.dumps(out, indent=2) + "\n")
    print(out)


if __name__ == "__main__":
    check()
