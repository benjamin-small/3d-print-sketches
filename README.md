# 3D print sketches

This repository provides printable 3D designs, with source files, model exports,
and notes for rebuilding them.

My daughter loves diamond art and asked me to design a sorting tray for her. That request started this collection and its first project, the diamond art tray.

## Projects

| Project | Description |
|---|---|
| [Diamond art tray](diamond-art-tray/README.md) | A sorting tray with 14 valleys, a flat rear shelf, a pouring spout with a tapered stopper, and a sliding lid. |
| [Sweater LED battery holder](sweater-battery/README.md) | Two CR2032 cells and a slide switch in a screw-closed PETG case. [Build log](sweater-battery/BUILD-LOG.md) and [print pack](sweater-battery/sweater-v2-print-pack.zip). |
| [Train track](train-track/README.md) | A 200 mm straight with a fit-test coupon, sized from caliper measurements to connect to a lime-green curved toy-train track piece. |
| [Orbit v5](tourbillon/orbit/README.md) | Rotating tourbillon with a printed spring and clutch. Printable prototype. [PETG first plate](tourbillon/orbit/petg/README.md). [FreeCAD](tourbillon/orbit/Orbit-v5.FCStd), [print pack](tourbillon/orbit/orbit-v5-print-pack.zip) and [rebuild](tourbillon/orbit/BUILD.md). |
| [Reserve v4](tourbillon/reserve/README.md) | Integrated spring motor, manual pin clutch and 99.75∶1 gear train. [Print pack](tourbillon/reserve/reserve-v4-print-pack.zip) and [rebuild instructions](tourbillon/reserve/BUILD.md). |
| [Windup v3](tourbillon/mainspring/README.md) | Stationary escapement powered by a printable PETG mainspring with a removable cord drive. [Print pack](tourbillon/mainspring/windup-v3-print-pack.zip) and [build instructions](tourbillon/mainspring/BUILD.md). |
| [Gravity bench v2](tourbillon/bench/README.md) | Stationary escapement with a PETG spiral spring, 623 bearings, pulley and falling-weight drive. [Print pack](tourbillon/bench/bench-v2-print-pack.zip) and [build instructions](tourbillon/bench/BUILD.md). |
| [Tourbillon study 1](tourbillon/README.md) | Stationary pin-wheel escapement with an editable FreeCAD assembly and a torque-driven MuJoCo simulation. Pre-print study. |

The current tray has 3 mm-wide valley bottoms and ridges that are 1 mm tall and 1.5 mm wide at the base. Rounded ridge shoulders and a gentle ramp from the rear shelf are intended to help the drills shuffle and settle flat-side down. Its footprint is 164 × 67.8 mm.

![Diamond art tray preview](diamond-art-tray/tray-preview.png)

Download the [revision 7 print pack](diamond-art-tray/diamond-art-tray-v7-print-pack.zip) for STL and model-only 3MF files to import into Bambu Studio. The [project README](diamond-art-tray/README.md) contains assembly instructions, fit-test parts, dimensions, and build commands.

The tray and track pass digital geometry and clearance checks. Their physical print fit and Bambu Studio slicing are still unverified. Gravity, Windup, Reserve and Orbit have been sliced in Bambu Studio and remain physically untested.

Each design lives in its own subdirectory so its source, documentation, previews, and printable files stay together.

## Setup and usage

Use **Python 3.14** to rebuild the CAD or run tests. From the repository root:

```sh
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements-dev.txt
.venv/bin/python -m coverage run -m unittest discover -s tests -v
.venv/bin/python -m coverage report
```

To regenerate the tray, run `../.venv/bin/python build_tray.py` from
`diamond-art-tray/`. To regenerate the train track, run
`../.venv/bin/python build_track.py` from `train-track/`. This replaces the current exports and print packs; tests
build into temporary directories. Downloading and importing the existing print
pack does not require Python.

See [testing and coverage](TESTING.md), [configuration](CONFIGURATION.md),
[contributing](CONTRIBUTING.md), and [revision policy](docs/releases.md).

## License

Source, design files, model exports, previews, and documentation are available
under the [MIT license](LICENSE). Include the license when redistributing them.
