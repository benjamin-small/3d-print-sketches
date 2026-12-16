"""Export or package the spring-powered bench."""

import motor as m
import export
import json, sys, zipfile
from pathlib import Path

root = m.HERE
export.ROOT = root
export.OUT = root / "print-files"
if __name__ == "__main__":
    if sys.argv[1] == "--pack":
        path = root / "orbit-v5-print-pack.zip"
        with zipfile.ZipFile(path, "w", zipfile.ZIP_DEFLATED) as z:
            for p in sorted(export.OUT.iterdir()):
                if p.suffix in (".stl", ".3mf"):
                    z.write(p, p.name)
            for name in (
                "README.md",
                "verification.json",
                "simulation.json",
                "slicing.json",
                "intersections.json",
                "preview.png",
                "clearances.json",
                "backlash.json",
                "stack.svg",
            ):
                z.write(root / name, name)
            for name in (
                "README.md",
                "Orbit-v5-first-plate.3mf",
                "first-plate.json",
                "first-plate.png",
            ):
                z.write(root / "petg" / name, "petg/" + name)
            for name in ("README.md", "fit-guide.svg"):
                z.write(root.parent / "bench" / name, "bench/" + name)
            z.write(root.parents[1] / "LICENSE", "LICENSE")
        (root / "orbit-print-pack.zip").write_bytes(path.read_bytes())
    else:
        export.export(Path(sys.argv[1]))
        path = root / "verification.json"
        path.write_text(
            json.dumps({**json.loads(path.read_text()), "revision": 5}, indent=2) + "\n"
        )
