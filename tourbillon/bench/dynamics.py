"""Fixed-axis planar simulation of the horizontal bench. SI units in MuJoCo."""

from pathlib import Path
import sys
import json
from math import radians, degrees, sin, cos, pi
from statistics import mean
import mujoco as mj
import numpy as np
from fit import (
    A,
    B,
    CORD,
    D,
    DRUM,
    GAP,
    INITIAL,
    JAW,
    N,
    ORBIT,
    R,
    ROLLER,
    ROOT,
    SHEAVE,
    TIP,
    BANK,
)
from flexure import compliance

HERE = Path(__file__).resolve().parent
RADIUS = (DRUM + CORD / 2) / 1000
RATIO = (DRUM + CORD / 2) / (SHEAVE + CORD / 2)
DT = 0.00025
FPS = 100


def inertia(cad, spring):
    # mm^5 x kg/mm^3 x 1e-6 gives kg m^2. Treat each printed part as uniform
    # at the effective density from its slice. Bearing annuli give an upper bound.
    slices = json.loads((HERE / "slicing.json").read_text())["parts"]
    inertias = [0.0, 0.0, spring["effective_inertia_kg_m2"]]
    for o in cad["meshes"]:
        i = o["rotor"]
        if 1 <= i <= 3:
            rho = 7.85e-6
            if o["printed"]:
                rho = slices[o["name"]]["grams"] / 1000 / o["volume"]
            inertias[i - 1] += o["polar"] * rho * 1e-6
    # Equivalent inertia at the drum of the printed sheave and two races.
    inertias[0] += RATIO**2 * (slices["Sheave"]["grams"] * 0.001 * 0.008**2 + 6.2e-8)
    return inertias


def model(
    inertias,
    stiffness,
    dt=DT,
    mu=0.14,
    rate=1.0,
    grams=12,
    loss=2e-5,
    gap=GAP,
    orbit=ORBIT,
    delta=0,
    dy=0,
    damp=6e-5,
    ecc=0,
    seed=0,
    mass_scale=1,
):
    iw, il, ib = [x * mass_scale for x in inertias]
    k = stiffness * rate
    # The midplane of two vertical cylinders has circular normal contact.
    # Staggered pin errors perturb both radial and tangential locations.
    rng = np.random.default_rng(seed)

    def post(name, x, y, r):
        return f'<geom name="{name}" type="sphere" size="{r / 1000}" pos="{x / 1000} {y / 1000} 0"/>'

    def rotor(name, y, I, shapes, b, fric, spring=0):
        return f"""<body name="{name}" pos="0 {y / 1000} 0">
          <inertial pos="0 0 0" mass="0.03" diaginertia="{I} {I} {I}"/>
          <joint type="hinge" axis="0 0 1" damping="{b}" frictionloss="{fric}" stiffness="{spring}"/>
          {shapes}
        </body>"""

    wheel = ""
    for i in range(N):
        err = rng.uniform(-ecc, ecc, 2)
        wheel += post(
            f"pin{i}",
            R * cos(i * 2 * pi / N) + err[0],
            R * sin(i * 2 * pi / N) + err[1],
            2,
        )
    lever = ""
    for s in (-1, 1):
        lever += post(f"pallet{s}", s * orbit * sin(A), orbit * cos(A) - D, 2)
        lever += f'<geom name="jaw{s}" type="box" size="{JAW / 2000} {(TIP - ROOT) / 2000} .001" pos="{s * (2 + gap + JAW / 2) / 1000} {(TIP + ROOT) / 2000} 0"/>'
    roller = post("roller", 0, -ROLLER, 2)
    # Eliminate the taut cord coordinate x=r*theta and reflect its inertia.
    torque = grams / 1000 * 9.81 * RADIUS
    iw += grams / 1000 * RADIUS**2
    return mj.MjModel.from_xml_string(f"""
    <mujoco>
      <option timestep="{dt}" cone="pyramidal" solver="PGS" iterations="50"/>
      <default><geom solref=".00065 1" solimp=".98 .999 .0001" friction="{mu}"/></default>
      <worldbody>
        {rotor("wheel", 0, iw, wheel, 1e-6, loss * (1 + RATIO))}
        {rotor("lever", D + delta, il, lever, 1e-6, loss)}
        {rotor("balance", B + delta + dy, ib, roller, damp, loss, k)}
      </worldbody>
    </mujoco>"""), torque


