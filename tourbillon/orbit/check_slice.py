"""Local Bambu Studio CLI checks only. Discard machine output after inspection."""

import json
from pathlib import Path
import subprocess
import tempfile
from walls import longest
from tip_check import PINIONS, measure

ROOT = Path(__file__).resolve().parent
APP = Path("/Applications/BambuStudio.app/Contents")
BBL = APP / "Resources/profiles/BBL"
MACHINE = "Bambu Lab H3C 0.4 nozzle"
FILAMENT = "Bambu PETG Basic @BBL H3C"
PROCESS = "0.20mm Standard @BBL H3C"


def profile(kind, name):
    item = json.loads((BBL / kind / (name + ".json")).read_text())
    parent = item.pop("inherits", None)
    if parent:
        item = {**profile(kind, parent), **item}
    return item


def check(name, tmp, path=None):
    tmp.mkdir(exist_ok=True)
    path = path or ROOT / "print-files" / (name + ".3mf")
    process = profile("process", PROCESS)
    infill = "15%" if name in ("HeadDeck", "MotorDeck") else "95%"
    process.update(
        wall_loops="4",
        sparse_infill_pattern="grid",
        sparse_infill_density=infill,
        curr_bed_type="Textured PEI Plate",
        enable_support="0",
        brim_type="no_brim",
        outer_wall_speed=["50"] * len(process["outer_wall_speed"]),
    )
    for kind, item in [
        ("process", process),
        ("machine", profile("machine", MACHINE)),
        ("filament", profile("filament", FILAMENT)),
    ]:
        (tmp / (kind + ".json")).write_text(json.dumps(item))
    args = [
        str(APP / "MacOS/BambuStudio"),
        "--datadir",
        str(tmp / "prefs"),
        "--debug",
        "2",
        "--load-settings",
        "machine.json;process.json",
        "--load-filaments",
        "filament.json",
        "--slice",
        "0",
        "--orient",
        "0",
        "--arrange",
        "1",
        "--outputdir",
        str(tmp),
        "--export-settings",
        "resolved.json",
        str(path),
    ]
    proc = subprocess.run(
        args, cwd=tmp, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True
    )
    (tmp / "output.txt").write_text(proc.stdout)
    proc.check_returncode()
    stats = json.loads((tmp / "result.json").read_text())
    settings = json.loads((tmp / "resolved.json").read_text())
    (plate,) = stats["sliced_plates"]
    (obj,) = plate["objects"]
    if (
        plate["warning_message"]
        or stats["return_code"]
        or settings["enable_support"] != "0"
        or settings["printer_model"] != "Bambu Lab H3C"
        or settings["printer_settings_id"] != MACHINE
        or settings["print_settings_id"] != PROCESS
        or settings["filament_settings_id"] != [FILAMENT]
        or settings["nozzle_diameter"] != ["0.4"]
        or settings["nozzle_volume_type"] != ["Standard"]
        or settings["filament_type"] != ["PETG"]
        or settings["curr_bed_type"] != "Textured PEI Plate"
        or settings["sparse_infill_density"] != infill
        or settings["sparse_infill_pattern"] != "grid"
        or settings["wall_generator"] != "classic"
        or settings["outer_wall_speed"][0] != "50"
        or settings["brim_type"] != "no_brim"
        or stats["wall_loops"] != 4
        or settings["layer_height"] != "0.2"
    ):
        raise ValueError((name, plate["warning_message"], proc.stdout[-400:]))
    layers = 0
    outer = []
    for line in (tmp / "plate_1.gcode").open():
        if line.startswith("; CHANGE_LAYER"):
            layers += 1
            outer.append(0)
        elif line.startswith("; FEATURE: Outer wall"):
            outer[-1] += 1
    if layers != round(obj["bbox"]["height"] / 0.2) or min(outer) == 0:
        raise ValueError((name, layers, obj["bbox"], min(outer)))
    checks = {}
    if name in PINIONS:
        checks["radial_tip_error"] = measure(
            name, tmp / "plate_1.gcode", settings, layers
        )
    if name in ("Mainspring", "Spring"):
        runs = longest(tmp / "plate_1.gcode")
        if len(runs) != layers or min(runs) < (1800 if name == "Mainspring" else 1150):
            raise ValueError((name, runs))
        checks["min_continuous_outer_mm"] = min(runs)
    return dict(
        **checks,
        grams=round(plate["filaments"][0]["main_used_g"], 2),
        seconds=round(plate["total_predication"]),
        layers=layers,
        min_outer_wall_sections=min(outer),
        infill=infill,
        warning=plate["warning_message"],
    )


if __name__ == "__main__":
    data = dict(
        machine=MACHINE,
        filament=FILAMENT,
        process=PROCESS,
        wall_loops=4,
        sparse_infill_pattern="grid",
        wall_generator="classic",
        plate="Textured PEI Plate",
        outer_speed_mm_s=50,
        support=False,
        brim=False,
        parts={},
    )
    for path in sorted((ROOT / "print-files").glob("*.3mf")):
        with tempfile.TemporaryDirectory() as d:
            result = check(path.stem, Path(d))
            data["parts"][path.stem] = result
            print(path.stem, result, flush=True)
    (ROOT / "slicing.json").write_text(json.dumps(data, indent=2) + "\n")
