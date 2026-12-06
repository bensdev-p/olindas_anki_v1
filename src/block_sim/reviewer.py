"""Exam-style skin for Anki's own reviewer (works with any deck: AnKing, your own cards...).

Anki still renders every card and does all grading through its normal Again/Hard/Good/Easy;
this module only changes presentation and adds exam tools. When the skin is off, every
wrapper below passes straight through to Anki.
"""

from __future__ import annotations

import json
import time
from dataclasses import dataclass, field
from typing import Any

from anki.hooks import wrap
from aqt import gui_hooks, mw
from aqt.qt import QWidget
from aqt.reviewer import Reviewer
from aqt.toolbar import BottomWebView, TopWebView
from aqt.utils import tooltip

from . import common, notetype


@dataclass
class Item:
    cid: int
    ease: int | None = None


@dataclass
class Sess:
    block_no: int = 1
    items: list[Item] = field(default_factory=list)
    block_started: float = field(default_factory=time.monotonic)
    paused_at: float | None = None
    block_paused: float = 0.0
    typing: bool = False
    locked: bool = False          # block summary / pause overlay open
    readonly: int | None = None
    suggest: int | None = None    # MCQ: 1 if answered wrong, 3 if right
    last_rev: dict = field(default_factory=dict)
    totals: dict = field(default_factory=lambda: {1: 0, 2: 0, 3: 0, 4: 0})
    started: float = field(default_factory=time.monotonic)

    def size(self) -> int:
        try:
            return max(1, min(int(common.cfg().get("block_size") or 40), 200))
        except (TypeError, ValueError):
            return 40

    def elapsed_ms(self) -> int:
        now = self.paused_at or time.monotonic()
        return int((now - self.block_started - self.block_paused) * 1000)


S = Sess()


def enabled() -> bool:
    return bool(common.cfg().get("reviewer_skin"))


def active() -> bool:
    return enabled() and mw.state == "review" and mw.col is not None


def reset() -> None:
    global S
    S = Sess()


# ----------------------------------------------------------------------------- shortcuts

def _apply_shortcuts() -> None:
    """While typing in a tool, or while an overlay is open, Anki's single-key shortcuts are
    paused so digits never grade a card. On an MCQ question, single letters/digits are
    paused so A–J / 1–9 pick answer choices (Space/Enter still reveal)."""
    rv = mw.reviewer
    mcq_q = active() and rv.card is not None and rv.state == "question" and _is_mcq(rv.card)
    remote = _remote_keys() if active() else set()
    for sc in getattr(mw, "stateShortcuts", []) or []:
        try:
            k = sc.key().toString()
            single = len(k) == 1 and k.isalnum()
            if not active():
                sc.setEnabled(True)
            elif S.typing or S.locked:
                sc.setEnabled(False)
            elif k in remote:
                sc.setEnabled(False)  # a remote button: the page handles it (see _remote)
            elif mcq_q and single:
                sc.setEnabled(False)
            else:
                sc.setEnabled(True)
        except Exception:
            pass


_QT_NAMES = {"Enter": ("Return", "Enter"), "ArrowUp": ("Up",), "ArrowDown": ("Down",), "ArrowLeft": ("Left",),
              "ArrowRight": ("Right",), "PageUp": ("PgUp",), "PageDown": ("PgDown",), "Escape": ("Esc",),
              "Backspace": ("Backspace",), "Delete": ("Del",)}


_SAME_AS_ANKI = {"Enter": ("confirm", "next"), "Space": ("confirm", "next"), "1": ("again",), "2": ("hard",),
                 "3": ("good",), "4": ("easy",)}


def _remote_keys() -> set[str]:
    """Qt names of keys the user gave to remote actions, so Anki's own shortcut on that key steps aside."""
    m = (common.cfg().get("prefs") or {}).get("remote")
    out: set[str] = set()
    if not isinstance(m, dict):
        return out
    for action, keys in m.items():
        for k in keys if isinstance(keys, list) else []:
            k = str(k)
            if _SAME_AS_ANKI.get(k) and action in _SAME_AS_ANKI[k]:
                continue  # Anki's key already does this: keep Anki's shortcut
            out.update(_QT_NAMES.get(k, (k.upper() if len(k) == 1 else k,)))
    return out


