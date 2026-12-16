"""Coupled carrier, planet, fork and oscillator. SI units inside MuJoCo."""

import ctypes as ct
import json, sys, math
import motor as m
from motor import HERE
from pathlib import Path
from concurrent.futures import ProcessPoolExecutor
import mujoco as mj
from flexure import compliance
from elastic import characterize
import numpy as np
from fit import (
    A,
    B,
    D,
    GAP,
    INITIAL,
    JAW,
    N,
    ORBIT,
    R,
    ROLLER,
    ROOT,
    TIP,
)

DT = 0.0004
from math import cos, sin, pi


def model(
    inertias,
    stiffness,
    dt=DT,
    mu=0.14,
    rate=1.0,
    cage_loss=0.00015,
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
    iw, il, ib, ic = [x * mass_scale for x in inertias[:4]]
    k = stiffness * rate
    # The midplane of two vertical cylinders has circular normal contact.
    # Staggered pin errors perturb both radial and tangential locations.
    rng = np.random.default_rng(seed)

    def post(name, x, y, r):
        return f'<geom name="{name}" type="sphere" size="{r / 1000}" pos="{x / 1000} {y / 1000} 0"/>'

    def rotor(name, y, I, shapes, b, fric, spring=0):
        return f"""<body name="{name}" pos="0 {y / 1000} 0">
          <inertial pos="0 0 0" mass="{inertias[{"wheel": 4, "lever": 5, "balance": 6}[name]]}" diaginertia="{I} {I} {I}"/>
          <joint name="{name}" type="hinge" axis="0 0 1" damping="{b}" frictionloss="{fric}" stiffness="{spring}"/>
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
    return mj.MjModel.from_xml_string(f"""
    <mujoco>
      <option timestep="{dt}" cone="pyramidal" solver="PGS" iterations="60"/>
      <default><geom solref=".00085 1" solimp=".98 .999 .0001" friction="{mu}"/></default>
      <worldbody>
       <body name="carrier">
        <inertial pos="0 .072 0" mass="{inertias[7]}" diaginertia="{ic} {ic} {ic}"/>
        <joint name="carrier" type="hinge" pos="0 .072 0" axis="0 0 1" damping=".00001" frictionloss="{cage_loss + loss * (m.INPUT / m.FAST + 2 / m.DRIVE)}"/>
        {rotor("wheel", 0, iw, wheel, 1e-6, loss)}
        {rotor("lever", D + delta, il, lever, 1e-6, loss)}
        {rotor("balance", B + delta + dy, ib, roller, damp, loss, k)}
       </body>
      </worldbody>
      <equality><joint joint1="wheel" joint2="carrier" polycoef="{math.radians(42)} {m.G} 0 0 0" solref=".00085 1" solimp=".999 .9999 .00001"/></equality>
    </mujoco>""")


def run(
    lib, report, seconds=8000, wind=320, power=1, eff=0.70, record=False, lash=0, **opts
):
    inertia_values = report["inertias"].copy()
    if lash:
        inertia_values[3] -= (
            inertia_values[8] * (m.INPUT / m.FAST) ** 2 + inertia_values[9] / m.DRIVE**2
        )
    model0 = model(inertia_values, report["balance"]["stiffness_Nm_rad"], **opts)
    if lash:
        model0.dof_frictionloss[0] = opts.get("cage_loss", 0.00015)
    d = mj.MjData(model0)
    d.qpos[1:] = np.radians(INITIAL)
    solver = ct.CDLL(lib).solve
    solver.argtypes = (
        [ct.c_void_p] * 3 + [ct.c_double] * 4 + [ct.c_int] + [ct.c_void_p] * 3
    )
    torque = np.array(
        [x[1] * 0.001 * power * eff / m.DRIVE for x in report["main"]["deg_mNm_mJ"]]
    )
    fps = 25
    stride = round(1 / (fps * model0.opt.timestep))
    frames = np.empty((math.ceil(seconds / model0.opt.timestep / stride) + 1, 5))
    hits = np.empty((30000, 3))
    out = np.zeros(9)
    out[5:8] = [lash, *inertia_values[8:]]
    n = solver(
        model0._address,
        d._address,
        torque.ctypes.data,
        wind,
        m.DRIVE,
        m.G,
        seconds,
        stride,
        frames.ctypes.data,
        hits.ctypes.data,
        out.ctypes.data,
    )
    assert n >= 0 and not any(d.warning.number)
    hits = hits[:n]
    frames = frames[: int(out[0])]
    ordered = all(
        (p, s) == ((3 * (i % 2) - i // 2) % 15, (-1) ** i)
        for i, (_, p, s) in enumerate(hits)
    )
    result = dict(
        ordered=ordered,
        options=opts,
        power=power,
        efficiency=eff,
        wind=wind,
        catches=n,
        last_s=round(float(hits[-1, 0]), 6) if n else 0,
        duration_s=round(d.time, 5),
        wind_left=round(float(frames[-1, 4]), 3),
        peak_balance_deg=round(float(out[1]), 3),
        peak_lever_deg=round(float(out[2]), 3),
        max_overlap_mm=round(float(out[3]), 4),
        mesh_error_deg=round(float(out[4]), 5),
        cage_turns=round(float(frames[-1, 0] / 360), 4),
    )
    if lash:
        result.update(
            lash_mm=lash * 1000, max_separation_mm=round(float(out[8]) * 1000, 4)
        )
    print(result, flush=True)
    if record:
        np.savez_compressed(HERE / "trace.npz", angles=frames, hits=hits, fps=fps)
    return result


def inertia(cad, report):
    slices = json.loads((HERE / "slicing.json").read_text())["parts"]
    polar = np.zeros(12)
    masses = np.zeros(12)
    for part in cad["meshes"]:
        i = part["rotor"]
        if i < 0:
            continue
        mass = (
            part["volume"] * 7.85e-6
            if not part["printed"]
            else slices[part["name"]]["grams"] * 0.001
        )
        masses[i] += mass
        polar[i] += mass * part["polar"] / part["volume"] * 1e-6
    # The moving bodies are centered on their own pivots. MuJoCo applies
    # orbital inertia when solving the nested hinges.
    I_main = polar[6] + polar[7] + polar[10] + report["main"]["effective_inertia_kg_m2"]
    I_main += math.pi * 20**4 / 2 * m.H * 1.25e-12
    I_cage = (
        polar[11]
        + polar[4]
        + masses[4] * 0.018**2
        + polar[5] * (m.INPUT / m.FAST) ** 2
        + I_main / m.DRIVE**2
    )
    return [
        float(x)
        for x in (
            polar[1],
            polar[2],
            polar[3] + report["balance"]["effective_inertia_kg_m2"],
            I_cage,
            *masses[1:4],
            masses[11] + masses[4],
            polar[5],
            I_main,
        )
    ]


def main(work):
    report = dict(main=characterize(), balance=compliance()[0])
    report["inertias"] = inertia(json.loads((work / "cad.json").read_text()), report)
    print(report["inertias"], flush=True)
    cases = dict(
        nominal=dict(record=True),
        half_step=dict(dt=0.0002),
        drag=dict(loss=4e-5, cage_loss=0.0004),
        lossy=dict(eff=0.55, power=0.85),
        stiff=dict(power=1.15, rate=1.15),
        combined=dict(
            cage_loss=0.0004,
            loss=4e-5,
            eff=0.60,
            power=0.85,
            wind=300,
            mu=0.19,
            ecc=0.08,
            seed=29,
        ),
        disconnected=dict(power=0),
    )
    # Edge of the last 40-degree clutch interval when winding up to 320 degrees.
    cases["combined_low"] = {**cases["combined"], "wind": 280}
    cases["combined_full"] = {**cases["combined"], "wind": 320}
    report["cases"] = {}
    with ProcessPoolExecutor(5) as pool:
        jobs = {
            name: pool.submit(run, str(work / "solver.dylib"), report, **opt)
            for name, opt in cases.items()
        }
        for name, job in jobs.items():
            report["cases"][name] = job.result()
            (HERE / "simulation.json").write_text(json.dumps(report, indent=2) + "\n")
    assert all(
        r["ordered"] and r["peak_lever_deg"] < 8.5 for r in report["cases"].values()
    )


if __name__ == "__main__":
    main(Path(sys.argv[1]))
