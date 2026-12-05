# Block Simulator — a USMLE-style exam interface for Anki.
try:
    from aqt import mw
except ImportError:  # imported outside Anki (unit tests, tools)
    mw = None

if mw is not None:
    from . import main

    main.setup()
