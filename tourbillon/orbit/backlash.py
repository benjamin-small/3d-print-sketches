"""Fully coupled three-mesh sensitivity runs with independent gear velocities."""

import json
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

from simulate import HERE, characterize, compliance, inertia, run

if __name__ == "__main__":
    work = Path(sys.argv[1])
    report = dict(main=characterize(), balance=compliance()[0])
    report["inertias"] = inertia(json.loads((work / "cad.json").read_text()), report)
    with ProcessPoolExecutor(3) as pool:
        tasks = [
            pool.submit(
                run,
                str(Path(sys.argv[2]) / "solver.dylib"),
                report,
                seconds=seconds,
                dt=dt,
                lash=lash,
            )
            for seconds, dt, lash in [
                (8000, 0.0002, 0.00038),
                (200, 0.0001, 0.00038),
                (200, 0.0002, 0.0005),
            ]
        ]
        for wind in [280, 320]:
            tasks.append(
                pool.submit(
                    run,
                    str(Path(sys.argv[2]) / "solver.dylib"),
                    report,
                    dt=0.0002,
                    lash=0.00038,
                    wind=wind,
                    power=0.85,
                    eff=0.60,
                    cage_loss=0.0004,
                    loss=4e-5,
                    mu=0.19,
                    ecc=0.08,
                    seed=29,
                )
            )
        results = [job.result() for job in tasks]
    (HERE / "backlash.json").write_text(json.dumps(results, indent=2) + "\n")