def _is_mcq(card) -> bool:
    try:
        return notetype.is_mcq_notetype(card.note_type())
    except Exception:
        return False


# ----------------------------------------------------------------------------- state push

def _buttons() -> list[dict]:
    rv = mw.reviewer
    out = []
    try:
        labels = list(mw.col.sched.describe_next_states(rv._v3.states)) if rv._v3 else []
    except Exception:
        labels = []
    try:
        for ease, label in rv._answerButtonList():
            out.append({"ease": ease, "label": str(label), "ivl": labels[ease - 1] if len(labels) >= ease else ""})
    except Exception:
        out = [{"ease": e, "label": n, "ivl": ""} for e, n in ((1, "Again"), (2, "Hard"), (3, "Good"), (4, "Easy"))]
    return out


def _counts() -> list[int] | None:
    try:
        a, b = mw.reviewer._v3.counts()
        counts = a if isinstance(a, (list, tuple)) else b
        return [int(counts[0]), int(counts[1]), int(counts[2])]
    except Exception:
        return None


def push(extra: dict | None = None) -> None:
    if not active():
        return
    rv = mw.reviewer
    card = rv.card
    c = common.cfg()
    marked = False
    note_text = ""
    if card is not None:
        try:
            marked = card.note().has_tag("marked")
        except Exception:
            pass
        note_text = common.store().data.get("notes", {}).get(str(card.id), "")
    size = S.size()
    st = {
        "side": rv.state,
        "block": S.block_no,
        "size": size,
        "items": [{"ease": it.ease} for it in S.items],
        "idx": len(S.items) - 1,
        "elapsed": S.elapsed_ms(),
        "minutes": int(c.get("block_minutes") or 0) if c.get("timed_reviews") else 0,
        "paused": S.paused_at is not None,
        "buttons": _buttons() if rv.state == "answer" else [],
        "showIvl": bool(c.get("show_intervals")),
        "suggest": S.suggest if (c.get("mcq_suggest_rating") and rv.state == "answer") else None,
        "marked": marked,
        "mcq": bool(card is not None and _is_mcq(card)),
        "counts": _counts(),
        "note": note_text,
        "cid": card.id if card is not None else None,
        "totals": S.totals,
        "readonly": S.readonly,
    }
    if extra:
        st.update(extra)
    rv.web.eval(f"window.BSReview && BSReview.update({json.dumps(st)});")


# ----------------------------------------------------------------------------- hooks

def on_will_set_content(web_content, context) -> None:
    if not enabled() or not isinstance(context, Reviewer):
        return
    web_content.css.append(f"{common.WEB}/shell.css")
    web_content.js.append(f"{common.WEB}/shell.js")
    web_content.js.append(f"{common.WEB}/review.js")
    web_content.head += common.prefs_script()


def on_show_question(card) -> None:
    if not active():
        return
    S.suggest = None
    S.readonly = None
    extra = None
    if S.items and S.items[-1].cid == card.id and S.items[-1].ease is not None and _last_answer_undone(card):
        undone = S.items[-1].ease
        S.totals[undone] = max(0, S.totals.get(undone, 0) - 1)
        S.items[-1].ease = None  # the user pressed Undo: the same card is back
    elif not S.items or S.items[-1].ease is not None:
        if len(S.items) >= S.size():
            extra = {"blockDone": block_summary()}
            S.block_no += 1
            S.items = []
            S.block_started = time.monotonic()
            S.block_paused = 0.0
            S.locked = True  # until the summary is dismissed
        S.items.append(Item(card.id))
    elif S.items[-1].cid != card.id:
        S.items[-1] = Item(card.id)  # a different card replaced an unanswered one (e.g. bury)
    hide_chrome()
    _apply_shortcuts()
    push(extra)


