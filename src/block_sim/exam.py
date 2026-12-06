"""Test mode: a qbank-style exam window built from Block Sim MCQ notes.

Questions are answered in a separate window that looks and behaves like test day (countdown
per block, navigator, marks, strike-outs, highlights, lab values, calculator, breaks between
blocks). When the test ends, results can update Anki's scheduling through the official
scheduler API (one undo step), according to the user's setting.
"""

from __future__ import annotations

import json
import random
import time
from typing import Any

from anki.collection import AddNoteRequest
from aqt import mw
from aqt.qt import QDialog, QVBoxLayout, Qt, QUrl, QDesktopServices
from aqt.utils import askUser, tooltip
from aqt.webview import AnkiWebView

from . import ai_gen, common, notetype, starter_questions

_window: "ExamWindow | None" = None
SKIP_TAGS = {"marked", "leech"}
UNDO_MAX = 25


# ----------------------------------------------------------------------------- card selection


def _mcq_mids() -> list[int]:
    return [int(m["id"]) for m in mw.col.models.all() if notetype.is_mcq_notetype(m)]


def _q(s: str) -> str:
    return '"' + s.replace("\\", "\\\\").replace('"', '\\"') + '"'


def _scope_search(f: dict) -> str | None:
    mids = _mcq_mids()
    if not mids:
        return None
    parts = ["(" + " OR ".join(f"mid:{m}" for m in mids) + ")", "-is:suspended"]
    decks = [int(d) for d in (f.get("decks") or []) if str(d).lstrip("-").isdigit()]
    if decks:
        names = [mw.col.decks.name(d) for d in decks if mw.col.decks.get(d, default=False)]
        if names:
            parts.append("(" + " OR ".join("deck:" + _q(n) for n in names) + ")")
    tags = [str(t) for t in (f.get("tags") or []) if str(t).strip()]
    if tags:
        parts.append("(" + " OR ".join("tag:" + _q(t) for t in tags) + ")")
    return " ".join(parts)


def _pool(f: dict) -> dict:
    """Return the candidate card ids and counts for the launcher filters."""
    st = common.store()
    search = _scope_search(f)
    if search is None:
        return {"cids": [], "status": {"unused": 0, "incorrect": 0, "marked": 0, "correct": 0}, "due": 0, "available": 0, "due_set": set()}
    cids = list(mw.col.find_cards(search))
    anki_marked = set(mw.col.find_cards(search + " tag:marked")) if cids else set()
    due_set = set(mw.col.find_cards(search + " (is:due OR is:new)")) if cids else set()
    counts = {"unused": 0, "incorrect": 0, "marked": 0, "correct": 0}
    want = f.get("pool") or {}
    chosen = []
    for cid in cids:
        s = st.status_of(cid)
        m = st.is_marked(cid) or cid in anki_marked
        counts[s] += 1
        if m:
            counts["marked"] += 1
        if (want.get(s) or (m and want.get("marked"))):
            chosen.append(cid)
    due_n = sum(1 for c in chosen if c in due_set)
    return {"cids": chosen, "status": counts, "due": due_n, "available": len(chosen), "due_set": due_set}


def _item(cid: int) -> dict | None:
    try:
        card = mw.col.get_card(cid)
        note = card.note()
    except Exception:
        return None
    if not notetype.is_mcq_notetype(note.note_type()):
        return None
    esc = mw.col.media.escape_media_filenames
    choices = notetype.split_choices(note["Choices"])
    a = notetype.answer_index(note["Answer"])
    if len(choices) < 2 or not (0 <= a < len(choices)):
        return None
    get = lambda k: esc(note[k]) if k in note else ""  # noqa: E731
    tags = [t for t in note.tags if t.lower() not in SKIP_TAGS and not t.lower().startswith("blocksim_")]
    return {"cid": cid, "nid": note.id, "q": get("Question"), "choices": [esc(c) for c in choices], "a": a,
            "e": get("Explanation"), "o": get("Objective"), "src": get("Source"),
            "tags": [t.split("::")[-1].replace("_", " ") for t in tags], "deck": mw.col.decks.name(card.did)}


def _tags_for_launcher() -> list[dict]:
    mids = _mcq_mids()
    if not mids:
        return []
    counts: dict[str, int] = {}
    for nid in mw.col.find_notes("(" + " OR ".join(f"mid:{m}" for m in mids) + ")"):
        for t in mw.col.get_note(nid).tags:
            if t.lower() in SKIP_TAGS or t.lower().startswith("blocksim_"):
                continue
            counts[t] = counts.get(t, 0) + 1
    rows = sorted(counts.items(), key=lambda kv: (-kv[1], kv[0].lower()))[:120]
    rows.sort(key=lambda kv: kv[0].lower())
    return [{"tag": t, "label": t.split("::")[-1].replace("_", " "), "count": n} for t, n in rows]


