# Rebuild Orbit 05 on macOS

Start in this directory. Keep the shared bench and viewer sources beside it. The scripts regenerate this revision in place. Use the repository's Python 3.14 environment, FreeCAD 26.3, Bambu Studio with the bundled H3C profiles, the Clang command line tools, Node and npm.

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
"$py" proof.py
"$py" draw_proof.py
"$py" check_fit.py
PYTHONPATH="$fc/lib" "$fc/bin/python" inspect_cage.py
sh setup.sh "$sim" "$work"
"$sim" simulate.py "$work"
"$sim" backlash.py "$work" "$work"
"$py" playback.py "$work/cad.json" "$work/meshes.json"
cp viewer/* ../viewer/bundle.cjs "$work/"
(
  cd "$work" || exit 1
  npm install --ignore-scripts --no-audit --no-fund three@0.180.0 esbuild@0.25.10
  node bundle.cjs
  mv Escapement.html Orbit.html
)
open "$work/Orbit.html"
```

Review the replay, fit, slices and simulation reports. Refresh README.md, stack.svg and preview.png for any changes. Use `../../.venv/bin/python release.py --pack` and run the commands in [TESTING.md](../../TESTING.md). The identical revision and generic print packs include model geometry, instructions, fit chart and evidence. The native CAD file, simulation trace and standalone replay are separate.

The original simulation and trace use the X1 Carbon reference masses at the `orbit-v5-printable` tag. The updated slicer reports and print instructions use the H3C 0.4 mm standard-flow profile. To reproduce the original dynamics exactly, use the tagged revision. Running the whole pipeline above will calculate a new simulation using the H3C estimates. For a print-only recheck of existing geometry, run check_slice.py, proof.py and draw_proof.py, review the two reports, then repackage.

## CAD and motion

- motor.py sets the revision dimensions. The shared balance spring width is changed only in the Orbit process before building the bench. In the saved document, Controls contains independent pose variables. With PinLift at 14 mm move ArborAngle from 0 to −320° then return PinLift to zero. For forward driver travel d, use DriverAngle = d, ArborAngle = d − 320°, TransmissionAngle = −10.5d, CageAngle = 66.5d and EscapeAngle = 42° + 432.25d modulo 360°. The last angle is relative to the cage.
- The 22.5° involutes use module 1.2 on the two drive pairs and 1.1975 on the orbiting pair. check_fit.py samples a full tooth pitch at three center spacings including ±0.15 mm and with ±0.09 mm additional pitch travel. inspect_cage.py checks the saved solids and the assembled pose, then samples selected pairs across winding and the run. It skips repeated coaxial pairs, separately tested gear meshes, flexure deformation and intentional pin contacts. These samples can miss interference.
- elastic.py solves the planar bending of a clamped 540-segment inextensible ribbon. Torque comes from a numerical energy derivative every 2°. The 340° numerical sweep provides interpolation margin. The intended maximum is 320°. Gravity sag uses a separate linear approximation. Material response is elastic and uniform. The display meshes for both springs use a 0.012 mm simplification tolerance. Mainspring display cross sections interpolate between solved 5° poses.
- The dynamics use sliced masses and CAD polar moments, with solid steel estimates for hardware. The bearing loss, damping and 1.8 GPa bending modulus are estimates. MuJoCo integrates four nested hinges with the carrier rotating around its own center. The nominal model reflects the gear inertias, couples escape angle to carrier angle by a joint constraint and applies the motor torque after assumed losses. Relative escape speed is 6.5 times carrier speed. In the laboratory frame it is 7.5 times. No rotation speed is prescribed. The balance starts at 10.7° with zero speed. Round pins have sphere contacts in the working plane. The lever jaws use boxes.
- solver.c advances MuJoCo at 0.4 ms nominally. The half-step comparison uses 0.2 ms. The run ends after five seconds without a new catch. Repeated touches on the same pin and side are grouped. trace.npz contains angles at 25 Hz in degrees, ordered cage, relative escape wheel, lever, balance, remaining wind. Each hit contains elapsed seconds, zero-based pin index and side (+1 right). The browser interpolates this nominal trace after an illustrative six-second wind. Playback speed and camera changes have no influence on the solver.
- backlash.py replaces the joint constraint with force coupling. Separate driver and transfer inertias integrate with three compliant meshes, 100 N/mm tangential stiffness, 25 N·s/m damping, clearance and a reverse flank. The model assumes initially seated teeth and a locked clutch. It does not simulate pin insertion shock, detailed flank contact or accidental disengagement. The 0.38 mm runs include full depletion at nominal power and two combined adverse trials. Two additional 200-second samples check a smaller step and wider clearance.
- Each 3MF is sliced in a temporary directory. walls.py reads the temporary extrusion paths. No machine output is distributed. Recompute inertia and dynamics after geometry or slicing changes. The offline viewer embeds its assets and does not require a server.

The optional first plate sits under petg/ so it cannot be mistaken for a production part in print-files/. proof.py reuses three production meshes, creates the three test pairs from teeth.py, checks bed spacing and runs the same slicer settings. draw_proof.py draws the map. tip_check.py estimates radial extent by sampling outer-wall extrusion moves and adding half the nominal line width. It fits the tooth phase independently of slicer rotation. The radial screen cannot detect every error in tooth shape.
