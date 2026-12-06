"""Entry point: menu items, shortcuts and the JS bridge."""

from __future__ import annotations

import json
from typing import Any

from aqt import gui_hooks, mw
from aqt.qt import QAction, QKeySequence, QMenu, qconnect
from aqt.reviewer import Reviewer
from aqt.utils import showInfo, tooltip

from . import common, exam, reviewer

_actions: dict[str, QAction] = {}


def on_js_message(handled: tuple[bool, Any], message: str, context: Any):
    if not isinstance(message, str) or not message.startswith("bsim:"):
        return handled
    if not isinstance(context, Reviewer):
        return handled  # the Test window has its own bridge
    try:
        payload = json.loads(message[5:])
    except ValueError:
        return (True, None)
    try:
        return (True, reviewer.handle(str(payload.get("cmd")), payload.get("data") or {}))
    except Exception as e:  # never break Anki's reviewer
        import traceback

        traceback.print_exc()
        tooltip(f"Block Simulator: {e}")
        return (True, None)


def sync_actions() -> None:
    a = _actions.get("skin")
    if a is not None:
        a.setChecked(reviewer.enabled())


def _toggle_skin() -> None:
    reviewer.set_enabled(not reviewer.enabled())
    tooltip("Exam-style reviewer " + ("on" if reviewer.enabled() else "off"))


def _import_starter() -> None:
    if mw.col is None:
        return
    n = exam.import_starter()
    showInfo(f"Added {n} starter question(s) to the deck “{exam.STARTER_DECK}”." if n
             else "The starter questions are already in your collection.")


def _about() -> None:
    showInfo(
        "<h3>Block Simulator</h3>"
        "<p><b>Test mode</b> (Tools → Block Simulator → Test mode): qbank-style timed or tutor blocks built from "
        "Block Sim MCQ notes, with the exam interface, breaks between blocks, a full review with explanations and "
        "optional Anki scheduling updates. It can also write new questions from your Anki cards or UWorld QIDs "
        "with Claude, using your own API key.</p>"
        "<p><b>Exam-style reviewer</b>: your normal Anki reviews (any deck) inside the same interface, in blocks of 40 "
        "with a block timer, lab values, calculator, notes, highlighting and read-only look-back.</p>"
        "<p>Keyboard: Alt+L labs · Alt+C calculator · Alt+T notes · Alt+M mark · Alt+P / Alt+N previous / next. "
        "In Test mode A–J choose an answer, ← → move between items.</p>"
        "<p>Study remote: Tools → Block Simulator → Remote setup lets you choose what each remote button does "
        "(answer choice up/down, next, confirm, Again, undo, mark, labs) in Test mode and the reviewer.</p>"
        "<p>Lab values and SI units match the official NBME Laboratory Values sheet (April 2026 revision). "
        "If NBME revises it, the official table takes precedence.</p>",
        textFormat="rich", title="Block Simulator")


def _setup_menu() -> None:
    menu = QMenu("Block Simulator", mw)
    c = common.cfg()
    a_test = QAction("Test mode (create a test)…", mw)
    a_test.setShortcut(QKeySequence(c.get("test_shortcut") or "Ctrl+Shift+T"))
    qconnect(a_test.triggered, exam.open_window)
    menu.addAction(a_test)
    a_skin = QAction("Exam-style reviewer", mw)
    a_skin.setCheckable(True)
    a_skin.setChecked(reviewer.enabled())
    a_skin.setShortcut(QKeySequence(c.get("toggle_shortcut") or "Ctrl+Shift+B"))
    qconnect(a_skin.triggered, _toggle_skin)
    menu.addAction(a_skin)
    _actions["skin"] = a_skin
    a_remote = QAction("Remote setup (study remote / clicker)…", mw)
    qconnect(a_remote.triggered, exam.open_remote_setup)
    menu.addAction(a_remote)
    menu.addSeparator()
    a_imp = QAction("Import starter questions", mw)
    qconnect(a_imp.triggered, _import_starter)
    menu.addAction(a_imp)
    a_about = QAction("About / keyboard shortcuts", mw)
    qconnect(a_about.triggered, _about)
    menu.addAction(a_about)
    mw.form.menuTools.addSeparator()
    mw.form.menuTools.addMenu(menu)


def _on_profile_open() -> None:
    common.reset_store()
    reviewer.reset()
    sync_actions()


def _on_config_updated(_conf: dict) -> None:
    sync_actions()


def setup() -> None:
    mw.addonManager.setWebExports(__name__, r"web/.*\.(css|js|svg|png|json)")
    mw.addonManager.setConfigUpdatedAction(__name__, _on_config_updated)
    gui_hooks.webview_did_receive_js_message.append(on_js_message)
    gui_hooks.profile_did_open.append(_on_profile_open)
    gui_hooks.main_window_did_init.append(_setup_menu)
    reviewer.setup()
