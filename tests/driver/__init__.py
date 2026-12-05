"""Test driver add-on: runs end-to-end checks inside real (headless) Anki, then exits.

Installed next to the add-on only by tests/run_tests.py. Results go to $BSIM_OUT/results.json.
"""
import json
import os
import time
import traceback

from aqt import gui_hooks, mw
from aqt.qt import QTimer

OUT = os.environ.get("BSIM_OUT", "/tmp")
checks: list[dict] = []
errors: list[str] = []


def check(name, ok, detail=""):
    checks.append({"name": name, "ok": bool(ok), "detail": str(detail)[:400]})


def shot(widget, name):
    try:
        widget.grab().save(os.path.join(OUT, name + ".png"))
    except Exception as e:  # pragma: no cover
        errors.append(f"screenshot {name}: {e}")


def finish():
    with open(os.path.join(OUT, "results.json"), "w") as f:
        json.dump({"checks": checks, "errors": errors}, f, indent=1)
    try:
        mw.col.close(downgrade=False)
    except Exception:
        pass
    os._exit(0)


def run(gen):
    def step(val=None):
        try:
            cmd = gen.send(val)
        except StopIteration:
            finish()
            return
        except Exception:
            errors.append(traceback.format_exc())
            finish()
            return
        kind = cmd[0]
        if kind == "wait":
            QTimer.singleShot(cmd[1], step)
        elif kind == "js":
            cmd[1].evalWithCallback(cmd[2], lambda r: QTimer.singleShot(0, lambda: step(r)))
        elif kind == "until":
            web, expr, timeout = cmd[1], cmd[2], cmd[3] if len(cmd) > 3 else 8000
            t0 = time.time()

            def poll(r=None):
                if r:
                    QTimer.singleShot(0, lambda: step(r))
                elif time.time() - t0 > timeout / 1000:
                    QTimer.singleShot(0, lambda: step(None))
                else:
                    QTimer.singleShot(100, lambda: web.evalWithCallback(expr, poll))

            web.evalWithCallback(expr, poll)

    QTimer.singleShot(0, step)


def key_js(key, code="", alt=False):
    return ("document.dispatchEvent(new KeyboardEvent('keydown',{key:%r,code:%r,altKey:%s,bubbles:true}));true"
            % (key, code, "true" if alt else "false"))


def click_text_js(selector, text):
    return ("(function(){var b=[].slice.call(document.querySelectorAll(%r)).filter(function(x){return x.textContent.trim()==%r})[0];"
            "if(b){b.click();return true}return false})()" % (selector, text))


