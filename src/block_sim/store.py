"""Per-profile add-on data (tests, per-question status), kept OUTSIDE the Anki collection.

Stored as JSON in this add-on's user_files/profiles/<profile>/ folder, written atomically.
It holds card ids, answers, timings and your notes; never card content.
"""

from __future__ import annotations

import json
import os
import re
import tempfile
import time
from typing import Any

SCHEMA = 1


def _safe(name: str) -> str:
    return re.sub(r"[^A-Za-z0-9_.-]+", "_", name or "default")[:80] or "default"


class Store:
    def __init__(self, base: str, profile: str) -> None:
        self.profile = profile
        self.dir = os.path.join(base, "profiles", _safe(profile))
        self.path = os.path.join(self.dir, "data.json")
        self.data: dict[str, Any] = {"schema": SCHEMA, "tests": {}, "status": {}, "marks": {}, "last_selection": {}}
        self._load()

    # ------------------------------------------------------------------ io
    def _load(self) -> None:
        try:
            with open(self.path, encoding="utf-8") as f:
                d = json.load(f)
            if isinstance(d, dict):
                self.data.update(d)
        except (OSError, ValueError):
            pass
        for k, v in (("tests", {}), ("status", {}), ("marks", {}), ("last_selection", {})):
            if not isinstance(self.data.get(k), dict):
                self.data[k] = v

    def save(self) -> None:
        os.makedirs(self.dir, exist_ok=True)
        fd, tmp = tempfile.mkstemp(prefix=".data-", suffix=".json", dir=self.dir)
        try:
            with os.fdopen(fd, "w", encoding="utf-8") as f:
                json.dump(self.data, f, ensure_ascii=False, separators=(",", ":"))
            os.replace(tmp, self.path)
        except Exception:
            try:
                os.unlink(tmp)
            except OSError:
                pass
            raise

    # ------------------------------------------------------------------ tests
    def new_test(self, meta: dict) -> str:
        tid = time.strftime("%Y%m%d-%H%M%S") + f"-{int(time.time() * 1000) % 1000:03d}"
        while tid in self.data["tests"]:
            tid += "x"
        self.data["tests"][tid] = {"id": tid, "created": time.time(), "status": "active", **meta}
        self.save()
        return tid

    def test(self, tid: str) -> dict | None:
        t = self.data["tests"].get(str(tid))
        return t if isinstance(t, dict) else None

    def update_test(self, tid: str, **kw: Any) -> None:
        t = self.test(tid)
        if t is None:
            return
        t.update(kw)
        self.save()

    def delete_test(self, tid: str) -> None:
        self.data["tests"].pop(str(tid), None)
        self.save()

    def history(self) -> list[dict]:
        out = []
        for t in self.data["tests"].values():
            if t.get("status") not in ("done", "suspended", "active"):
                continue
            res = t.get("results") or []
            n = len(res) if res else len(t.get("cids") or [])
            correct = sum(1 for r in res if r.get("correct"))
            status = "suspended" if t.get("status") in ("suspended", "active") else "done"
            out.append({
                "id": t["id"], "status": status, "label": t.get("label", ""), "n": n, "correct": correct,
                "pct": round(100 * correct / n) if n and res else 0,
                "date": time.strftime("%b %d, %Y %H:%M", time.localtime(t.get("finished") or t.get("created") or 0)),
                "ts": t.get("finished") or t.get("created") or 0,
            })
        out.sort(key=lambda x: x["ts"], reverse=True)
        return out

    # ------------------------------------------------------------------ per-card status
    def record_results(self, tid: str, results: list[dict]) -> None:
        st = self.data["status"]
        marks = self.data["marks"]
        for r in results:
            cid = str(r.get("cid"))
            if not cid or cid == "None":
                continue
            prev = st.get(cid) or {}
            st[cid] = {
                "last": "omitted" if r.get("sel") is None else ("correct" if r.get("correct") else "incorrect"),
                "n": int(prev.get("n", 0)) + 1,
                "first": prev.get("first") or ("correct" if r.get("correct") else "incorrect"),
                "t": time.time(),
                "test": tid,
            }
            if r.get("marked"):
                marks[cid] = True
            else:
                marks.pop(cid, None)
        self.save()

    def status_of(self, cid: int) -> str:
        s = self.data["status"].get(str(cid))
        if not s:
            return "unused"
        return "correct" if s.get("last") == "correct" else "incorrect"

    def is_marked(self, cid: int) -> bool:
        return bool(self.data["marks"].get(str(cid)))
