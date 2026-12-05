"""Headless end-to-end test in real Anki.

    python tests/run_tests.py            (needs: pip install "aqt[qt6]")

Builds a throwaway profile, installs the add-on plus tests/driver, runs Anki offscreen,
prints every check. Screenshots land in the printed output folder.
"""
import json
import os
import shutil
import subprocess
import sys
import tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
work = tempfile.mkdtemp(prefix="bsim_test_")
base, out = os.path.join(work, "base"), os.path.join(work, "out")
os.makedirs(out)
env = dict(os.environ, QT_QPA_PLATFORM="offscreen", QTWEBENGINE_DISABLE_SANDBOX="1", ANKI_SOFTWAREOPENGL="1",
           QTWEBENGINE_CHROMIUM_FLAGS="--disable-gpu --no-sandbox", BSIM_OUT=out)
subprocess.run([sys.executable, os.path.join(ROOT, "tests", "make_profile.py"), base], check=True, env=env)
ign = shutil.ignore_patterns("__pycache__", "meta.json", "user_files")
shutil.copytree(os.path.join(ROOT, "src", "block_sim"), os.path.join(base, "addons21", "block_sim"), ignore=ign)
shutil.copytree(os.path.join(ROOT, "tests", "driver"), os.path.join(base, "addons21", "zz_bsim_driver"), ignore=ign)
try:
    p = subprocess.run([sys.executable, os.path.join(ROOT, "tests", "run_anki.py"), base], env=env, timeout=600,
                       capture_output=True, text=True)
    log = p.stdout + p.stderr
except subprocess.TimeoutExpired as e:
    log = f"TIMEOUT {e}"
res = os.path.join(out, "results.json")
if not os.path.exists(res):
    print("NO RESULTS\n" + log[-5000:])
    sys.exit(1)
r = json.load(open(res))
bad = [c for c in r["checks"] if not c["ok"]]
for c in r["checks"]:
    print(("PASS " if c["ok"] else "FAIL ") + c["name"] + ("" if c["ok"] else f"  — {c['detail']}"))
for e in r["errors"]:
    print("ERROR\n" + e)
print(f"\n{len(r['checks']) - len(bad)}/{len(r['checks'])} passed · screenshots: {out}")
if bad or r["errors"]:
    print("\n--- anki log tail ---\n" + log[-3000:])
sys.exit(1 if bad or r["errors"] else 0)
