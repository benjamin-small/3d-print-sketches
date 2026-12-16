"""Co-simulation of the printed motor, tension-only cord and MuJoCo pin bench."""

import sys, json, math
from pathlib import Path
import numpy as np
import mujoco as mj
import motor as m
import dynamics as bench
from elastic import characterize
from flexure import compliance
from motor import f, HERE
from math import radians, degrees

R = m.LINE / 1000
r = -f.PX / 1000


def inertia(cad, main, balance):
    masses = json.loads((HERE / "slicing.json").read_text())["parts"]
    moments = [
        0.0,
        0.0,
        balance["effective_inertia_kg_m2"],
        main["effective_inertia_kg_m2"],
    ]
    for part in cad["meshes"]:
        group = part["rotor"]
        if group not in (1, 2, 3, 6):
            continue
        density = 7.85e-6
        if part["printed"]:
            density = masses[part["name"]]["grams"] * 0.001 / part["volume"]
        moments[min(group, 4) - 1] += part["polar"] * density * 1e-6
    # include the rotating spring hub, conservatively approximated by a full disk
    moments[3] += math.pi * 14.5**4 / 2 * m.H * 1.25e-12
    return moments


def run(
    report,
    seconds=16,
    power=1,
    line=1000,
    line_damping=0.45,
    loss=2e-5,
    wind=m.WIND,
    **options,
):
    I = report["inertias"]
    model, _ = bench.model(
        I[:3], report["balance"]["stiffness_Nm_rad"], grams=0, loss=loss, **options
    )
    model.dof_frictionloss[0] = loss
    d = mj.MjData(model)
    d.qpos[:] = np.radians(f.INITIAL)
    start = d.qpos[0]
    dt = model.opt.timestep
    M = [x[1] * 0.001 * power for x in report["main"]["deg_mNm_mJ"]]

    def torque(a):
        u = max(0, min(degrees(a) / 2, len(M) - 1.000001))
        j = int(u)
        return M[j] + (M[j + 1] - M[j]) * (u - j)

    a = radians(wind)
    omega = 0
    preload = torque(a) / R / line
    hits = []
    angles = []
    worst = lever = peak = slack = max_tension = 0
    for i in range(round(seconds / dt)):
        length = preload + R * (radians(wind) - a) - r * (d.qpos[0] - start)
        speed = R * omega - r * d.qvel[0]
        # Slack cord cannot push. Torque is evaluated on the loaded shape.
        tension = max(0, line * length + line_damping * speed) if length > 0 else 0
        slack = max(slack, -length)
        max_tension = max(tension, max_tension)
        if i % round(1 / (100 * dt)) == 0:
            angles.append(
                [round(degrees(q), 5) for q in d.qpos]
                + [round(degrees(a), 5), round(tension, 6)]
            )
        d.qfrc_applied[0] = r * tension
        omega += dt * (torque(a) - R * tension - loss * math.tanh(omega / 0.01)) / I[3]
        a -= dt * omega
        mj.mj_step(model, d)
        if a < 0 or degrees(a) > 108:
            raise ValueError("Exceeded reel travel")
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
    if any(d.warning.number) or abs(d.time - seconds) > dt:
        raise ArithmeticError
    ordered = all(
        (p, s) == ((3 * (i % 2) - i // 2) % f.N, (-1) ** i)
        for i, (_, p, s) in enumerate(hits)
    )
    intervals = np.diff([t for t, _, _ in hits])[2:]
    valid = bool(
        ordered
        and len(hits) >= seconds * 1.5
        and hits[-1][0] > seconds - 0.85
        and min(intervals) > 0.24
        and max(intervals) < 0.8
        and degrees(lever) < f.BANK
        and degrees(peak) < 20
        and worst < 0.09
        and slack < 0.001
    )
    result = dict(
        passed=valid,
        seconds=seconds,
        options=dict(
            power=power,
            line=line,
            line_damping=line_damping,
            loss=loss,
            wind=wind,
            **options,
        ),
        ordered=ordered,
        catches=len(hits),
        last_s=hits[-1][0] if hits else None,
        wind_left_deg=round(degrees(a), 3),
        peak_balance_deg=round(degrees(peak), 3),
        peak_lever_deg=round(degrees(lever), 3),
        max_overlap_mm=round(float(worst), 4),
        max_slack_mm=round(float(slack) * 1000, 4),
        max_tension_N=round(float(max_tension), 4),
        released_mm=round(float((d.qpos[0] - start) * r * 1000), 3),
    )
    return result, dict(fps=100, angles=angles, hits=hits)


def main(path):
    report = dict(main=characterize(), balance=compliance()[0], cases={})
    report["inertias"] = inertia(
        json.loads(path.read_text()), report["main"], report["balance"]
    )
    cases = dict(
        nominal={},
        half_step=dict(dt=0.000125),
        soft=dict(power=0.8, rate=0.8),
        stiff=dict(power=1.2, rate=1.2),
        drag=dict(loss=6e-5),
        dry=dict(mu=0.25),
        tight=dict(gap=0.12),
        loose=dict(gap=0.32),
        closer=dict(delta=-0.15),
        farther=dict(delta=0.15),
        line_soft=dict(line=400),
        line_stiff=dict(line=3000),
        scatter=dict(ecc=0.10, seed=64, dy=0.12, orbit=46.15, mu=0.18, loss=3e-5),
        scatter2=dict(ecc=0.10, seed=29, dy=-0.12, orbit=46.35, mu=0.10, rate=1.1),
    )
    for name, opts in cases.items():
        result, data = run(report, **opts)
        print(name, result, flush=True)
        report["cases"][name] = result
    # Follow the nominal run past the end of useful motion. The sustained
    # motion criterion above only applies to the 16 s working interval.
    rundown, data = run(report, seconds=32)
    rundown.pop("passed")
    report["rundown"] = rundown
    (HERE / "motion.json").write_text(json.dumps(data, separators=(",", ":")) + "\n")
    report["unpowered"] = run(report, power=0)[0]
    assert all(x["passed"] for x in report["cases"].values())
    assert report["unpowered"]["catches"] == 0 and rundown["ordered"]
    (HERE / "simulation.json").write_text(json.dumps(report, indent=2) + "\n")


if __name__ == "__main__":
    main(Path(sys.argv[1]))
