"""Inextensible planar strip under prescribed winding, with clamped ends."""

import numpy as np
import motor as m
from flexure import E


def solve(degrees, n=540):
    # Rigid ends terminate at the round tabs. Segment rotations vary linearly.
    xy = np.array([m.point(t) for t in np.linspace(0.0046, 0.9979, n + 1)])
    dr = np.diff(xy, axis=0)
    ds = np.linalg.norm(dr, axis=1)
    theta = np.deg2rad(degrees)
    start = xy[0] * np.cos(theta) + xy[0, ::-1] * [1, -1] * np.sin(theta)
    delta = theta * ds / ds.sum()
    for i in range(60):
        phi = np.r_[-theta, delta.cumsum() - theta]
        mid = (phi[1:] + phi[:-1]) * 0.5
        step = dr * np.cos(mid[:, None]) + dr[:, ::-1] * [-1, 1] * np.sin(mid[:, None])
        pos = np.vstack([start, start + step.cumsum(0)])
        err = np.r_[phi[-1], pos[-1] - xy[-1]]
        arm = pos[-1] - pos[:-1] - step / 2
        J = np.vstack([np.ones(n), -arm[:, 1], arm[:, 0]])
        # Minimum strain energy for the linearized three endpoint constraints.
        new = ds * (J.T @ np.linalg.solve((J * ds) @ J.T, J @ delta - err))
        if np.linalg.norm(err) < 1e-8 and np.linalg.norm(new - delta) < 1e-10:
            break
        delta = new
    else:
        raise ArithmeticError("elastica did not converge")
    ei = E * m.H * m.W**3 / 12
    energy = ei / 2 * np.sum(delta**2 / ds)
    return pos, phi, float(energy), float(m.W / 2 * max(abs(delta / ds)))


def self_weight(path, modulus):
    """Out-of-plane sag, both ends fixed. Include twist as well as bending."""
    w, h = m.W, m.H
    p = (path[:-1] + path[1:]) / 2
    step = np.diff(path, axis=0)
    length = np.linalg.norm(step, axis=1)
    t = step / length[:, None]
    # Approximate rectangular-section torsion constant, isotropic Poisson ratio .38.
    gj = (
        modulus
        / (2 * 1.38)
        * h
        * w**3
        * (1 / 3 - 0.21 * w / h * (1 - w**4 / (12 * h**4)))
    )
    ei = modulus * w * h**3 / 12
    compliance = (
        np.eye(2) / ei + (1 / gj - 1 / ei) * t[:, :, None] * t[:, None, :]
    ) * length[:, None, None]
    # Cut the inner end free and restore its force and moments so its
    # rotation and displacement relative to the outer clamp vanish.
    influence = np.zeros((len(p), 2, 3))
    influence[:, :, 0] = p[:, ::-1] * [-1, 1]
    influence[:, :, 1:] = np.eye(2)
    weight = -9.81 * 1.25e-6 * w * h * length
    arm = p[:, ::-1] * [1, -1]
    moments = (arm * weight[:, None]).cumsum(axis=0) - weight.cumsum()[:, None] * arm
    ct = influence.transpose(0, 2, 1) @ compliance
    reaction = np.linalg.solve(
        (ct @ influence).sum(0), -np.einsum("nij,nj->i", ct, moments)
    )
    bending = moments + influence @ reaction
    change = np.einsum("nij,nj->ni", compliance, bending)
    angles = change.cumsum(0) - change / 2
    z = (angles * step[:, ::-1] * [1, -1]).sum(axis=1).cumsum()
    assert abs(z[-1]) < 1e-6
    return np.r_[0, z]


def characterize():
    tab = []
    gap = 100
    sag = 0
    strain = 0
    inertia = 0
    for deg in range(0, 341, 2):
        p, phi, u, s = solve(deg)
        a = solve(deg + 0.05)
        b = solve(deg - 0.05)
        rate = np.rad2deg((a[2] - b[2]) / 0.1)
        speed = np.rad2deg((a[0] - b[0]) / 0.1)
        ds = np.linalg.norm(np.diff(p, axis=0), axis=1)
        inertia = max(
            inertia, float(np.sum((speed[:-1] ** 2).sum(1) * ds) * m.W * m.H * 1.25e-12)
        )
        i, j = np.triu_indices(len(p), 45)
        gap = min(gap, float(np.linalg.norm(p[i] - p[j], axis=1).min() - m.W))
        sag = max(sag, float(abs(self_weight(p, E * 0.8)).max()))
        strain = max(strain, s)
        tab.append([deg, round(float(rate), 7), round(u, 7)])
    return dict(
        modulus_MPa=E,
        max_strain=strain,
        minimum_coil_gap_mm=gap,
        sag_mm_at_80pct_E=sag,
        free_length_mm=float(ds.sum()),
        effective_inertia_kg_m2=inertia,
        deg_mNm_mJ=tab,
    )
