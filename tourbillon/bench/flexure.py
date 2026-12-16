"""Small-deflection curved-beam calculation. Units N, mm and radians."""

import numpy as np
import fit as f

E = 1800.0  # nominal trial modulus in MPa, bracketed in the dynamics runs


def compliance(n=720):
    # End blends belong to the rigid hub/anchor. Integrate between their edges.
    xy = np.array([f.spiral(t) for t in np.linspace(0.009, 0.995, n + 1)])
    mid = (xy[1:] + xy[:-1]) / 2
    dr = np.diff(xy, axis=0)
    ds = np.linalg.norm(dr, axis=1)
    w, h = f.WIDTH, f.HEIGHT
    ei = E * h * w**3 / 12
    # Moment at point (x,y) for loads (Fx,Fy,T) referred to the hub axis.
    matrix = np.column_stack((mid[:, 1], -mid[:, 0], np.ones(n)))
    c = matrix.T @ (matrix * (ds / ei)[:, None])
    loads = np.linalg.solve(c, [0, 0, 1])
    curvature = matrix @ loads / ei
    rotation = 1 - np.r_[0, np.cumsum(curvature * ds)]
    # Integrate the change in the local tangent from the moving hub outwards.
    rv = dr * ((rotation[:-1] + rotation[1:]) / 2)[:, None]
    offsets = np.vstack([xy[0], xy[0] + rv.cumsum(axis=0)])[:, ::-1] * [-1, 1]
    assert np.linalg.norm(offsets[-1]) < 1e-6
    # Additional effective polar inertia of the ribbon for one rad/s.
    inertia = np.sum((offsets[:-1] ** 2).sum(axis=1) * ds) * w * h * 1.25e-12
    # Conservative geometry check over the whole bank range, ignoring neighbours
    # within 1/3 of a turn when comparing different coils.
    min_sep = 100
    for angle in np.linspace(-0.36, 0.36, 13):
        pts = xy + offsets * angle
        ii, jj = np.triu_indices(len(pts), n // 9)
        min_sep = min(
            min_sep, float(np.linalg.norm(pts[ii] - pts[jj], axis=1).min() - w)
        )
    props = dict(
        stiffness_Nm_rad=float(loads[-1] * 0.001),
        effective_inertia_kg_m2=float(inertia),
        free_length_mm=float(ds.sum()),
        max_strain_at_20deg=float(max(abs(curvature)) * w / 2 * np.radians(20)),
        minimum_coil_gap_mm=min_sep,
        modulus_MPa=E,
    )
    props["sag_mm_at_80pct_E"] = float(abs(self_weight(xy, 0.8 * E)).max())
    props["sag_mm"] = float(abs(self_weight(xy, E)).max())
    assert props["sag_mm_at_80pct_E"] < 4
    return props, xy, offsets


def self_weight(path, modulus):
    """Out-of-plane sag, both ends fixed. Include twist as well as bending."""
    w, h = f.WIDTH, f.HEIGHT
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