def _last_answer_undone(card) -> bool:
    try:
        last = mw.col.db.scalar("select id from revlog where cid = ? order by id desc limit 1", card.id)
        return S.last_rev.get(card.id) not in (None, last)
    except Exception:
        return False


def on_show_answer(card) -> None:
    if not active():
        return
    _apply_shortcuts()
    push()


def on_did_answer(reviewer, card, ease) -> None:
    if not enabled():
        return
    if S.items and S.items[-1].cid == card.id:
        S.items[-1].ease = int(ease)
    else:
        S.items.append(Item(card.id, int(ease)))
    S.totals[int(ease)] = S.totals.get(int(ease), 0) + 1
    try:
        rid = mw.col.db.scalar("select id from revlog where cid = ? order by id desc limit 1", card.id)
        S.last_rev[card.id] = rid
    except Exception:
        pass
    S.suggest = None


def block_summary() -> dict:
    eases = [it.ease for it in S.items if it.ease]
    return {"block": S.block_no, "n": len(eases), "again": eases.count(1), "hard": eases.count(2),
            "good": eases.count(3), "easy": eases.count(4), "ms": S.elapsed_ms()}


def on_state_change(new_state: str, old_state: str) -> None:
    if new_state != "review":
        if old_state == "review":
            reset()
        restore_chrome()
        _apply_shortcuts()


def _around_default_ease(self, _old):
    if active() and S.suggest in (1, 3) and common.cfg().get("mcq_suggest_rating") and self.card and _is_mcq(self.card):
        return S.suggest
    return _old(self)


def _around_answer_card(self, ease, _old):
    if active() and self is mw.reviewer and (S.locked or S.typing):
        return None
    if active() and self is mw.reviewer and S.readonly is not None:
        S.readonly = None
        self.web.eval("window.BSReview && BSReview.live();")
        return None
    return _old(self, ease)


def _around_enter(self, _old):
    if active() and self is mw.reviewer and (S.locked or S.typing):
        return None
    if active() and self is mw.reviewer and S.readonly is not None:
        S.readonly = None
        self.web.eval("window.BSReview && BSReview.live();")
        return None
    return _old(self)


# ----------------------------------------------------------------------------- Anki's bars

_hid = False


def _around_bar_show(self, *args, _old, **kwargs):
    if active():
        QWidget.hide(self)
        return None
    return _old(self, *args, **kwargs)


def hide_chrome() -> None:
    global _hid
    for w in (getattr(mw, "toolbarWeb", None), getattr(mw, "bottomWeb", None)):
        if w is not None:
            QWidget.hide(w)
    _hid = True


def restore_chrome() -> None:
    global _hid
    if not _hid:
        return
    _hid = False
    for w in (getattr(mw, "toolbarWeb", None), getattr(mw, "bottomWeb", None)):
        if w is None:
            continue
        try:
            QWidget.show(w)
            w.show()
            if mw.state == "review":
                w.hide_if_allowed()
        except Exception:
            pass


# ----------------------------------------------------------------------------- JS bridge

def _render_readonly(idx: int) -> None:
    if not (0 <= idx < len(S.items)) or S.items[idx].ease is None:
        return
    try:
        card = mw.col.get_card(S.items[idx].cid)
    except Exception:
        tooltip("That card no longer exists.")
        return
    html = mw.prepare_card_text_for_display(card.answer())
    S.readonly = idx
    label = {1: "Again", 2: "Hard", 3: "Good", 4: "Easy"}.get(S.items[idx].ease or 0, "")
    mw.reviewer.web.eval(f"BSReview.showReadonly({idx}, {json.dumps(html)}, {json.dumps(label)});")


def _set_locked(v: bool) -> None:
    S.locked = v
    _apply_shortcuts()


def _pause(on: bool) -> None:
    if on and S.paused_at is None:
        S.paused_at = time.monotonic()
        _set_locked(True)
    elif not on and S.paused_at is not None:
        d = time.monotonic() - S.paused_at
        S.paused_at = None
        S.block_paused += d
        card = mw.reviewer.card
        if card is not None and getattr(card, "timer_started", None):
            card.timer_started += d  # keep Anki's recorded answer time honest
        _set_locked(False)
    push()


