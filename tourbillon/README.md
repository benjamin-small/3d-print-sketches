# Tourbillon study 1 · Stationary escapement

[Orbit v5](orbit/README.md) carries the escapement and balance around a fixed sun gear. See the [FreeCAD assembly](orbit/Orbit-v5.FCStd) and [replay build](orbit/BUILD.md).

[Reserve v4](reserve/README.md) bolts the spring drive to the escapement and adds a pin clutch and two gear stages.

[Windup v3](mainspring/README.md) uses two printed spirals, one to drive the mechanism and one to regulate the balance. [Gravity v2](gravity/README.md) preserves the weight-driven version.

The [revision 2 gravity bench](bench/README.md) adds a printable spring, bearings and a drive to this initial study. See the [rebuild instructions](bench/BUILD.md) for the new assembly.

Open [Escapement.FCStd](Escapement.FCStd) in FreeCAD 26.3. Select **00 Motion and fits** in the tree. The three angle properties rotate the escape wheel, pallet lever and balance independently. Set **Lift** to 13 mm and switch to an axonometric view to separate the layers. Return Lift to zero for the working positions. Hide the balance rim with Space to inspect the fork.

The angle controls position rigid groups. They allow impossible positions. The separate browser replay follows the recorded simulation. Choose **Pallets** to see through the fork, **Next catch** to pause just after each impact, or **Exploded** to see the stack. Drag to orbit and scroll to zoom. Playback loops at 16 seconds.

## What moves

The 72 × 117 mm test plate locates three parallel axes at Y = 0, 30 and 45 mm. A 15-pin escape wheel turns counterclockwise. The two round pallets are 3½ pin pitches apart. The pin on the underside of the 60 mm balance stays in the fork slot as the balance swings. The advancing wheel pushes each pallet in turn and the lever passes energy to the balance. The lever remains coupled to the balance throughout the swing.

The CAD model has 31 solids. **Bore Radius**, **Pin Radius**, **Pallet Radius** and **Roller Radius** are editable in FreeCAD. The main profiles are generated solids. For changes that must reach both models, edit [layout.py](layout.py) and regenerate. Manual FreeCAD edits do not update the solver, and rebuilding replaces the saved document.

## Simulation and checks

[simulate.py](simulate.py) runs three hinged bodies in MuJoCo from rest with an initial 11.5° balance deflection, a 0.10 mN·m wheel torque and a 0.386 mN·m/rad angular spring. No angular speed is imposed. The simulation uses SI units. Round posts are represented by spheres in a common plane and fork jaws by boxes. Repeated contacts between the same pin and pallet count as a single catch.

Each driven run lasts 66 seconds. The interval check discards the first six intervals and requires at least 120 more in sequence. The [report](simulation.json) and [first 16 seconds of poses](motion.json) were generated with MuJoCo 4.1.0. Angles are in degrees, ordered wheel, lever, balance. A hit records seconds, zero-based pin number and side (+1 right, −1 left).

| Run | Verified intervals | Mean seconds per beat |
|---|---:|---:|
| 0.25 ms step, friction 0.08 | 125 | 0.504516 |
| 0.125 ms step | 125 | 0.503001 |
| 20% less torque | 129 | 0.489562 |
| Friction 0.12 | 128 | 0.491297 |

Cutting the drive at 6 seconds reduced peak swing from 11.94° in seconds 4–6 to 0.23° in seconds 16–18. Contact compliance allowed up to 0.024 mm of simulated overlap across the driven cases. The change in rate with load and friction matters for timekeeping.

[check_cad.py](check_cad.py) reopens the document, checks solid validity, tests the lift and bore expressions, then checks for unintended solid intersections at 160 poses spaced 0.1 seconds apart. The two working contact interfaces are checked separately at 100 samples per second by [the tests](../tests/test_escapement.py). Sampling can miss interference between poses.

## Rebuild on an Apple Silicon Mac

Run from this directory. The optional dynamics environment uses Python 3.14. FreeCAD uses its own bundled interpreter for the native CAD bindings. Run the CAD commands in a terminal outside the interactive FreeCAD process.

```sh
python3.14 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python simulate.py

fc=/Applications/FreeCAD.app/Contents/Resources
review=$(mktemp -d)
PYTHONPATH="$fc/lib" "$fc/bin/python" build_cad.py "$review/meshes.json"
PYTHONPATH="$fc/lib" "$fc/bin/python" check_cad.py
```

To rebuild the offline browser replay, continue in the same terminal with Node.js and npm installed. The temporary directory keeps the viewer dependencies outside the repository.

```sh
cp motion.json viewer/template.html viewer/viewer.js viewer/drive.js viewer/bundle.cjs "$review/"
(
  cd "$review" || exit 1
  npm install --ignore-scripts --no-audit --no-fund three@0.180.0 esbuild@0.25.10
  node bundle.cjs
)
open "$review/Escapement.html"
```

## Before printing

The spring is an ideal torsional constraint. Inertias and damping are estimates. The pivots have ideal axes, the banking posts are fixed, and only the working contacts are in the dynamics model. The bench still needs a physical spring and anchors, a drive connection, bearing and retention details, and measured friction and clearances. The rotating cage, fixed gear and hands come later. No STL, slicer check or physical print is part of this study.