def _decks_for_launcher() -> list[dict]:
    mids = _mcq_mids()
    if not mids:
        return []
    counts: dict[int, int] = {}
    for (did,) in mw.col.db.execute(
            "select c.did from cards c join notes n on c.nid = n.id where n.mid in (%s)" % ",".join(str(m) for m in mids)):
        counts[did] = counts.get(did, 0) + 1
    out = [{"id": d, "name": mw.col.decks.name(d), "count": n} for d, n in counts.items()]
    out.sort(key=lambda x: x["name"].lower())
    return out


def _perf() -> list[dict]:
    """First-attempt accuracy by tag across completed tests."""
    st = common.store()
    first: dict[str, bool] = {}
    for t in sorted(st.data["tests"].values(), key=lambda t: t.get("finished") or 0):
        if t.get("status") != "done":
            continue
        for r in t.get("results") or []:
            k = str(r.get("cid"))
            if k not in first:
                first[k] = bool(r.get("correct"))
    agg: dict[str, list[int]] = {}
    for k, ok in first.items():
        try:
            tags = mw.col.get_card(int(k)).note().tags
        except Exception:
            continue
        for t in tags:
            if t.lower() in SKIP_TAGS or t.lower().startswith("blocksim_"):
                continue
            a = agg.setdefault(t, [0, 0])
            a[0] += 1
            a[1] += int(ok)
    rows = [{"tag": t, "label": t.split("::")[-1].replace("_", " "), "n": v[0], "correct": v[1]} for t, v in agg.items()]
    rows.sort(key=lambda r: (r["correct"] / max(1, r["n"]), -r["n"]))
    return rows[:30]


def init_payload() -> dict:
    st = common.store()
    mids = _mcq_mids()
    total = len(mw.col.find_cards("(" + " OR ".join(f"mid:{m}" for m in mids) + ")")) if mids else 0
    return {
        "profile": mw.pm.name or "",
        "total": total,
        "tags": _tags_for_launcher(),
        "decks": _decks_for_launcher(),
        "history": st.history(),
        "perf": _perf(),
        "settings": common.grade_settings(),
        "last_selection": st.data.get("last_selection") or {},
    }


# ----------------------------------------------------------------------------- grading


def _is_due_or_new(card) -> bool:
    if card.queue in (0, 1, 3):  # new, learning, day-learning
        return True
    if card.queue == 2:
        return card.due <= mw.col.sched.today
    return False


def grade(results: list[dict]) -> tuple[int, int, str]:
    """Apply results to Anki's scheduler. Returns (graded, skipped, message)."""
    s = common.grade_settings()
    mode = s.get("grade_mode", "due_new")
    if mode == "none":
        return 0, len(results), "Scheduling was not changed (Settings → never update scheduling)."
    col = mw.col
    graded = skipped = 0
    # Anki keeps ~30 undo steps, so a whole test can only be one undo step when it is short.
    pos = col.add_custom_undo_entry("Block Simulator test") if len(results) <= UNDO_MAX else None
    for r in results:
        try:
            card = col.get_card(int(r["cid"]))
        except Exception:
            skipped += 1
            continue
        if card.queue < 0 or (mode == "due_new" and not _is_due_or_new(card)):
            skipped += 1
            continue
        if r.get("correct"):
            ease = 2 if (r.get("marked") and s.get("marked_correct_hard")) else 3
        else:
            ease = 1
        ms = max(1000, min(int(r.get("ms") or 0), 3600_000))
        card.timer_started = time.time() - ms / 1000.0
        try:
            col.sched.answerCard(card, ease)
            graded += 1
        except Exception:
            skipped += 1
    undo_ok = False
    if pos is not None:
        try:
            col.merge_undo_entries(pos)
            undo_ok = True
        except Exception:
            undo_ok = False
    try:
        mw.update_undo_actions()
        if mw.state in ("deckBrowser", "overview"):
            mw.reset()
    except Exception:
        pass
    undo = " You can undo it in one step with Edit → Undo." if undo_ok else ""
    if graded and skipped:
        msg = f"Anki scheduling updated for {graded} card(s); {skipped} not yet due were left unchanged.{undo}"
    elif graded:
        msg = f"Anki scheduling updated for {graded} card(s) (correct → Good, incorrect → Again).{undo}"
    else:
        msg = "No cards were due, so Anki scheduling was not changed."
    return graded, skipped, msg


