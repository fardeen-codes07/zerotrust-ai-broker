"""Remove only Python bytecode caches created under broker/."""
from pathlib import Path
import shutil

ROOT = Path(__file__).resolve().parent
for path in ROOT.rglob("__pycache__"):
    if path.is_dir():
        shutil.rmtree(path)
for path in ROOT.rglob("*.pyc"):
    if path.is_file():
        path.unlink()
print("Removed broker Python bytecode caches.")
