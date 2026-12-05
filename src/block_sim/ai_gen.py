"""Anki side of the Claude question writer: find source cards, run generation in the background,
save the questions as Block Sim MCQ notes, and report progress to the Test-mode window."""

from __future__ import annotations

import json
import os
import threading
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from typing import Any

from anki.collection import AddNoteRequest
from aqt import mw

from . import ai_core, common, notetype

AI_DECK = "Block Simulator::AI Questions"
AI_TAG = "BlockSim_AI"
QID_TAG = "BlockSim_QID::"
MAX_QUESTIONS = 80
WORKERS = 3
KEY_FILE = os.path.join(common.USER_FILES, "claude.json")

_job: "Job | None" = None
post_override = None  # tests replace the HTTP call


# ----------------------------------------------------------------------------- API key (local file, never synced)


def _read() -> dict:
    try:
        with open(KEY_FILE, encoding="utf-8") as f:
            d = json.load(f)
            return d if isinstance(d, dict) else {}
    except Exception:
        return {}


def get_key() -> str:
    return (os.environ.get("BLOCKSIM_CLAUDE_KEY") or _read().get("api_key") or "").strip()


def set_key(key: str) -> dict:
    os.makedirs(common.USER_FILES, exist_ok=True)
    d = _read()
    key = (key or "").strip()
    if key:
        d["api_key"] = key
    else:
        d.pop("api_key", None)
    tmp = KEY_FILE + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(d, f)
    os.replace(tmp, KEY_FILE)
    try:
        os.chmod(KEY_FILE, 0o600)
    except Exception:
        pass
    return key_status()


def key_status() -> dict:
    k = get_key()
    return {"set": bool(k), "hint": ("…" + k[-4:]) if len(k) > 8 else "", "model": ai_core.MODEL}


# ----------------------------------------------------------------------------- source cards


def _mcq_clause() -> str:
    mids = [int(m["id"]) for m in mw.col.models.all() if notetype.is_mcq_notetype(m)]
    return " ".join(f"-mid:{m}" for m in mids)


def _topics(tags: list[str]) -> list[str]:
    out = []
    for t in tags:
        low = t.lower()
        if "uworld" in low or low.startswith(("blocksim", "ankihub", "marked", "leech")) or "#ak_" in low and low.count("::") < 2:
            continue
        segs = [s.lstrip("#!").replace("_", " ") for s in t.split("::") if s]
        label = " / ".join(segs[-2:])
        if label and label not in out:
            out.append(label)
        if len(out) >= 8:
            break
    return out


def _existing_ai() -> dict[int, int]:
    """Source note id -> card id of a question already written for it."""
    out: dict[int, int] = {}
    for nid in mw.col.find_notes(f"tag:{AI_TAG}"):
        try:
            n = mw.col.get_note(nid)
        except Exception:
            continue
        src = n["Source"] if "Source" in n else ""
        i = src.find("nid:")
        if i >= 0:
            num = "".join(ch for ch in src[i + 4:i + 24] if ch.isdigit())
            cids = n.card_ids()
            if num and cids:
                out.setdefault(int(num), cids[0])
    return out


def find_sources(data: dict) -> dict:
    """Resolve the launcher's source choice to notes. Returns notes (ordered), missing QIDs and an error."""
    col = mw.col
    kind = data.get("source") or "qids"
    excl = _mcq_clause()
    groups: list[tuple[str, list[int]]] = []  # (qid or "", card ids)
    missing: list[str] = []
    if kind == "qids":
        qids = ai_core.parse_qids(str(data.get("qids") or ""))
        if not qids:
            return {"error": "Paste one or more UWorld question IDs (QIDs)."}
        for q in qids:
            cids = list(col.find_cards(f'"tag:*UWorld*::{q}" {excl}'))
            if cids:
                groups.append((q, cids))
            else:
                missing.append(q)
    elif kind == "missed":
        days = max(1, min(int(data.get("days") or 7), 365))
        groups.append(("", list(col.find_cards(f"rated:{days}:1 {excl}"))))
    else:
        q = str(data.get("search") or "").strip()
        if not q:
            return {"error": "Type an Anki search, e.g. deck:current or tag:Cardio*."}
        try:
            groups.append(("", list(col.find_cards(f"({q}) {excl}"))))
        except Exception as e:
            return {"error": f"Anki couldn't run that search: {e}"}
    seen: set[int] = set()
    notes: list[dict] = []
    for qid, cids in groups:
        for cid in sorted(cids):
            nid = col.db.scalar("select nid from cards where id = ?", cid)
            if nid in seen:
                continue
            seen.add(nid)
            notes.append({"nid": nid, "cid": cid, "qid": qid})
    return {"notes": notes, "missing": missing}


def preview(data: dict) -> dict:
    r = find_sources(data)
    if r.get("error"):
        return r
    limit = max(1, min(int(data.get("limit") or 20), MAX_QUESTIONS))
    notes = r["notes"][:limit]
    have = _existing_ai()
    reuse = sum(1 for n in notes if n["nid"] in have)
    new = len(notes) - reuse
    return {"found": len(r["notes"]), "use": len(notes), "reuse": reuse, "new": new, "missing": r["missing"],
            "est_low": round(new * 0.03, 2), "est_high": round(new * 0.06, 2), "key": key_status()}


# ----------------------------------------------------------------------------- generation job


