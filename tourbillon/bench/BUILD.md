# Rebuild the gravity bench on macOS

The working source is in this directory. The FreeCAD document stores solids and expression-driven inspection poses. Use the source for dimensional changes. The spring in FreeCAD is relaxed, and the angles are independent. Use the separate three-dimensional replay to see it under load.

From this directory, with the repository's Python 3.14 environment already set up, run the following. The build replaces this revision's files. Preserve earlier revisions separately when changing the geometry.

```sh
work=$(mktemp -d)
fc=/Applications/FreeCAD.app/Contents/Resources
py=../../.venv/bin/python
"$py" -m venv "$work/physics"
sim="$work/physics/bin/python"
"$sim" -m pip install -r ../requirements.txt
PYTHONPATH="$fc/lib" "$fc/bin/python" cad.py "$work/geometry.json"
"$py" export.py "$work/geometry.json"
"$py" check_slice.py
"$sim" dynamics.py "$work/geometry.json"
PYTHONPATH="$fc/lib" "$fc/bin/python" inspect_solids.py
"$sim" deform.py "$work/geometry.json" "$work/meshes.json"
cp motion.json ../viewer/{template.html,bundle.cjs,drive.js,viewer.js} "$work/"
(
  cd "$work" || exit 1
  npm install --ignore-scripts --no-audit --no-fund three@0.180.0 esbuild@0.25.10
  node bundle.cjs
)
open "$work/Escapement.html"
```

The CAD scripts use FreeCAD 26.3's embedded interpreter from a terminal. Bambu Studio's CLI runs on each 3MF separately, using temporary directories for local toolpaths. No printer connection is required. The CLI configuration and report are specific to the installed X1 Carbon, PETG Basic and 0.20 Standard profiles. The masses in slicing.json feed the polar inertia calculation. Rerun the dynamics after changing any part or process.

After verifying the preview, guide, settings and dimensions, refresh preview.png and fit-guide.svg if needed and run `../../.venv/bin/python export.py --pack`. Run the test commands in [TESTING.md](../../TESTING.md) from the repository root.

## Mechanical assumptions

- [623 bearing dimensions](https://pinonario.com/en/bearings/623/) are 3 × 10 × 4 mm. Confirm the supplied inner ring accepts the spacer without touching the shield. The CAD bearing annuli represent the envelopes. Screw shanks represent nominal pilot engagement, with threads omitted.
- The elastic calculation uses a rectangular beam with a trial 1.8 GPa modulus, Poisson ratio 0.38 and 1.25 g/cm³ density. The stiffness sweep is an engineering assumption. [Bambu's filament guide](https://cdn1.bambulab.com/filament/filament-guide/wksdyyzd8n9/filament-guide-en.pdf) illustrates variation across materials. The assumed value is not a measurement of the Basic roll.
- The flexure calculation integrates small-angle bending with fixed center and outer clamp, then estimates vertical bending and twist under distributed weight. It omits root stress concentration, residual stress, thermal changes and fatigue. The replay uses this displacement field on the CAD vertices. The exploded view is illustrative.
- Motion is planar, with fixed hinge axes and round contacts at matching elevations. The constant line radius reflects hanging load and guide inertia to the drum. The line and weight are drawn from the calculated payout. No line elasticity, crossed wraps, shaft tilt, adhesive properties or bearing stiction measurements are included. The drive-off test sets applied torque to zero and retains the reflected inertia.
- The solver checks the full contact sequence at every step, combining consecutive impacts on the same pin and pallet. Six startup intervals are discarded. Sampled checks additionally measure settled contact in the 16-second trace. The solid-intersection pass omits simultaneous intended working contacts after the neutral check. No finite sample proves continuous noninterference.
