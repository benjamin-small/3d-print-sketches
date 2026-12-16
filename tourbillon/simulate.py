"""Three freely rotating bodies. Only the wheel receives external torque."""
import json
import math
from pathlib import Path
from statistics import mean

import mujoco as mj
import layout as L

ROOT = Path(__file__).resolve().parent
DT = 0.00025
DRIVE = 0.0001  # N m
SPRING = 0.000386  # N m/rad
FPS = 100


def model(dt, friction):
    # Spheres at equal height give the planar normal of two round posts.
    def post(name, x, y, r):
        return (f'<geom name="{name}" type="sphere" size="{r/1000}" '
                f'pos="{x/1000} {y/1000} 0"/>')

    def rotor(name, y, inertia, shapes, damping, stiffness=0):
        # Only polar inertia enters the fixed-axis dynamics.
        return f"""
        <body name="{name}" pos="0 {y/1000} 0">
          <inertial pos="0 0 0" mass="0.01" diaginertia="{inertia} {inertia} {inertia}"/>
          <joint type="hinge" axis="0 0 1" damping="{damping}" stiffness="{stiffness}"/>
          {shapes}
        </body>"""

    wheel = ''.join(post(f'pin{i}', x, y, L.PIN_R) for i, (x, y) in enumerate(L.pins()))
    lever = ''
    for side in (-1, 1):
        lever += post(f'pallet{side}', *L.pallet(side), L.PALLET_R)
        lever += (f'<geom name="jaw{side}" type="box" '
                  f'size="{L.FORK_WIDTH/2000} {L.FORK_LENGTH/2000} .001" '
                  f'pos="{side*L.FORK_X/1000} {L.FORK_Y/1000} 0"/>')
    balance = post('roller', 0, -L.ROLLER_OFFSET, L.ROLLER_R)
    return mj.MjModel.from_xml_string(f"""
    <mujoco>
      <option timestep="{dt}" cone="pyramidal" solver="PGS" iterations="50"/>
      <default><geom solref=".00065 1" solimp=".98 .999 .0001" friction="{friction}"/></default>
      <worldbody>
        {rotor("wheel", 0, 2e-6, wheel, 1e-7)}
        {rotor("lever", L.LEVER_Y, 5e-7, lever, 1e-7)}
        {rotor("balance", L.BALANCE_Y, 9e-6, balance, 6e-6, SPRING)}
      </worldbody>
    </mujoco>""")


def run(dt=DT, torque=DRIVE, friction=.08, duration=66, cut=None):
    m = model(dt, friction)
    d = mj.MjData(m)
    d.qpos[:] = list(map(math.radians, L.START))
    d.qfrc_applied[0] = torque
    names = [m.geom(i).name for i in range(m.ngeom)]
    hits, samples = [], []
    worst = 0
    for i in range(round(duration/dt)):
        if cut is not None and i == round(cut/dt):
            d.qfrc_applied[0] = 0
        if i % round(1/(dt*FPS)) == 0:
            samples.append([round(math.degrees(v), 5) for v in d.qpos])
        mj.mj_step(m, d)
        # Contacts refer to the beginning of the integrator step. Debounce
        # repeated impacts on the same pin without ignoring any side changes.
        for contact in d.contact:
            a, b = (names[j] for j in contact.geom)
            if b.startswith('pin'):
                a, b = b, a
            worst = max(worst, -contact.dist * 1000)
            if a.startswith('pin') and b.startswith('pallet'):
                pair = (int(a[3:]), int(b[6:]))
                if not hits or hits[-1][1:] != pair:
                    hits.append((i*dt, *pair))
            elif 'roller' not in (a, b) or not (a+b).count('jaw'):
                raise ValueError(f'Unexpected contact {a}, {b}')
    if abs(d.time-duration) > dt or any(d.warning.number):
        raise ValueError('Solver reset or warning')
    return hits, samples, round(worst, 5)


def summarize(hits, samples, penetration):
    # Right pin 0, left 3, right 14, left 2, ... in the CCW wheel frame.
    for i, (_, pin, side) in enumerate(hits):
        expected = (3*(i % 2) - i//2) % L.PINS
        if (pin, side) != (expected, (-1)**i):
            raise ValueError(f'Bad sequence at hit {i}: {hits[i]}')
    intervals = [b[0]-a[0] for a, b in zip(hits, hits[1:])][6:]
    peaks = [max(abs(row[2]) for row in samples[i:i+2*FPS])
             for i in range(6*FPS, len(samples)-2*FPS+1, 2*FPS)]
    if len(intervals) < 120 or min(intervals) < .32 or max(intervals) > .68:
        raise ValueError('Too few regular beats')
    if min(peaks) < .85*peaks[0] or penetration > .05:
        raise ValueError('Swing collapse or excess penetration')
    return dict(verified_intervals=len(intervals), mean_beat_s=round(mean(intervals), 6),
                min_beat_s=round(min(intervals), 6), max_beat_s=round(max(intervals), 6),
                peak_swing_deg=[min(peaks), max(peaks)], max_overlap_mm=penetration,
                max_lever_deg=max(abs(row[1]) for row in samples))


def main():
    report = {}
    for case, params in [('nominal', {}), ('half_step', dict(dt=DT/2)),
                         ('less_drive', dict(torque=.8*DRIVE)),
                         ('more_friction', dict(friction=.12))]:
        hits, samples, penetration = run(**params)
        report[case] = summarize(hits, samples, penetration)
        print(case, report[case], flush=True)
        if case == 'nominal':
            replay = dict(fps=FPS, angles=samples[:16*FPS],
                          hits=[[round(t, 6), pin, side] for t, pin, side in hits if t < 16])
    _, coast, _ = run(duration=18, cut=6)
    before = max(abs(s[2]) for s in coast[4*FPS:6*FPS])
    after = max(abs(s[2]) for s in coast[-2*FPS:])
    if after >= .5*before:
        raise ValueError('Drive removal did not reduce swing')
    report['drive_removed_at_6s'] = dict(before_deg=before, final_deg=after)
    (ROOT/'simulation.json').write_text(json.dumps(report, indent=2)+'\n')
    (ROOT/'motion.json').write_text(json.dumps(replay, separators=(',', ':'))+'\n')


if __name__ == '__main__':
    main()