# ----------------------------------------------------------------------------- bridge


def _handle(cmd: str, data: dict, win: "ExamWindow") -> Any:
    st = common.store()
    if cmd == "init":
        win.ready = True
        if win.want_remote:
            win.want_remote = False
            mw.progress.single_shot(300, win.show_remote_setup)
        return init_payload()
    if cmd == "labs":
        return common.labs_payload()
    if cmd == "pref":
        common.set_pref(str(data.get("key")), data.get("value"))
        return True
    if cmd == "open_url":
        if data.get("which") == "console":
            open_url("https://console.anthropic.com/settings/keys")
        else:
            common.open_official_labs()
        return True
    if cmd == "ai_key":
        if "key" in data:
            return ai_gen.set_key(str(data.get("key") or ""))
        return ai_gen.key_status()
    if cmd == "ai_preview":
        return ai_gen.preview(data)
    if cmd == "ai_generate":
        return ai_gen.start(win, data)
    if cmd == "ai_cancel":
        return ai_gen.cancel()
    if cmd == "fullscreen":
        win.toggle_fullscreen()
        return True
    if cmd == "import_starter":
        added = import_starter()
        return {"init": init_payload(), "message": f"Imported {added} starter question(s)." if added else "Starter questions are already in your collection."}
    if cmd == "pool":
        p = _pool(data)
        return {"status": p["status"], "due": p["due"], "available": p["available"]}
    if cmd == "settings":
        return common.save_grade_settings(data)
    if cmd == "start":
        per = max(1, min(int(data.get("perBlock") or 40), 200))
        blocks = max(1, min(int(data.get("blocks") or 1), 10))
        n = per * blocks
        if data.get("cids"):  # a fixed set, e.g. questions Claude just wrote
            cands = [int(c) for c in data["cids"] if str(c).lstrip("-").isdigit()]
            n = len(cands)
        else:
            p = _pool(data)
            cands = list(p["cids"])
            random.shuffle(cands)
            if data.get("dueFirst"):
                cands.sort(key=lambda c: 0 if c in p["due_set"] else 1)
        items = []
        for cid in cands:
            if len(items) >= n:
                break
            it = _item(cid)
            if it:
                items.append(it)
        if not items:
            return {"error": "No valid questions match these filters (each needs ≥ 2 choices and an Answer letter)."}
        random.shuffle(items)
        mode = "Tutor" if data.get("mode") == "tutor" else "Timed"
        label = f"{mode} · {len(items)} Q" + (f" · {-(-len(items) // per)} blocks" if len(items) > per else "")
        if data.get("label_prefix"):
            label = f"{data['label_prefix']} · {label}"
        sel_keep = {k: data.get(k) for k in ("mode", "preset", "perBlock", "minutes", "blocks", "breakMin", "pool", "dueFirst", "tags", "decks")}
        if not data.get("cids"):
            st.data["last_selection"] = sel_keep
        tid = st.new_test({"label": label, "cids": [i["cid"] for i in items], "settings": sel_keep})
        win.busy = tid
        return {"id": tid, "items": items, "label": label}
    if cmd == "progress":
        tid = str(data.get("id"))
        if st.test(tid):
            st.update_test(tid, state=data.get("state"), status="active")
        return True
    if cmd == "suspend":
        tid = str(data.get("id"))
        if st.test(tid):
            st.update_test(tid, state=data.get("state"), status="suspended")
        win.busy = None
        return init_payload()
    if cmd == "finish":
        tid = str(data.get("id"))
        results = data.get("results") or []
        state = data.get("state") or {}
        state["phase"] = "results"
        graded, skipped, msg = grade(results)
        st.update_test(tid, results=results, state=state, status="done", finished=time.time(), graded=graded)
        st.record_results(tid, results)
        win.busy = None
        return {"graded": graded, "skipped": skipped, "message": msg, "init": init_payload()}
    if cmd == "load_test":
        t = st.test(str(data.get("id")))
        if not t:
            return None
        items = []
        for cid in t.get("cids") or []:
            it = _item(int(cid))
            items.append(it or {"cid": cid, "missing": True, "q": "", "choices": [], "a": -1, "tags": []})
        state = t.get("state") or {}
        if t.get("status") != "done":
            win.busy = t["id"]
        return {"state": state, "items": items}
    if cmd == "delete_test":
        st.delete_test(str(data.get("id")))
        return init_payload()
    return None


