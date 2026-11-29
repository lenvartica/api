"""Stage application modules and templates for Cloudflare."""

from pathlib import Path
import shutil
import sys

ROOT = Path(__file__).resolve().parent.parent
DEST = ROOT / "worker_src"

REQUIRED = [
    ROOT / "config",
    ROOT / "hub",
    ROOT / "worker.py",
]

for path in REQUIRED:
    if not path.exists():
        print(f"ERROR: Required project path is missing: {path}")
        sys.exit(1)

DEST.mkdir(parents=True, exist_ok=True)

for name in ["config", "hub"]:
    source_dir = ROOT / name
    destination_dir = DEST / name

    if destination_dir.exists():
        shutil.rmtree(destination_dir)

    for source in source_dir.rglob("*"):
        if not source.is_file():
            continue

        if "__pycache__" in source.parts:
            continue

        if source.name == "tests.py":
            continue

        if source.suffix not in {".py", ".html"}:
            continue

        relative = source.relative_to(ROOT)
        output = DEST / relative

        output.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(source, output)

shutil.copy2(ROOT / "worker.py", DEST / "worker.py")

print("=" * 50)
print("CLOUDFLARE BUILD STAGING COMPLETE")
print(f"Source directory: {DEST}")
print("=" * 50)