def scenario():
    from block_sim import common, exam, notetype, reviewer  # noqa: F401

    yield ("wait", 1500)
    col = mw.col
    # ---------------------------------------------------------------- starter import
    n = exam.import_starter()
    check("starter questions imported", n == 32, n)
    check("starter import is idempotent", exam.import_starter() == 0)
    nt = col.models.by_name(notetype.NOTETYPE_NAME)
    check("note type created with fields", nt and [f["name"] for f in nt["flds"]] == notetype.FIELDS)
    bad = []
    for nid in col.find_notes("tag:BlockSim_Starter"):
        note = col.get_note(nid)
        ch = notetype.split_choices(note["Choices"])
        a = notetype.answer_index(note["Answer"])
        if not (len(ch) >= 4 and 0 <= a < len(ch)):
            bad.append(nid)
    check("every starter question parses (≥4 choices, valid answer)", not bad, bad)

    # ---------------------------------------------------------------- test mode
    revlog_before = col.db.scalar("select count() from revlog")
    exam.open_window()
    win = exam._window
    web = win.web
    ok = yield ("until", web, "!!document.querySelector('.bs-hero') && document.body.textContent.indexOf('32 questions')>=0")
    check("Test mode launcher renders with question count", ok)
    shot(win, "01_launcher")
    yield ("js", web, click_text_js(".bs-seg button", "Custom"))
    yield ("wait", 300)
    yield ("js", web, """(function(){var f=[].slice.call(document.querySelectorAll('.bs-field input'));
        function set(i,v){f[i].value=v;f[i].dispatchEvent(new Event('change'))}
        set(0,5);set(1,10);set(2,2);return f.length})()""")
    ok = yield ("until", web, "document.body.textContent.indexOf('10 questions in 2 blocks')>=0")
    check("pool count and block plan shown", ok)
    yield ("js", web, click_text_js("button", "Start test"))
    ok = yield ("until", web, "!!document.getElementById('bs-root') && document.getElementById('bs-item').textContent")
    check("exam interface opens", ok == "Item 1 of 5", ok)
    sub = yield ("js", web, "document.getElementById('bs-sub').textContent")
    check("block header", sub == "Block 1 of 2", sub)
    tv = yield ("js", web, "document.querySelector('#bs-timer .bs-tv').textContent")
    check("countdown timer running", tv and tv.startswith("00:"), tv)
    shot(win, "02_exam_question")
    # answer with keyboard: 'a' selects choice A
    yield ("js", web, key_js("a"))
    sel = yield ("js", web, "!!document.querySelector('.bs-choice.bs-sel')")
    check("letter key selects an answer choice", sel)
    # right-click strike-out on choice B
    yield ("js", web, "var c=document.querySelectorAll('.bs-choice')[1];c.dispatchEvent(new MouseEvent('contextmenu',{bubbles:true}));true")
    st = yield ("js", web, "!!document.querySelectorAll('.bs-choice')[1].classList.contains('bs-struck')")
    check("right-click strikes out a choice", st)
    yield ("js", web, "BS.ui().mark.click();true")
    mk = yield ("js", web, "document.querySelector('.bs-nav-item.bs-cur').classList.contains('bs-marked')")
    check("Mark flags the item in the navigator", mk)
    # labs panel
    yield ("js", web, "document.getElementById('bs-b-labs').click();true")
    rows = yield ("until", web, "document.querySelectorAll('.bs-labs-table tbody tr').length")
    check("Lab Values panel lists serum values", (rows or 0) > 40, rows)
    yield ("js", web, "var s=document.querySelector('.bs-labs-tools input');s.value='ferritin';s.dispatchEvent(new Event('input'));true")
    hits = yield ("js", web, "document.querySelectorAll('.bs-labs-table mark').length")
    check("lab search highlights matches", (hits or 0) >= 2, hits)
    shot(win, "03_exam_labs")
    yield ("js", web, "document.querySelector('#bs-side .bs-x').click();true")
    calc = yield ("js", web, "BS.evaluate('2+3*4') + BS.evaluate('√(16)+2^3') + BS.evaluate('(140-(102+8))')")
    check("calculator evaluates expressions", calc == 14 + 12 + 30, calc)
    # highlight via selection
    yield ("js", web, """(function(){var s=document.querySelector('.bs-stem');var r=document.createRange();
        r.setStart(s.firstChild,0);r.setEnd(s.firstChild,10);var sel=getSelection();sel.removeAllRanges();sel.addRange(r);
        s.dispatchEvent(new MouseEvent('mouseup',{bubbles:true,button:0}));return true})()""")
    yield ("wait", 100)
    hl = yield ("js", web, "document.querySelectorAll('.bs-stem mark.bs-hl').length")
    check("selecting stem text highlights it", (hl or 0) >= 1, hl)
    # navigate away and back: highlight persists
    yield ("js", web, key_js("ArrowRight"))
    yield ("js", web, key_js("ArrowLeft"))
    hl2 = yield ("js", web, "document.querySelectorAll('.bs-stem mark.bs-hl').length")
    check("highlights persist when returning to an item", (hl2 or 0) >= 1, hl2)
    # answer remaining items of block 1
    for _ in range(4):
        yield ("js", web, key_js("ArrowRight"))
        yield ("js", web, key_js("b"))
    yield ("js", web, key_js("ArrowRight"))  # past the last item -> end block dialog
    ok = yield ("until", web, "!!document.querySelector('.bs-modal')")
    txt = yield ("js", web, "document.querySelector('.bs-modal-body').textContent")
    check("end-of-block dialog reports unanswered/marked", ok and "0 unanswered" in (txt or "") and "1 marked" in (txt or ""), txt)
    yield ("js", web, click_text_js(".bs-modal button", "End block"))
    ok = yield ("until", web, "document.body.textContent.indexOf('Block 1 of 2 complete')>=0")
    check("break screen between blocks", ok)
    shot(win, "04_break")
    yield ("js", web, click_text_js("button", "Start block 2"))
    ok = yield ("until", web, "document.getElementById('bs-sub') && document.getElementById('bs-sub').textContent")
    check("block 2 starts", ok == "Block 2 of 2", ok)
    for i in range(5):
        if i < 4:
            yield ("js", web, key_js("c"))
        yield ("js", web, key_js("ArrowRight"))
    yield ("until", web, "!!document.querySelector('.bs-modal')")
    yield ("js", web, click_text_js(".bs-modal button", "End block"))
    ok = yield ("until", web, "!!document.querySelector('.bs-stats')")
    check("results screen after last block", ok)
    shot(win, "05_results")
    rev = col.db.scalar("select count() from revlog") - revlog_before
    check("test results graded in Anki (new cards → 10 reviews)", rev == 10, rev)
    st = common.store()
    done = [t for t in st.data["tests"].values() if t.get("status") == "done"]
    check("test saved to history", len(done) == 1 and len(done[0]["results"]) == 10)
    eases = [e for (e,) in col.db.execute("select ease from revlog order by id desc limit 10")]
    check("graded with Again/Hard/Good only", set(eases) <= {1, 2, 3}, eases)
    # review mode
    yield ("js", web, click_text_js("button", "Review all"))
    ok = yield ("until", web, "!!document.querySelector('.bs-verdict')")
    check("review shows verdict and explanation", ok)
    has_ok = yield ("js", web, "!!document.querySelector('.bs-choice.bs-correct')")
    check("review marks the correct choice", has_ok)
    shot(win, "06_review")
    win.busy = None
    win.close()
    yield ("wait", 500)

    # ---------------------------------------------------------------- reviewer skin, plain cards
    common.set_key("reviewer_skin", True)
    col.decks.select(col.decks.id("Plain Cards"))
    mw.moveToState("review")
    rweb = mw.reviewer.web
    ok = yield ("until", rweb, "!!document.querySelector('#bs-content #qa') && document.getElementById('bs-item').textContent")
    check("reviewer skin wraps Anki's #qa", ok == "Item 1 of 40", ok)
    yield ("wait", 300)
    check("Anki toolbars hidden in exam skin", not mw.toolbarWeb.isVisible() and not mw.bottomWeb.isVisible())
    shot(mw, "07_reviewer_question")
    mw.reviewer.onEnterKey()
    ok = yield ("until", rweb, "document.querySelectorAll('#bs-rate .bs-rbtn').length==4 && 4")
    check("rating buttons appear after Show Answer", ok == 4, ok)
    shot(mw, "08_reviewer_answer")
    mw.reviewer._answerCard(3)
    ok = yield ("until", rweb, "document.getElementById('bs-item').textContent=='Item 2 of 40' && !!document.querySelector('.bs-nav-item.bs-r3')")
    dbg = yield ("js", rweb, "document.getElementById('bs-item').textContent + ' | ' + [].map.call(document.querySelectorAll('.bs-nav-item'),function(x){return x.className}).slice(0,3).join(',')")
    check("next card advances navigator and colours rating", ok, dbg)
    # typing in notes pauses Anki shortcuts
    yield ("js", rweb, "document.getElementById('bs-b-notes').click();document.querySelector('#bs-notes textarea').focus();true")
    yield ("wait", 900)  # offscreen windows get no focus events; the page's 500 ms focus poll catches it
    en = [s.isEnabled() for s in mw.stateShortcuts]
    ae = yield ("js", rweb, "document.activeElement && document.activeElement.tagName")
    check("Anki shortcuts paused while typing in Notes", en and not any(en), f"{en[:5]} typing={reviewer.S.typing} active={ae}")
    yield ("js", rweb, "document.activeElement.blur();true")
    yield ("wait", 900)
    en = [s.isEnabled() for s in mw.stateShortcuts]
    check("Anki shortcuts restored after leaving Notes", en and all(en))
    # look back at item 1 read-only
    yield ("js", rweb, "document.getElementById('bs-b-prev').click();true")
    ok = yield ("until", rweb, "!!document.querySelector('.bs-readonly-banner')")
    check("Previous shows earlier item read-only", ok)
    revn = col.db.scalar("select count() from revlog")
    mw.reviewer._answerCard(3)  # pressing a rating while looking back must not grade
    yield ("wait", 200)
    check("rating key while looking back does not grade", col.db.scalar("select count() from revlog") == revn)

    # ---------------------------------------------------------------- reviewer skin, MCQ card
    col.decks.select(col.decks.id(exam.STARTER_DECK))
    mw.moveToState("review")
    ok = yield ("until", rweb, "!!window.bsimCard && document.querySelectorAll('#qa .bsim-choice').length")
    check("MCQ template renders choices in reviewer", (ok or 0) >= 4, ok)
    card = mw.reviewer.card
    ans = notetype.answer_index(card.note()["Answer"])
    en = {s.key().toString(): s.isEnabled() for s in mw.stateShortcuts}
    check("letter shortcuts paused on MCQ question", en.get("E") is False and en.get("Space", True), en)
    wrong = 0 if ans != 0 else 1
    # Anki 25.09 builds the skin a moment after the card appears; press again until the page responds.
    seldbg = yield ("until", rweb, "(" + key_js("abcdefghij"[wrong]).replace(";true", "") +
                    ", window.bsimCard && window.bsimCard.selected() === %d ? 'ok' : '')" % wrong)
    check("letter key selects MCQ choice in reviewer", seldbg == "ok", seldbg)
    shot(mw, "09_reviewer_mcq_question")
    mw.reviewer.onEnterKey()
    ok = yield ("until", rweb, "document.getElementById('bsim-result') && document.getElementById('bsim-result').getAttribute('data-correct')")
    check("MCQ answer side reports incorrect choice", ok == "0", ok)
    yield ("wait", 300)
    check("wrong MCQ answer makes Space default to Again", mw.reviewer._defaultEase() == 1, mw.reviewer._defaultEase())
    sug = yield ("js", rweb, "(document.querySelector('.bs-rbtn.bs-suggest')||{}).textContent||''")
    check("Again button highlighted as suggestion", (sug or "").startswith("Again"), sug)
    shot(mw, "10_reviewer_mcq_answer")

    # ---------------------------------------------------------------- skin off
    reviewer.set_enabled(False)
    ok = yield ("until", rweb, "!document.getElementById('bs-root') && !!document.getElementById('qa')")
    check("turning the skin off restores Anki's reviewer", ok)
    yield ("wait", 300)
    check("Anki bottom bar visible again", mw.bottomWeb.isVisible())
    en = [s.isEnabled() for s in mw.stateShortcuts]
    check("all Anki shortcuts enabled with skin off", all(en))


def _start():
    run(scenario())


gui_hooks.profile_did_open.append(lambda: QTimer.singleShot(500, _start))