_EASE = {"again": 1, "hard": 2, "good": 3, "easy": 4}


def _remote(action: str) -> None:
    """A remote button that Anki doesn't bind itself (see web/shell.js REMOTE_ACTIONS)."""
    r = mw.reviewer
    if mw.state != "review" or r.card is None or S.readonly is not None:
        return
    if action == "confirm":
        r.onEnterKey()  # question: show answer · answer: rate with the default (suggested) ease
    elif action in _EASE:
        if r.state == "question":
            r._showAnswer()  # rate only after the answer has been seen
        elif r.state == "answer":
            r._answerCard(_EASE[action])
    elif action == "undo":
        try:
            mw.undo()
        except Exception:
            pass


def handle(cmd: str, data: dict) -> Any:
    if cmd == "ready":
        hide_chrome()
        _apply_shortcuts()
        push()
        return True
    if cmd == "labs":
        return common.labs_payload()
    if cmd == "pref":
        common.set_pref(str(data.get("key")), data.get("value"))
        return True
    if cmd == "open_url":
        common.open_official_labs()
        return True
    if cmd == "fullscreen":
        fn = getattr(mw, "on_toggle_full_screen", None)
        if fn:
            fn()
        return True
    if cmd == "typing":
        S.typing = bool(data.get("on"))
        _apply_shortcuts()
        return True
    if cmd == "locked":
        _set_locked(bool(data.get("on")))
        return True
    if cmd == "pause":
        _pause(bool(data.get("on")))
        return True
    if cmd == "remote":
        a = str(data.get("a"))
        mw.progress.single_shot(0, lambda: _remote(a))
        return True
    if cmd == "mark":
        mw.reviewer.toggle_mark_on_current_note()
        mw.progress.single_shot(150, push)
        return True
    if cmd == "readonly":
        _render_readonly(int(data.get("idx", -1)))
        return True
    if cmd == "live":
        S.readonly = None
        return True
    if cmd == "mcq":
        v = data.get("correct")
        S.suggest = None if v is None else (3 if v else 1)
        push()
        return True
    if cmd == "note":
        cid = str(data.get("cid"))
        notes = common.store().data.setdefault("notes", {})
        text = str(data.get("text") or "")[:20000]
        if text.strip():
            notes[cid] = text
        else:
            notes.pop(cid, None)
        common.store().save()
        return True
    if cmd == "block_ack":
        S.block_started = time.monotonic()
        S.block_paused = 0.0
        _set_locked(False)
        push()
        return True
    if cmd == "end":
        mw.moveToState("overview")
        return True
    if cmd == "exit_skin":
        set_enabled(False)
        return True
    if cmd == "test_mode":
        from . import exam

        exam.open_window()
        return True
    return None


def set_enabled(on: bool) -> None:
    common.set_key("reviewer_skin", bool(on))
    from . import main

    main.sync_actions()
    if mw.state == "review":
        if not on:
            restore_chrome()
            _apply_shortcuts()
        reset()
        mw.reviewer.show()  # re-renders the page with (or without) the skin
    else:
        restore_chrome()


def setup() -> None:
    Reviewer._answerCard = wrap(Reviewer._answerCard, _around_answer_card, "around")
    Reviewer.onEnterKey = wrap(Reviewer.onEnterKey, _around_enter, "around")
    Reviewer._defaultEase = wrap(Reviewer._defaultEase, _around_default_ease, "around")
    for cls in (TopWebView, BottomWebView):
        cls.show = wrap(cls.show, _around_bar_show, "around")
        cls.hide_if_allowed = wrap(cls.hide_if_allowed, _around_bar_show, "around")
    gui_hooks.webview_will_set_content.append(on_will_set_content)
    gui_hooks.reviewer_did_show_question.append(on_show_question)
    gui_hooks.reviewer_did_show_answer.append(on_show_answer)
    gui_hooks.reviewer_did_answer_card.append(on_did_answer)
    gui_hooks.state_did_change.append(on_state_change)
