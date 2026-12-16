# Rebuild Windup 03

Use the repository Python 3.14 environment and installed FreeCAD and Bambu Studio apps as for [Gravity](../bench/BUILD.md). Run from this directory. The bench modules are shared. The original assembly is rebuilt under a temporary directory and its guide components are removed in memory.

```sh
work=$(mktemp -d)
fc=/Applications/FreeCAD.app/Contents/Resources
py=../../.venv/bin/python
"$py" -m venv "$work/physics"
sim="$work/physics/bin/python"
"$sim" -m pip install -r ../requirements.txt
PYTHONPATH="$fc/lib" "$fc/bin/python" assembly.py "$work/cad.json"
"$py" release.py "$work/cad.json"
"$py" check_slice.py
"$sim" simulate.py "$work/cad.json"
PYTHONPATH="$fc/lib" "$fc/bin/python" inspect_motor.py
"$py" playback.py "$work/cad.json" "$work/meshes.json"
cp motion.json viewer/* ../viewer/bundle.cjs "$work/"
(
  cd "$work" || exit 1
  npm install --ignore-scripts --no-audit --no-fund three@0.180.0 esbuild@0.25.10
  node bundle.cjs
  mv Escapement.html Windup.html
)
open "$work/Windup.html"
```

After checking the playback, update preview.png and layout.svg as needed. Run `../../.venv/bin/python release.py --pack` and the repository tests. The pack contains a copy of the shared instructions under bench/. In the repository the corresponding files are [the manual](../bench/README.md) and [the fit guide](../bench/fit-guide.svg).

Edit motor.py and assembly.py for geometry. FreeCAD's Controls angles are independent rigid inspection poses. The spring solids stay relaxed. ReelAngle = −100° locates the winding pin. Use the replay for loaded shapes. Only display meshes use 0.012 mm simplification. The cord is schematic, including the path to the anchors. The removable pin is out during operation.

## Calculations

- elastic.py minimizes bending energy over 540 inextensible segments with prescribed end rotations and positions. It takes the torque from the numerical derivative of energy, samples a 2° table, and estimates vertical sag using the bent centerline. Sag is a separate linear approximation. It ignores bending and twist coupling under preload. The effective inertia uses the largest sampled distributed inertia plus the hub estimate.
- simulate.py steps the motor and the MuJoCo escapement together every 0.25 ms. Tension acts only for positive extension and is clipped at zero. The nominal line uses 1000 N/m stiffness and 0.45 N·s/m damping with initial extension chosen to balance the spring. Both are trial parameters. The 80.15 mm and 12.15 mm radii include half the line diameter. No constant drive torque or prescribed wheel speed is applied. The balance starts displaced. Line slack is a scalar length, without lateral dynamics.
- The working interval is 16 s. Catches must alternate in pin order and continue to the end of that interval. The separate 32 s run records the eventual stop. Each motion.json sample contains wheel, lever, balance, remaining wind in degrees and tension in newtons. The browser interpolates the actual traces and 5° deformation samples. See simulation.json for the sensitivity runs.
- inspect_motor.py checks static fit and sampled rigid clearances except intended working contacts and fixed clamps already checked at rest. walls.py estimates uninterrupted outer paths from linear and circular extrusion moves in the temporary local slices. Slicing never contacts a printer.
