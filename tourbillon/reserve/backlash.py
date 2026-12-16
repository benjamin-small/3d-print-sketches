"""Independent runs with two slack gear meshes and finite stiffness."""

from simulate import HERE, m, bench, f, mj, math, json, np, ProcessPoolExecutor


def check(wind, dt=0.000125, lash=0.00038, k=100000, seconds=30):
    report = json.loads((HERE / "simulation.json").read_text())
    I = report["inertias"]
    model, _ = bench.model(I[:3], report["balance"]["stiffness_Nm_rad"], grams=0, dt=dt)
    loss = 2e-5
    model.dof_frictionloss[0] = loss
    d = mj.MjData(model)
    d.qpos[:] = np.radians(f.INITIAL)
    origin = d.qpos[0]
    r = m.MODULE * m.PINION / 2000
    R = m.MODULE * m.FAST / 2000
    G = m.MODULE * m.SLOW / 2000
    M = [x[1] * 0.001 for x in report["main"]["deg_mNm_mJ"]]
    eta = math.sqrt(0.8)

    # Positive displacement means compression of the drive flank. Reverse
    # motion across the whole clearance picks up the opposite tooth face.
    def contact(delta, speed):
        if delta > 0:
            return max(0, k * delta + 25 * speed)
        if delta < -lash:
            return min(0, k * (delta + lash) + 25 * speed)
        return 0

    x = y = u = v = 0
    slack = peak = 0
    hits = []
    for i in range(round(seconds / dt)):
        q = (wind - math.degrees(y)) * 0.5
        if q <= 0:
            break
        j = int(q)
        torque = M[j] + (M[j + 1] - M[j]) * (q - j)
        dx = R * x - r * (d.qpos[0] - origin)
        dy = G * y - r * x
        fx = contact(dx, R * u - r * d.qvel[0])
        fy = contact(dy, G * v - r * u)
        slack = max(slack, -dx, -dy)
        peak = max(peak, abs(fx), abs(fy))
        d.qfrc_applied[0] = r * fx * (eta if fx >= 0 else 1 / eta)
        u += (
            dt
            * (
                r * fy * (eta if fy >= 0 else 1 / eta)
                - R * fx
                - loss * math.tanh(u / 0.002)
            )
            / I[3]
        )
        v += dt * (torque - G * fy - 2 * loss * math.tanh(v / 0.002)) / I[4]
        x += dt * u
        y += dt * v
        mj.mj_step(model, d)
        for c in d.contact:
            a, b = sorted(c.geom)
            if a < f.N and b in (f.N, f.N + 2):
                pair = (int(a), 1 if b == f.N + 2 else -1)
                if not hits or hits[-1][1:] != pair:
                    hits.append((round(i * dt, 7), *pair))
        if hits and i * dt - hits[-1][0] > 4:
            break
    assert not any(d.warning.number)
    ordered = all(
        (p, s) == ((3 * (j % 2) - j // 2) % f.N, (-1) ** j)
        for j, (_, p, s) in enumerate(hits)
    )
    return dict(
        wind=wind,
        seconds=round(i * dt, 4),
        dt=dt,
        lash_mm=lash * 1000,
        mesh_stiffness_N_m=k,
        max_separation_mm=round(float(slack) * 1000, 4),
        peak_force_N=round(float(peak), 3),
        ordered=ordered,
        catches=len(hits),
        last_s=hits[-1][0] if hits else None,
    )


if __name__ == "__main__":
    with ProcessPoolExecutor(4) as pool:
        tests = [
            pool.submit(check, *args)
            for args in [
                (320,),
                (320, 0.0000625),
                (180,),
                (90,),
                (320, 0.000125, 0.00025, 30000),
                (320, 0.000125, 0.0005, 200000),
                (320, 0.000125, 0.00038, 100000, 1500),
            ]
        ]
        results = [job.result() for job in tests]
    print(results)
    (HERE / "backlash.json").write_text(json.dumps(results, indent=2) + "\n")
