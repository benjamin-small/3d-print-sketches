"""Bundle the same geometry and evidence under both local release names."""

import zipfile
from pathlib import Path

root = Path(__file__).resolve().parent
path = root / "orbit-f1-print-pack.zip"
with zipfile.ZipFile(path, "w", zipfile.ZIP_DEFLATED) as archive:
    for p in sorted((root / "print-files").glob("*")):
        if p.suffix in (".stl", ".3mf"):
            archive.write(p, p.relative_to(root))
    for p in sorted(root.glob("*.3mf")):
        archive.write(p, p.name)
    for name in [
        "README.md",
        "verification.json",
        "simulation.json",
        "fit.json",
        "preview.png",
        "first-test.png",
    ]:
        archive.write(root / name, name)
    archive.write(root.parents[1] / "LICENSE", "LICENSE")
(root / "orbit-fdm-print-pack.zip").write_bytes(path.read_bytes())
