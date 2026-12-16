# Rebuild Reserve 04

Use the repository Python 3.14 environment with developer dependencies installed. Run from this folder with FreeCAD and Bambu Studio available locally, as for [Gravity](../bench/BUILD.md). Keep that source tree beside this one. Generation rebuilds the shared geometry in a temporary directory.

```sh
work=$(mktemp -d)
fc=/Applications/FreeCAD.app/Contents/Resources
py=../../.venv/bin/python
"$py" -m venv "$work/physics"
sim="$work/physics/bin/python"
"$sim" -m pip install -r ../requirements.txt
PYTHONPATH="$fc/lib" "$fc/bin/python" assembly.py "$work/cad.json"
PYTHONPATH="$fc/lib" "$fc/bin/python" gauge.py "$work/cad.json"
"$py" release.py "$work/cad.json"
"$py" check_slice.py
"$sim" simulate.py "$work/cad.json"
"$sim" backlash.py
"$py" check_fit.py
PYTHONPATH="$fc/lib" "$fc/bin/python" inspect_motor.py
"$py" playback.py "$work/cad.json" "$work/meshes.json"
cp motion.json viewer/* ../viewer/bundle.cjs "$work/"
(
  cd "$work" || exit 1
  npm install --ignore-scripts --no-audit --no-fund three@0.180.0 esbuild@0.25.10
  node bundle.cjs
  mv Escapement.html Reserve.html
)
open "$work/Reserve.html"
```

Check the replay, stack.svg, photos or previews, fit assumptions, slicer reports and instructions. Refresh preview.png as needed before running `../../.venv/bin/python release.py --pack`. Run the tests in [TESTING.md](../../TESTING.md). The shared [instructions](../bench/README.md) and [fit guide](../bench/fit-guide.svg) ship in the pack's bench folder.

## Model and evidence

- motor.py contains the nominal dimensions. teeth.py uses a 1.2 module, 22.5° pressure angle and 0.13 mm total circular thinning per tooth. The six straight segments on each involute flank also define the print geometry. check_fit.py uses polygon intersections through a full pitch, including both signs of 0.09 mm pitch travel at nominal and ±0.15 mm spacing. The theoretical contact ratio uses the base circles. This does not certify a particular printer's backlash.
- The FreeCAD Controls angles are independent inspection poses. With a 14 mm PinLift, turn ArborAngle from 0 to −320°, then set PinLift to 0. In a run, for drive travel d, DriverAngle is d, ArborAngle is d − 320°, TransmissionAngle is −10.5d and EscapeAngle is 42° + 99.75d, modulo 360°. The CAD ribbons are relaxed. Use the viewer for actual deformation. inspect_motor.py uses a neutral solid check plus sampled motion. It excludes working pin contacts, clamped flexures, repeated coaxial checks and repeated gear envelopes where the profiles are checked separately.
- elastic.py minimizes bending energy for 540 inextensible segments at prescribed end poses. The reflected spiral winds open. A numerical energy derivative gives torque in a 2° lookup table. The 1.8 GPa bending modulus and 1.25 g/cm³ density are assumptions. Self-weight sag uses a separate linearized vertical model. The model omits stress concentrations, buckling, thermal relaxation and fatigue.
- simulate.py reflects both sliced gear inertias to the escape axis, applies the variable spring torque times assumed efficiency divided by ratio, and integrates the shared MuJoCo pin contacts at 0.25 ms or half step. An initial balance displacement supplies the start. Loss is nominally 0.020 mN·m per axis. Four seconds without another catch ends a run. Each motion sample has the wheel, pallet, balance and remaining wind in degrees at 40 Hz. The browser interpolates those samples and 5° spring poses, with a separate six-second manual winding illustration. Only display meshes use 0.012 mm simplification.
- backlash.py integrates the driver and transfer separately. Each gear contact is approximated by a piecewise linear tangential spring and damper with a clearance zone and reverse flank. Nominal mesh stiffness is 100 N/mm, damping 25 N·s/m and backlash 0.38 mm. Each forward mesh has an estimated efficiency equal to the square root of 0.8. Teeth start seated. These are sensitivity tests, not measurements of printed gears. The clutch is treated as locked during a run. Its pickup shock and accidental release are unmodeled.
- Toolpaths stay in temporary directories. walls.py reads positive extrusion on linear and circular moves to check continuity. The tests exercise files and recorded evidence, without a live printer.
