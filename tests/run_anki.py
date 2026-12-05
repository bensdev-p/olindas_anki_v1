"""Launch real Anki against an isolated base folder (used by tests/run_tests.py)."""
import os
import sys

base = sys.argv[1]
import aqt  # noqa: E402

aqt.AnkiApp.KEY = "block-sim-isolated-test"
sys.argv = ["anki", "-b", base, "-p", "Test"]
aqt.run()