class ExamWebView(AnkiWebView):
    def onEsc(self) -> None:  # Esc closes panels inside the page, never the window
        pass


class ExamWindow(QDialog):
    def __init__(self) -> None:
        super().__init__(None, Qt.WindowType.Window)
        self.setWindowTitle("Block Simulator — Test mode")
        self.busy: str | None = None
        self._closing_ok = False
        self.ready = False
        self.want_remote = False
        self.web = ExamWebView(self, title="block simulator exam")
        self.web.set_bridge_command(self._on_bridge, self)
        lay = QVBoxLayout(self)
        lay.setContentsMargins(0, 0, 0, 0)
        lay.addWidget(self.web)
        self.resize(1280, 860)
        self.setMinimumSize(760, 520)
        self.web.stdHtml("", css=[f"{common.WEB}/shell.css", f"{common.WEB}/exam.css"],
                         js=[f"{common.WEB}/shell.js", f"{common.WEB}/exam.js"], context=self, default_css=False,
                         head=common.prefs_script())

    def show_remote_setup(self) -> None:
        self.web.eval("window.BS && BS.remoteSetup()")

    def _on_bridge(self, msg: str) -> Any:
        if not msg.startswith("bsim:"):
            return None
        try:
            payload = json.loads(msg[5:])
        except ValueError:
            return None
        try:
            return _handle(str(payload.get("cmd")), payload.get("data") or {}, self)
        except Exception as e:  # keep the exam alive; surface the problem
            tooltip(f"Block Simulator: {e}", parent=self)
            import traceback

            traceback.print_exc()
            return None

    def toggle_fullscreen(self) -> None:
        if self.isFullScreen():
            self.showNormal()
        else:
            self.showFullScreen()

    def keyPressEvent(self, evt) -> None:  # stop QDialog closing on Esc
        if evt.key() == Qt.Key.Key_Escape:
            return
        super().keyPressEvent(evt)

    def reject(self) -> None:
        self.close()

    def closeEvent(self, evt) -> None:
        if self.busy and not self._closing_ok:
            if not askUser("A test is in progress. Suspend it and close? You can resume it later from Test mode.", parent=self):
                evt.ignore()
                return
            tid = self.busy
            evt.ignore()

            def done(state: Any) -> None:
                try:
                    st = common.store()
                    if state and st.test(tid):
                        st.update_test(tid, state=state, status="suspended")
                    elif st.test(tid):
                        st.update_test(tid, status="suspended")
                finally:
                    self._closing_ok = True
                    self.close()

            self.web.evalWithCallback("(function(){try{return window.__bsSaveState ? window.__bsSaveState() : null}catch(e){return null}})()", done)
            return
        global _window
        _window = None
        try:
            self.web.cleanup()
        except Exception:
            pass
        evt.accept()
        super().closeEvent(evt)


def open_window(remote_setup: bool = False) -> None:
    global _window
    if mw.col is None:
        return
    notetype.ensure_notetype(mw.col)
    if _window is None:
        _window = ExamWindow()
    _window.show()
    _window.raise_()
    _window.activateWindow()
    if remote_setup:
        if _window.ready:
            _window.show_remote_setup()
        else:
            _window.want_remote = True


def open_remote_setup() -> None:
    open_window(remote_setup=True)


# ----------------------------------------------------------------------------- starter questions


STARTER_DECK = "Block Simulator::Starter Questions"
STARTER_TAG = "BlockSim_Starter"


def import_starter() -> int:
    col = mw.col
    nt = notetype.ensure_notetype(col)
    did = col.decks.id(STARTER_DECK)
    existing = {col.get_note(n)["Source"] for n in col.find_notes(f"tag:{STARTER_TAG}")}
    reqs = []
    for i, q in enumerate(starter_questions.Q, 1):
        src = f"Block Simulator starter set #{i}"
        if src in existing:
            continue
        note = col.new_note(nt)
        note["Question"] = q["q"]
        note["Choices"] = "<br>".join(q["c"])
        note["Answer"] = q["a"]
        note["Explanation"] = q["e"]
        note["Objective"] = q["o"]
        note["Source"] = src
        note.tags = [STARTER_TAG] + q["tags"].split()
        reqs.append(AddNoteRequest(note=note, deck_id=did))
    if reqs:
        col.add_notes(reqs)  # one undoable step
    added = len(reqs)
    try:
        mw.update_undo_actions()
        if mw.state in ("deckBrowser", "overview"):
            mw.reset()
    except Exception:
        pass
    return added


def open_url(url: str) -> None:
    QDesktopServices.openUrl(QUrl(url))
