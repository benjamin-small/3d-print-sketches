"""Solve pin impacts with the two gear meshes reduced to the escape axis."""

import json, sys, math
from pathlib import Path
from concurrent.futures import ProcessPoolExecutor
import numpy as np
import mujoco as mj
import motor as m
from motor import f, HERE
import dynamics as bench
from elastic import characterize
from flexure import compliance
from math import degrees, radians


def run(
    report,
    ratio=m.RATIO,
    eff=0.80,
    loss=2e-5,
    power=1,
    wind=m.WIND,
    record=False,
    **opts,
):
    I = report["inertias"]
    train = I[0] + I[3] / (m.FAST / m.PINION) ** 2 + I[4] / ratio**2
    model, _ = bench.model(
        [train, *I[1:3]],
        report["balance"]["stiffness_Nm_rad"],
        grams=0,
        loss=loss,
        **opts,
    )
    model.dof_frictionloss[0] = loss * (1 + m.PINION / m.FAST + 2 / ratio)
    d = mj.MjData(model)
    d.qpos[:] = np.radians(f.INITIAL)
    dt = model.opt.timestep
    M = [x[1] * 0.001 * power * eff / ratio for x in report["main"]["deg_mNm_mJ"]]
    hits = []
    frames = []
    worst = lever = peak = 0
    fps = 40
    stride = round(1 / dt / fps)
    for i in range(round(1800 / dt)):
        a = wind - (degrees(d.qpos[0]) - f.INITIAL[0]) / ratio
        if a <= 0:
            break
        u = a * 0.5
        j = int(u)
        d.qfrc_applied[0] = M[j] + (M[j + 1] - M[j]) * (u - j)
        if record and i % stride == 0:
            frames.append([round(degrees(x), 5) for x in d.qpos] + [round(a, 6)])
        mj.mj_step(model, d)
        lever = max(lever, abs(d.qpos[1]))
        peak = max(peak, abs(d.qpos[2]))
        for c in d.contact:
            j, k = sorted(c.geom)
            worst = max(worst, -1000 * c.dist)
            if j < f.N and k in (f.N, f.N + 2):
                hit = (int(j), 1 if k == f.N + 2 else -1)
                if not hits or hits[-1][1:] != hit:
                    hits.append((round(i * dt, 7), *hit))
            elif j not in (f.N + 1, f.N + 3) or k != f.N + 4:
                raise ValueError((j, k))
        if i * dt - (hits[-1][0] if hits else 0) > 4:
            break
    if any(d.warning.number):
        raise ArithmeticError
    ordered = all(
        (p, s) == ((3 * (i % 2) - i // 2) % f.N, (-1) ** i)
        for i, (_, p, s) in enumerate(hits)
    )
    last = hits[-1][0] if hits else 0
    sequence = np.diff([x[0] for x in hits])
    result = dict(
        ratio=ratio,
        efficiency=eff,
        loss=loss,
        power=power,
        wind=wind,
        options=opts,
        ordered=ordered,
        catches=len(hits),
        last_s=last,
        wind_left_deg=round(a, 3),
        peak_balance_deg=round(degrees(peak), 3),
        peak_lever_deg=round(degrees(lever), 3),
        max_overlap_mm=round(float(worst), 4),
        min_interval_s=round(float(min(sequence)), 5) if len(sequence) else None,
        max_interval_s=round(float(max(sequence)), 5) if len(sequence) else None,
    )
    print(result, flush=True)
    return result, dict(fps=fps, angles=frames, hits=hits) if record else None


def inertia(cad, report):
    masses = json.loads((HERE / "slicing.json").read_text())["parts"]
    I = [
        0,
        0,
        report["balance"]["effective_inertia_kg_m2"],
        0,
        report["main"]["effective_inertia_kg_m2"],
    ]
    for part in cad["meshes"]:
        group = part["rotor"]
        if group not in (1, 2, 3, 5, 6, 7, 10):
            continue
        density = 7.85e-6
        if part["printed"]:
            density = masses[part["name"]]["grams"] * 0.001 / part["volume"]
        I[{1: 0, 2: 1, 3: 2, 5: 3, 6: 4, 7: 4, 10: 4}[group]] += (
            part["polar"] * density * 1e-6
        )
    I[-1] += math.pi * 20**4 / 2 * m.H * 1.25e-12
    return I


def main(path):
    report = dict(main=characterize(), balance=compliance()[0])
    report["inertias"] = inertia(json.loads(path.read_text()), report)
    cases = dict(
        nominal=dict(record=True),
        half_step=dict(dt=0.000125),
        drag=dict(loss=6e-5),
        soft=dict(power=0.8, rate=0.8),
        stiff=dict(power=1.2, rate=1.2),
        poor_mesh=dict(eff=0.60),
        partial=dict(wind=300),
        combined=dict(
            eff=0.65,
            loss=5e-5,
            mu=0.2,
            power=0.85,
            wind=300,
            ecc=0.08,
            seed=29,
            delta=0.1,
        ),
        disconnected=dict(power=0),
    )
    report["cases"] = {}
    with ProcessPoolExecutor(5) as pool:
        jobs = {name: pool.submit(run, report, **opt) for name, opt in cases.items()}
        for name, job in jobs.items():
            result, data = job.result()
            report["cases"][name] = result
            if data:
                (HERE / "motion.json").write_text(
                    json.dumps(data, separators=(",", ":")) + "\n"
                )
            (HERE / "simulation.json").write_text(json.dumps(report, indent=2) + "\n")
    assert all(
        v["ordered"] and v["peak_lever_deg"] < f.BANK for v in report["cases"].values()
    )


if __name__ == "__main__":
    main(Path(sys.argv[1]))
