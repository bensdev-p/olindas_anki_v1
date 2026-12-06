"""Shared helpers: configuration, per-profile store, lab data, links."""

from __future__ import annotations

import os
from typing import Any

from aqt import mw
from aqt.qt import QDesktopServices, QUrl

from . import labs_data
from .store import Store

ADDON_DIR = os.path.dirname(os.path.abspath(__file__))
ADDON_FOLDER = mw.addonManager.addonFromModule(__name__)
WEB = f"/_addons/{ADDON_FOLDER}/web"
USER_FILES = os.path.join(ADDON_DIR, "user_files")
OFFICIAL_LABS_URL = "https://www.nbme.org/laboratory-values"

DEFAULTS: dict[str, Any] = {
    "reviewer_skin": False,
    "toggle_shortcut": "Ctrl+Shift+B",
    "test_shortcut": "Ctrl+Shift+T",
    "block_size": 40,
    "block_minutes": 60,
    "timed_reviews": True,
    "show_intervals": False,
    "mcq_suggest_rating": True,
    "grade_mode": "due_new",
    "marked_correct_hard": True,
    "allow_pause": True,
    "prefs": {},
}
GRADE_MODES = ("due_new", "all", "none")


def cfg() -> dict[str, Any]:
    c = dict(DEFAULTS)
    c.update(mw.addonManager.getConfig(__name__) or {})
    return c


def save_cfg(c: dict[str, Any]) -> None:
    mw.addonManager.writeConfig(__name__, c)


def set_key(key: str, value: Any) -> None:
    c = cfg()
    c[key] = value
    save_cfg(c)


def grade_settings() -> dict:
    c = cfg()
    gm = c.get("grade_mode") if c.get("grade_mode") in GRADE_MODES else "due_new"
    return {"grade_mode": gm, "marked_correct_hard": bool(c.get("marked_correct_hard")),
            "allow_pause": bool(c.get("allow_pause"))}


def save_grade_settings(data: dict) -> dict:
    c = cfg()
    if data.get("grade_mode") in GRADE_MODES:
        c["grade_mode"] = data["grade_mode"]
    for k in ("marked_correct_hard", "allow_pause"):
        if k in data:
            c[k] = bool(data[k])
    save_cfg(c)
    return grade_settings()


REMOTE_ACTIONS = ("up", "down", "prev", "next", "confirm", "again", "hard", "good", "easy", "undo", "mark", "labs")


def _remote_pref(v: Any) -> dict:
    """Remote button map: action -> up to 3 key names (see web/shell.js)."""
    if not isinstance(v, dict):
        raise ValueError
    out = {}
    for a in REMOTE_ACTIONS:
        keys = v.get(a)
        if isinstance(keys, list):
            out[a] = [str(k)[:30] for k in keys if isinstance(k, str) and k][:3]
    return out


def _ai_pref(v: Any) -> dict:
    """Last choices on the Write questions with Claude panel (never the key)."""
    if not isinstance(v, dict):
        raise ValueError
    out: dict[str, Any] = {}
    if v.get("source") in ("qids", "missed", "search"):
        out["source"] = v["source"]
    for k, lo, hi in (("days", 1, 365), ("limit", 1, 80)):
        try:
            out[k] = max(lo, min(int(v[k]), hi))
        except (KeyError, TypeError, ValueError):
            pass
    if isinstance(v.get("search"), str):
        out["search"] = v["search"][:500]
    return out


_ALLOWED_PREFS = {"reverse": bool, "zoom": int, "sideW": int, "labsSI": bool, "labsExtras": bool, "hlColor": str,
                  "hlQuick": bool, "hideTimer": bool, "remote": _remote_pref, "ai": _ai_pref}


def prefs_script() -> str:
    """Saved page preferences, for pages whose localStorage doesn't survive a restart (the port changes)."""
    import json
    data = json.dumps(cfg().get("prefs") or {}).replace("</", "<\\/")
    return f"<script>window.__bsPrefs = {data};</script>"


def set_pref(key: str, value: Any) -> None:
    """Display preferences from the page (text zoom, reverse colour...), mirrored into config."""
    typ = _ALLOWED_PREFS.get(key)
    if typ is None:
        return
    try:
        value = typ(value)
    except (TypeError, ValueError):
        return
    c = cfg()
    p = dict(c.get("prefs") or {})
    p[key] = value
    c["prefs"] = p
    save_cfg(c)
    if key == "remote":  # set up in Test mode while a review is open: tell the reviewer page too
        try:
            import json
            mw.reviewer.web.eval("window.BS && BS.prefs && (BS.prefs.remote = %s)" % json.dumps(value))
        except Exception:
            pass


_store: Store | None = None


def store() -> Store:
    global _store
    prof = (mw.pm.name if getattr(mw, "pm", None) else None) or "default"
    if _store is None or _store.profile != prof:
        _store = Store(USER_FILES, prof)
    return _store


def reset_store() -> None:
    global _store
    _store = None


def labs_payload() -> dict:
    return labs_data.dataset()


def open_official_labs() -> None:
    QDesktopServices.openUrl(QUrl(OFFICIAL_LABS_URL))
