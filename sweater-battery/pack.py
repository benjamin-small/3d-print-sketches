"""Bundle the reviewed plate and build instructions, checking slice provenance."""
import hashlib
import json
from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED


def pack(root):
    models = root / "print-files"
    plate = models / "sweater-v2.3mf"
    with ZipFile(plate) as archive:
        digest = hashlib.sha256(archive.read("3D/3dmodel.model")).hexdigest()
    sample = models / "switch-fit.3mf"
    with ZipFile(sample) as archive:
        sample_digest = hashlib.sha256(archive.read("3D/3dmodel.model")).hexdigest()
    files = [sample, root / "README.md", root / "BUILD-LOG.md", root / "assembly.png", plate,
             models / "Tray.stl", models / "Cover.stl", models / "Insulator_print_four.stl"]
    for name in ("verification.json", "slicing.json"):
        report = root / name
        data = json.loads(report.read_text())
        if data["model_xml_sha256"] != digest or data["sample_xml_sha256"] != sample_digest:
            raise ValueError(f"{name} belongs to a different model. Recheck before packing.")
        files.append(report)
    path = root / "sweater-v2-print-pack.zip"
    with ZipFile(path, "w", ZIP_DEFLATED) as archive:
        archive.write(root.parent / "LICENSE", "LICENSE")
        for item in files:
            archive.write(item, item.relative_to(root))
    (root / "sweater-print-pack.zip").write_bytes(path.read_bytes())


if __name__ == "__main__":
    pack(Path(__file__).resolve().parent)
