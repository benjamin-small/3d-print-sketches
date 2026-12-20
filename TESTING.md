# Testing

Use Python 3.14 from the repository root:

```sh
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements-dev.txt
.venv/bin/python -m coverage run -m unittest discover -s tests -v
.venv/bin/python -m coverage report
.venv/bin/python -m coverage xml
```

Measured on 2026-12-20 with Python 3.14 and coverage.py 7.16.2: **99.4%
statement coverage** of `diamond-art-tray/build_tray.py` and
`train-track/build_track.py` together (677 of 681 statements), with **47 passing
tests**. The terminal report rounds this to 99%. `.coveragerc` requires at least
95%; CI measures the same sources and uploads `coverage.xml`.
Re-run the commands and update this baseline when source or test scope changes.

## Test scope

- Regenerate all eight parts, including normalized print orientations, and run
  the builder's watertightness, winding, connectedness and build-volume checks.
- Verify revision 7's dimensions, 14 valley bottoms, 13 ridge heights, rounded
  shoulders and continuous shelf ramp.
- Check the full sampled lid-removal path, both stopper fits, vertical removal,
  closed-lid capture and small spout fixtures.
- Exercise STL and millimeter-unit core-3MF export/import, then independently
  validate committed exports and their verification report.
- Render previews, generate OpenSCAD and assemble both print-pack ZIPs. Check
  archive integrity, expected entries and byte equality with generated files.
- Reject disconnected solids, oversized or below-bed parts, lid collisions,
  wrong 3MF units and mismatched STL dimensions.

Generated test artifacts stay in temporary directories that are removed after
the suite. Tests read the published revision 7 files but do not rewrite them.

Sweater LED battery holder (`tests/test_sweater_holder.py`)

- Check cell and ring clearance, screw alignment, the measured switch body,
  wire exit and the fit sample against the full tray.
- Verify the exported models, saved slice hashes and print pack contents.
  The [build log](sweater-battery/BUILD-LOG.md) records physical feedback.

Train track (`tests/test_train_track.py`):

- Rebuild both parts and check they are single watertight bodies with the
  expected extents.
- Check knob and socket clearances: printed-to-printed, and printed against the
  caliper-measured green connector. Check that each knob catches on the socket
  lip when pulled 2 mm back out.
- Check that a seated joint has zero overlap and that pulling it 3 mm apart
  collides. Check end-to-end 180° symmetry and knob-left handedness.
- Run `main()` into a temporary directory and check the STL, millimeter 3MF,
  preview and identical print packs. Compare the committed exports with the
  committed report.

Tourbillon study 1 (`tests/test_escapement.py`)

- Check the FreeCAD archive, saved fit parameters, replay poses, contact order,
  pallet and fork clearances, stop clearance and saved simulation results.
- The default suite reads the committed files. Rebuilding the solids, sampling
  solid intersections and running fresh dynamics require the separate
  [FreeCAD and MuJoCo steps](tourbillon/README.md). The coverage gate measures
  the tray and track generators only.

Gravity bench revision 2 (`tests/test_bench.py`)

- Compare all eight STL and core 3MF meshes and their checksums, dimensions,
  volume, bed contact orientation, steep faces and packaged copies.
- Verify the recorded contact sequence, stop and fork clearance, spring
  calculations, interference report, slicer evidence and 14 simulation cases.
- The default suite reads saved artifacts. See the [bench build](tourbillon/bench/BUILD.md)
  to regenerate FreeCAD geometry, Bambu Studio slices and MuJoCo runs.

Windup revision 3 (`tests/test_windup.py`)

- Compare ten pairs of STL and core 3MF files, slicer reports, continuous spring
  perimeters, saved CAD and the two print packs. Confirm the Gravity archive
  and the seven shared STL meshes remain identical to revision 2.
- Check torque against stored energy, winding limits, cord travel, sampled
  contacts, 14 working trials, the unpowered control and the nominal run-down.
  See [Windup build](tourbillon/mainspring/BUILD.md) to regenerate the evidence.
  The suite does not measure the actual material, bearing friction or fatigue.

Reserve revision 4 (`tests/test_reserve.py`)

- Compare 19 meshes in both formats with recorded slices and pack contents.
  Check both gear stages, clutch travel, root clearances, spring energy,
  ratio, ordered contacts, runtime sensitivity and backlash runs.
- See [Reserve build](tourbillon/reserve/BUILD.md) to regenerate the evidence.
  The runtime checks use saved simulations. Actual runtime and clutch fit
  have not been measured.

Orbit revision 5 (`tests/test_orbit.py`)

- Compare all 24 STL and model-only 3MF pairs with the slicing evidence and both packs.
  Check cage and gear ratios, three tooth meshes, spring energy, clutch travel,
  the one-hour trace, contact order and the last catch of the stored trials.
  Verify the 11 separate solids in the PETG first plate, the shared coupon and
  spring volumes, and the recorded slicer coverage of all pinion tips.
- The standard tests read saved artifacts. Follow the [Orbit build](tourbillon/orbit/BUILD.md)
  to rerun FreeCAD, Bambu Studio and MuJoCo. The model has no physical test data.

## Limits

Coverage measures executed Python statements, not proof of printability or every
possible geometry configuration. The uncovered statements are two tray renderer guards for
off-screen/degenerate projected triangles and the two script entrypoints.
The suite executes `main()` directly, including rendering and packaging.

The tray and track tests cover their current default dimensions. They do not validate Bambu Studio or
OrcaSlicer import/slicing, printer settings, physical fit, warping, durability,
sorting performance, or an independent OpenSCAD render. Train-track checks
against the green piece use caliper measurements; the green knob's neck
position is assumed, not measured. These require separate
checks. `physical_print_tested` and `bambu_studio_slice_tested` remain false.

GitHub's `CAD tests` check runs this suite on Linux/Python 3.14 for pull requests
and pushes to `main`. CodeQL analyzes Python separately; it does not analyze the
generated OpenSCAD or establish mechanical safety.
