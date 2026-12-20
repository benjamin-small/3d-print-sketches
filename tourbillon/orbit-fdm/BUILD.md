# Reproduce Orbit F1

Start here in the printed branch. Use the repository Python 3.14 virtual environment, the installed FreeCAD macOS Python runtime, Bambu Studio with bundled H3C profiles, Clang, and Node with npm. All temporary solver and slicer files belong outside the repository. Keep the v5 and bench modules alongside this directory.

```sh
work=$(mktemp -d)
fc=/Applications/FreeCAD.app/Contents/Resources
py=../../.venv/bin/python
PYTHONPATH="$fc/lib" "$fc/bin/python" -c 'import model; model.build()' "$work/parts.json"
"$py" build.py "$work/parts.json"
"$py" split_trials.py
"$py" check.py "$work/parts.json"
"$py" guide.py
"$py" inertia.py "$work/parts.json"
"$py" -m venv "$work/physics"
sim="$work/physics/bin/python"
"$sim" -m pip install -r ../requirements.txt
(cd ../orbit && sh setup.sh "$sim" "$work")
"$sim" study.py "$work"
"$py" replay.py "$work"
(cd "$work/view" && npm install --ignore-scripts --no-audit --no-fund three@0.180.0 esbuild@0.25.10 && node bundle.cjs && mv Escapement.html Orbit-F1.html)
```

Review the offline replay in the view directory. Update preview.png from the assembly camera, review the slice estimates, simulation cases, clearances, and instructions, then run the packager and tests.

```sh
"$py" pack.py
(cd ../.. && .venv/bin/python -m coverage run -m unittest discover -s tests -v && .venv/bin/python -m coverage report)
```

FreeCAD stores the relaxed assembly as separate solids. The mesh export is in local coordinates for replay. build.py flips Lever, Impulse and Clutch for the bed. Only Deck uses the low-infill profile. The diagram uses the same meshes as the trials. The v5 tooth-tip slicer check and continuous-path thresholds are specific to v5 and excluded here. F1 checks support angles, mesh connectivity, slicing, layer coverage and resolved profile. check.py uses the original involutes at the new tooth counts. If tooth counts or height change, update the ratio in study.py, replay inputs, viewer and check.py together. The v5 backlash solver hardcodes v5 radii and must stay disabled for F1.

The recorded trajectory is the 270° case with 0.16 assumed thrust friction and 0.4 ms steps. The order of the four friction torques in simulation.json is cage, escape, lever and balance. Inertia uses the polar mass moment about each local axis scaled by estimated mass. The attached hub and loose sleeve are approximations. The initial phase is a manually started trial. Numerical and physical uncertainties are described in README.md.
