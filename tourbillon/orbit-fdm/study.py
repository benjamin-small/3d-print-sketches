"""Scenario study using Orbit's rigid ratio MuJoCo solver, never its v5 lash mode."""

import json
import math
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT.parent / "orbit"))
from concurrent.futures import ProcessPoolExecutor
from unittest.mock import patch

import simulate as sim
from elastic import characterize
from flexure import compliance

m = sim.m
m.SLOW, m.PINION, m.FAST, m.INPUT = 152, 32, 136, 40
m.DRIVE = m.SLOW * m.FAST / (m.PINION * m.INPUT)
m.H = 16
sim.HERE = ROOT


def trial(args):
    work, report, mu, wind, h, torques = args
    original = sim.model

    def individual(*args, **kwargs):
        body = original(*args, **kwargs)
        body.dof_frictionloss[:] = torques
        return body

    with patch.object(sim, "model", individual):
        result = sim.run(
            str(work / "solver.dylib"),
            report,
            seconds=2200,
            wind=wind,
            eff=0.60,
            mu=0.18,
            loss=0,
            cage_loss=0,
            dt=h,
            record=(mu == 0.16 and wind == 270 and h == 0.0004),
        )
    result["options"] = dict(contact_mu=0.18, thrust_mu=mu, step=h, friction_Nm=torques)
    return result


def study(work):
    verify = json.loads((ROOT / "verification.json").read_text())
    props = json.loads((work / "inertias.json").read_text())
    report = dict(main=characterize(), balance=compliance()[0], ratio=m.DRIVE)
    mass = {name: obj["slice"]["grams"] / 1000 for name, obj in verify["parts"].items()}

    def inertia(*names):
        return sum(mass[k] * props[k] * 1e-6 for k in names)

    esc = ["Planet", "Collar", "Escape", "Retainer"]
    ie = inertia(*esc)
    ib = inertia("Balance", "Impulse") + report["balance"]["effective_inertia_kg_m2"]
    it = inertia("Transfer")
    im = (
        inertia("Drive", "Sleeve", "Clutch") + report["main"]["effective_inertia_kg_m2"]
    )
    im += math.pi * 20**4 / 2 * m.H * 1.25e-12
    ic = (
        inertia("Carrier", "Crown", "CageInput", "TimingSpring")
        + mass["TimingSpring"] * 0.018**2
    )
    ic += it * (m.INPUT / m.FAST) ** 2 + im / m.DRIVE**2
    masses = [
        sum(mass[k] for k in esc),
        mass["Lever"],
        mass["Balance"] + mass["Impulse"],
        sum(mass[k] for k in ["Carrier", "Crown", "CageInput", "TimingSpring"]),
    ]
    report["inertias"] = [ie, inertia("Lever"), ib, ic, *masses, it, im]
    report["cases"] = {}
    # Approximate sliding thrust torques mu*m*g*r. Reflect the transfer
    # and driver losses to the cage, and give each small pivot its own load.
    jobs = {}
    with ProcessPoolExecutor(4) as pool:
        for mu, wind, h in [
            (0.08, 180, 0.0004),
            (0.16, 180, 0.0004),
            (0.16, 180, 0.0002),
            (0.24, 180, 0.0004),
            (0.16, 270, 0.0004),
            (0.16, 270, 0.0002),
            (0.24, 270, 0.0004),
            (0.16, 30, 0.0004),
        ]:
            base = (
                mu
                * 9.81
                * (
                    sum(masses) * 0.0047
                    + mass["Transfer"] * 0.0047 * m.INPUT / m.FAST
                    + (
                        mass["PowerSpring"]
                        + mass["Drive"]
                        + mass["Clutch"]
                        + mass["Sleeve"]
                    )
                    * 0.0057
                    / m.DRIVE
                )
            )
            torques = [base] + [
                mu * 9.81 * w * r for w, r in zip(masses, [0.004, 0.0026, 0.0026])
            ]
            key = f"mu{mu}-wind{wind}-dt{h}"
            jobs[key] = pool.submit(trial, (work, report, mu, wind, h, torques))
        for key, job in jobs.items():
            report["cases"][key] = job.result()
            (ROOT / "simulation.json").write_text(json.dumps(report, indent=2) + "\n")


if __name__ == "__main__":
    study(Path(sys.argv[1]).resolve())
