"""Build dist/block_sim-<version>.ankiaddon (double-click it to install in Anki).

    python3 tools/build.py
"""
import json
import os
import zipfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, "src", "block_sim")
version = json.load(open(os.path.join(SRC, "manifest.json")))["human_version"]
os.makedirs(os.path.join(ROOT, "dist"), exist_ok=True)
out = os.path.join(ROOT, "dist", f"block_sim-{version}.ankiaddon")
SKIP_DIRS = {"__pycache__", "user_files"}
with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as z:
    for dirpath, dirnames, filenames in os.walk(SRC):
        dirnames[:] = sorted(d for d in dirnames if d not in SKIP_DIRS)
        for f in sorted(filenames):
            if f == "meta.json" or f.endswith(".pyc"):
                continue
            full = os.path.join(dirpath, f)
            arc = os.path.relpath(full, SRC)
            info = zipfile.ZipInfo(arc, date_time=(2026, 1, 1, 0, 0, 0))  # reproducible
            info.compress_type = zipfile.ZIP_DEFLATED
            info.external_attr = 0o644 << 16
            z.writestr(info, open(full, "rb").read())
print(out)