class Job:
    def __init__(self, win, notes: list[dict], reuse: list[int]):
        self.id = str(int(time.time() * 1000))
        self.win = win
        self.notes = notes          # to generate: {nid, qid, text, topics}
        self.cids: list[int] = list(reuse)
        self.reused = len(reuse)
        self.made = 0
        self.skipped = 0
        self.done = 0
        self.cost = 0.0
        self.error = ""
        self.cancel = threading.Event()

    def js(self, fn: str, payload: dict) -> None:
        def run():
            try:
                self.win.web.eval(f"window.BSExam && BSExam.{fn}({json.dumps(payload)})")
            except Exception:
                pass
        mw.taskman.run_on_main(run)

    def progress(self) -> None:
        self.js("aiProgress", {"done": self.done, "total": len(self.notes), "made": self.made,
                               "skipped": self.skipped, "cost": round(self.cost, 2)})


def _save(job: Job, batch: list[dict], qs: list[dict]) -> None:
    """Main thread: add the valid questions of one batch as notes."""
    col = mw.col
    nt = notetype.ensure_notetype(col)
    did = col.decks.id(AI_DECK)
    by_index = {}
    for q in qs:
        try:
            by_index.setdefault(int(q.get("card")), q)
        except Exception:
            continue
    reqs, notes = [], []
    for i, src in enumerate(batch, 1):
        v = ai_core.validate(by_index.get(i) or {})
        if not v:
            job.skipped += 1
            continue
        note = col.new_note(nt)
        note["Question"] = v["stem"]
        note["Choices"] = "<br>".join(v["choices"])
        note["Answer"] = v["answer"]
        note["Explanation"] = v["explanation"]
        note["Objective"] = v["objective"]
        note["Source"] = ("Written by Claude from your Anki card (nid:%d)%s. AI-generated: check anything that "
                          "surprises you against your resources." % (src["nid"], f", UWorld QID {src['qid']}" if src["qid"] else ""))
        tags = [AI_TAG] + [t.replace(" ", "_") for t in (v["discipline"], v["system"]) if t]
        if src["qid"]:
            tags.append(QID_TAG + src["qid"])
        note.tags = list(dict.fromkeys(tags))
        reqs.append(AddNoteRequest(note=note, deck_id=did))
        notes.append(note)
    if reqs:
        col.add_notes(reqs)
        for n in notes:
            job.cids.extend(n.card_ids()[:1])
        job.made += len(reqs)


def _worker(job: Job, key: str) -> None:
    batches = [job.notes[i:i + ai_core.BATCH] for i in range(0, len(job.notes), ai_core.BATCH)]

    def one(batch):
        if job.cancel.is_set():
            return batch, None, None
        try:
            qs, usage = ai_core.call(key, batch, post=post_override)
            return batch, qs, usage
        except ai_core.ApiError as e:
            if e.fatal:
                job.cancel.set()
            return batch, None, e

    with ThreadPoolExecutor(max_workers=WORKERS) as ex:
        futs = [ex.submit(one, b) for b in batches]
        for f in as_completed(futs):
            batch, qs, extra = f.result()
            if isinstance(extra, ai_core.ApiError):
                job.error = job.error or str(extra)
            if qs is not None:
                job.cost += ai_core.cost_usd(extra or {})
                ev = threading.Event()

                def save(batch=batch, qs=qs):
                    try:
                        _save(job, batch, qs)
                    finally:
                        ev.set()
                mw.taskman.run_on_main(save)
                ev.wait(60)
            elif extra is None and job.cancel.is_set():
                pass
            else:
                job.skipped += len(batch)
            job.done += len(batch)
            job.progress()


def start(win, data: dict) -> dict:
    """Main thread. Collect card text, then generate in the background."""
    global _job
    if _job is not None and not _job.cancel.is_set() and _job.done < len(_job.notes):
        return {"error": "Questions are already being written. Wait for them to finish or cancel."}
    r = find_sources(data)
    if r.get("error"):
        return r
    limit = max(1, min(int(data.get("limit") or 20), MAX_QUESTIONS))
    have = _existing_ai()
    reuse, todo = [], []
    for n in r["notes"][:limit]:
        if n["nid"] in have and data.get("reuse", True):
            reuse.append(have[n["nid"]])
            continue
        try:
            card = mw.col.get_card(n["cid"])
            text = ai_core.card_text(card.answer())
            topics = _topics(card.note().tags)
        except Exception:
            continue
        if len(text) < 15:
            continue
        todo.append({"nid": n["nid"], "qid": n["qid"], "text": text, "topics": topics})
    if not reuse and not todo:
        return {"error": "No matching Anki cards were found." + (f" No cards are tagged with QID {', '.join(r['missing'][:10])}." if r["missing"] else "")}
    key = get_key()
    if todo and not key:
        return {"error": "Add your Claude API key first (the key button on this panel)."}
    notetype.ensure_notetype(mw.col)
    job = Job(win, todo, reuse)
    _job = job
    if todo:
        t = threading.Thread(target=_run, args=(job, key), daemon=True)
        t.start()
    else:
        mw.taskman.run_on_main(lambda: _finish(job))
    return {"job": job.id, "total": len(todo), "reuse": len(reuse), "missing": r["missing"]}


def _run(job: Job, key: str) -> None:
    try:
        _worker(job, key)
    except Exception as e:  # never leave the UI waiting
        job.error = job.error or f"Unexpected error: {e}"
    mw.taskman.run_on_main(lambda: _finish(job))


def _finish(job: Job) -> None:
    try:
        mw.update_undo_actions()
        if mw.state in ("deckBrowser", "overview"):
            mw.reset()
    except Exception:
        pass
    job.done = len(job.notes)
    job.js("aiDone", {"cids": job.cids, "made": job.made, "reused": job.reused, "skipped": job.skipped,
                      "cost": round(job.cost, 2), "error": job.error, "cancelled": job.cancel.is_set() and not job.error})


def cancel() -> bool:
    if _job is not None:
        _job.cancel.set()
        return True
    return False