def run(inertias, k, seconds=72, cut=False, **opts):
    m, torque = model(inertias, k, **opts)
    d = mj.MjData(m)
    dt = m.opt.timestep
    d.qpos[:] = np.radians(INITIAL)
    d.qfrc_applied[0] = torque
    hits = []
    frames = []
    worst = 0
    accel = 0
    peak_lever = 0
    for i in range(round(seconds / dt)):
        if cut and i == round(6 / dt):
            d.qfrc_applied[0] = 0
        if i % round(1 / (FPS * dt)) == 0:
            frames.append([round(degrees(a), 5) for a in d.qpos])
        mj.mj_step(m, d)
        peak_lever = max(peak_lever, abs(d.qpos[1]))
        accel = max(accel, d.qacc[0] * RADIUS)
        for c in d.contact:
            a, b = sorted(c.geom)
            worst = max(worst, -1000 * c.dist)
            if a < N and b in (N, N + 2):
                pair = (int(a), 1 if b == N + 2 else -1)
                if not hits or hits[-1][1:] != pair:
                    hits.append((round(i * dt, 7), *pair))
            elif a not in (N + 1, N + 3) or b != N + 4:
                raise ValueError(f"Unexpected contact {a}, {b}")
    if any(d.warning.number) or abs(d.time - seconds) > dt:
        raise ValueError("Solver warning")
    if cut:
        return [
            round(max(abs(a[2]) for a in frames[j - 200 : j]), 3)
            for j in (600, len(frames))
        ]
    intervals = np.diff([t for t, _, _ in hits])[6:]
    sequence = all(
        (p, s) == ((3 * (j % 2) - j // 2) % N, (-1) ** j)
        for j, (_, p, s) in enumerate(hits)
    )
    peaks = [
        max(abs(a[2]) for a in frames[j : j + 200])
        for j in range(600, len(frames) - 199, 200)
    ]
    drop = (d.qpos[0] - radians(INITIAL[0])) * RADIUS * 1000
    valid = (
        len(intervals) >= 120
        and sequence
        and min(intervals) > 0.24
        and max(intervals) < 0.80
        and min(peaks) > 0.75 * peaks[0]
        and max(peaks) < 20
        and degrees(peak_lever) < BANK
        and worst < 0.09
        and accel < 9.81
        and 0 < drop < 500
    )
    result = dict(
        parameters=opts,
        passed=bool(valid),
        ordered=sequence,
        intervals=len(intervals),
        mean_s=round(float(mean(intervals)), 6) if len(intervals) else None,
        max_contact_overlap_mm=round(float(worst), 4),
        max_lever_deg=round(degrees(peak_lever), 3),
        peak_balance_deg=[min(peaks), max(peaks)],
        drop_mm=round(float(drop), 2),
        max_down_accel=round(float(accel), 3),
    )
    return result, dict(
        fps=FPS, angles=frames[:1600], hits=[x for x in hits if x[0] < 16]
    )


def main(path):
    cad = json.loads(path.read_text())
    spring, xy, offsets = compliance()
    masses = inertia(cad, spring)
    k = spring["stiffness_Nm_rad"]
    report = dict(spring=spring, inertias=masses, cases={})
    cases = dict(
        nominal={},
        half_step=dict(dt=DT / 2),
        lighter=dict(grams=10),
        heavier=dict(grams=14),
        higher_drag=dict(loss=6e-5),
        dry=dict(mu=0.25),
        soft=dict(rate=0.8),
        stiff=dict(rate=1.2),
        tight=dict(gap=0.12),
        loose=dict(gap=0.32),
        closer=dict(delta=-0.15),
        farther=dict(delta=0.15),
        variation=dict(ecc=0.10, seed=64, dy=0.12, orbit=46.15, mu=0.18, loss=3e-5),
        variation2=dict(ecc=0.10, seed=29, dy=-0.12, orbit=46.35, mu=0.10, rate=1.1),
    )
    for name, opts in cases.items():
        result, replay = run(masses, k, **opts)
        print(name, result, flush=True)
        report["cases"][name] = result
        if name == "nominal":
            (HERE / "motion.json").write_text(
                json.dumps(replay, separators=(",", ":")) + "\n"
            )
    report["drive_off_peaks_deg"] = run(masses, k, 18, True)
    (HERE / "simulation.json").write_text(json.dumps(report, indent=2) + "\n")
    assert report["drive_off_peaks_deg"][1] < report["drive_off_peaks_deg"][0] / 2
    assert all(case["passed"] for case in report["cases"].values())


if __name__ == "__main__":
    main(Path(sys.argv[1]))
