"""The "Block Sim MCQ" note type: one-best-answer vignettes that work everywhere.

The card template itself is interactive (pick a choice, right-click / long-press to strike
out, reveal to see correct vs. chosen), so it works on AnkiMobile and AnkiDroid with no
add-on. On desktop the add-on adds the full exam interface and timed Test mode on top.

Fields
  Question     the vignette and question stem (HTML allowed, images allowed)
  Choices      one answer choice per line; "A. ", "A) " or "(A) " prefixes are optional
  Answer       the letter of the correct choice (e.g. C)
  Explanation  shown after answering
  Objective    optional "educational objective" take-away
  Source       optional (book, qbank id, lecture)
"""

from __future__ import annotations

NOTETYPE_NAME = "Block Sim MCQ"
FIELDS = ["Question", "Choices", "Answer", "Explanation", "Objective", "Source"]
TEMPLATE_VERSION = 3  # bump when the template below changes; existing note types are updated

_SCRIPT = r"""
<script>
(function () {
  var root = document.querySelector('.bsim-card');
  if (!root || root.getAttribute('data-ready')) return;
  root.setAttribute('data-ready', '1');
  var isBack = !!document.getElementById('bsim-answer-src');
  var src = document.getElementById('bsim-choices-src');
  var list = document.getElementById('bsim-choices');
  var stem = document.querySelector('.bsim-stem');
  var key = 'bsim:' + ((stem && stem.textContent) || '').replace(/\s+/g, ' ').slice(0, 160);
  var store = window.__bsimStore = window.__bsimStore || {};
  function load() {
    var v = store[key];
    if (!v) { try { v = JSON.parse(sessionStorage.getItem(key) || 'null'); } catch (e) { v = null; } }
    return v || { sel: null, strike: [] };
  }
  function save(v) {
    store[key] = v;
    try { sessionStorage.setItem(key, JSON.stringify(v)); } catch (e) {}
  }
  function parse(html) {
    var t = html.replace(/<\/(div|p|li)>/gi, '\n').replace(/<br\s*\/?>/gi, '\n')
                .replace(/<(div|p|li|ol|ul)[^>]*>/gi, '\n').replace(/<\/(ol|ul)>/gi, '\n');
    var lines = t.split('\n').map(function (s) { return s.replace(/&nbsp;/g, ' ').trim(); })
                 .filter(function (s) { return s.replace(/<[^>]*>/g, '').trim().length; });
    // Strip "A." / "B)" / "(C)" labels only when EVERY line is labelled in order, so a
    // choice such as "E. coli" or "S. aureus" is never mangled.
    var re = /^\(?([A-Za-z])[\.\):]\s+/;
    var labelled = lines.length > 0 && lines.every(function (s, i) {
      var m = re.exec(s.replace(/<[^>]*>/g, ''));
      return m && m[1].toUpperCase() === 'ABCDEFGHIJKLMNOPQRSTUVWXYZ'[i];
    });
    return labelled ? lines.map(function (s) { return s.replace(/^((?:<[^>]*>)*)\s*\(?[A-Za-z][\.\):]\s+/, '$1'); }) : lines;
  }
  var choices = parse(src ? src.innerHTML : '');
  var st = load();
  if (!isBack) { st = { sel: null, strike: [] }; save(st); }
  var letters = 'ABCDEFGHIJKLMNOPQRSTUVWXYZ';
  var ansText = isBack ? document.getElementById('bsim-answer-src').textContent : '';
  var m = /[A-Za-z]/.exec(ansText.replace(/<[^>]*>/g, ''));
  var ans = m ? letters.indexOf(m[0].toUpperCase()) : -1;
  list.innerHTML = '';
  choices.forEach(function (html, i) {
    var li = document.createElement('li');
    li.className = 'bsim-choice';
    li.setAttribute('data-i', i);
    li.innerHTML = '<span class="bsim-radio"></span><span class="bsim-letter">' + letters[i] +
                   '.</span> <span class="bsim-text">' + html + '</span>';
    list.appendChild(li);
  });
  function paint() {
    var items = list.querySelectorAll('.bsim-choice');
    for (var i = 0; i < items.length; i++) {
      var el = items[i];
      el.classList.toggle('sel', st.sel === i);
      el.classList.toggle('struck', st.strike.indexOf(i) >= 0);
      if (isBack) {
        el.classList.toggle('correct', i === ans);
        el.classList.toggle('wrong', st.sel === i && i !== ans);
      }
    }
  }
  if (!isBack) {
    list.addEventListener('click', function (e) {
      var li = e.target.closest && e.target.closest('.bsim-choice');
      if (!li) return;
      if (e.altKey) { toggleStrike(+li.getAttribute('data-i')); return; }
      var i = +li.getAttribute('data-i');
      st.sel = (st.sel === i) ? null : i;
      st.strike = st.strike.filter(function (x) { return x !== i; });
      save(st); paint();
      document.dispatchEvent(new CustomEvent('bsim:choice', { detail: { index: st.sel } }));
    });
    list.addEventListener('contextmenu', function (e) {
      var li = e.target.closest && e.target.closest('.bsim-choice');
      if (!li) return;
      e.preventDefault();
      toggleStrike(+li.getAttribute('data-i'));
    });
  }
  function toggleStrike(i) {
    var k = st.strike.indexOf(i);
    if (k >= 0) st.strike.splice(k, 1); else { st.strike.push(i); if (st.sel === i) st.sel = null; }
    save(st); paint();
  }
  window.bsimCard = {
    choose: function (i) { if (!isBack && i >= 0 && i < choices.length) { st.sel = i; save(st); paint(); } },
    selected: function () { return st.sel; },
    count: function () { return choices.length; }
  };
  paint();
  if (isBack) {
    var res = document.getElementById('bsim-result');
    var correct = st.sel !== null && st.sel === ans;
    res.setAttribute('data-chosen', st.sel === null ? '' : letters[st.sel]);
    res.setAttribute('data-answer', ans >= 0 ? letters[ans] : '');
    res.setAttribute('data-correct', st.sel === null ? '' : (correct ? '1' : '0'));
    res.className = 'bsim-result ' + (st.sel === null ? 'none' : (correct ? 'ok' : 'bad'));
    res.innerHTML = st.sel === null
      ? 'Correct answer: <b>' + (ans >= 0 ? letters[ans] : '?') + '</b> <span class="bsim-sub">(no choice selected)</span>'
      : (correct ? '✓ Correct' : '✗ Incorrect') + ' <span class="bsim-sub">— you chose ' + letters[st.sel] +
        ', correct answer is ' + (ans >= 0 ? letters[ans] : '?') + '</span>';
  }
})();
</script>
"""

FRONT = """<div class="bsim-card">
<div class="bsim-stem">{{Question}}</div>
<div id="bsim-choices-src" hidden>{{Choices}}</div>
<ol class="bsim-choices" id="bsim-choices"></ol>
</div>
""" + _SCRIPT

BACK = """<div class="bsim-card">
<div class="bsim-stem">{{Question}}</div>
<div id="bsim-choices-src" hidden>{{Choices}}</div>
<div id="bsim-answer-src" hidden>{{Answer}}</div>
<ol class="bsim-choices" id="bsim-choices"></ol>
<div id="bsim-result" class="bsim-result"></div>
<div class="bsim-expl">
{{#Explanation}}<div class="bsim-expl-body">{{Explanation}}</div>{{/Explanation}}
{{#Objective}}<div class="bsim-objective"><div class="bsim-h">Educational objective</div>{{Objective}}</div>{{/Objective}}
{{#Source}}<div class="bsim-source">Source: {{Source}}</div>{{/Source}}
</div>
</div>
""" + _SCRIPT

CSS = """.card {
  font-family: "Segoe UI", Arial, Helvetica, sans-serif;
  font-size: 17px; line-height: 1.55; color: #1a1a1a; background: #fff; text-align: left;
}
.bsim-card { max-width: 860px; margin: 0 auto; padding: 8px 4px 24px; }
.bsim-stem { margin-bottom: 18px; }
.bsim-stem img { max-width: 100%; height: auto; }
.bsim-choices { list-style: none; padding: 0; margin: 0 0 14px;
  border: 1px solid #c9d3de; border-radius: 4px; display: inline-block; min-width: min(420px, 100%); }
.bsim-choice { display: flex; align-items: baseline; gap: 6px; padding: 7px 14px 7px 10px; cursor: pointer;
  user-select: none; -webkit-user-select: none; border-left: 4px solid transparent; }
.bsim-choice:hover { background: #f1f5fa; }
.bsim-radio { flex: none; width: 13px; height: 13px; border: 1.5px solid #6b7785; border-radius: 50%;
  position: relative; top: 2px; box-sizing: border-box; }
.bsim-choice.sel .bsim-radio { border-color: #0b63b6; background: radial-gradient(#0b63b6 40%, transparent 46%); }
.bsim-letter { flex: none; font-weight: 600; min-width: 1.3em; }
.bsim-choice.struck .bsim-text, .bsim-choice.struck .bsim-letter { text-decoration: line-through; color: #8a8f96; }
.bsim-choice.correct { background: #e7f6ea; border-left-color: #1e8e3e; }
.bsim-choice.correct .bsim-letter::after { content: " ✓"; color: #1e8e3e; }
.bsim-choice.wrong { background: #fdeceb; border-left-color: #c5221f; }
.bsim-choice.wrong .bsim-letter::after { content: " ✗"; color: #c5221f; }
.bsim-result { font-weight: 600; margin: 4px 0 14px; padding: 8px 12px; border-radius: 4px; }
.bsim-result.ok { background: #e7f6ea; color: #136c2e; }
.bsim-result.bad { background: #fdeceb; color: #a1160f; }
.bsim-result.none { background: #eef2f6; color: #2b3a4a; }
.bsim-sub { font-weight: 400; }
.bsim-expl { border-top: 1px solid #d6dde5; padding-top: 12px; }
.bsim-objective { margin-top: 14px; padding: 10px 12px; background: #f3f7fb; border-left: 4px solid #0b63b6; }
.bsim-h { font-weight: 700; margin-bottom: 4px; }
.bsim-source { margin-top: 12px; font-size: 13px; color: #667; }
.nightMode .card, .nightMode.card { background: #1f2329; color: #e6e6e6; }
.nightMode .bsim-choices { border-color: #3c4652; }
.nightMode .bsim-choice:hover { background: #2a313a; }
.nightMode .bsim-choice.correct { background: #15361f; }
.nightMode .bsim-choice.wrong { background: #3d1a19; }
.nightMode .bsim-result.ok { background: #15361f; color: #9be3ad; }
.nightMode .bsim-result.bad { background: #3d1a19; color: #ffb3ad; }
.nightMode .bsim-result.none, .nightMode .bsim-objective { background: #262d36; color: #e6e6e6; }
"""


def ensure_notetype(col) -> dict:
    """Create the note type, or update its template/CSS if an older version is installed.
    Field contents of existing notes are never touched."""
    mm = col.models
    nt = mm.by_name(NOTETYPE_NAME)
    if nt is None:
        nt = mm.new(NOTETYPE_NAME)
        for f in FIELDS:
            mm.add_field(nt, mm.new_field(f))
        t = mm.new_template("Vignette")
        t["qfmt"], t["afmt"] = FRONT, BACK
        mm.add_template(nt, t)
        nt["css"] = CSS
        nt["bsim_version"] = TEMPLATE_VERSION
        mm.add(nt)
        return mm.by_name(NOTETYPE_NAME)
    if nt.get("bsim_version") != TEMPLATE_VERSION:
        names = [f["name"] for f in nt["flds"]]
        for f in FIELDS:
            if f not in names:
                mm.add_field(nt, mm.new_field(f))
        if nt["tmpls"]:
            nt["tmpls"][0]["qfmt"], nt["tmpls"][0]["afmt"] = FRONT, BACK
        nt["css"] = CSS
        nt["bsim_version"] = TEMPLATE_VERSION
        mm.update_dict(nt)
    return mm.by_name(NOTETYPE_NAME)


# ----------------------------------------------------------------------------- parsing (Python side)

import html as _html
import re as _re

_TAG = _re.compile(r"<[^>]+>")
_PREFIX = _re.compile(r"^\s*\(?([A-Za-z])[\.\):]\s+")
LETTERS = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"


def split_choices(field_html: str) -> list[str]:
    """Same rules as the template script: one choice per line / <div> / <br>."""
    t = _re.sub(r"(?i)</(div|p|li)>", "\n", field_html or "")
    t = _re.sub(r"(?i)<br\s*/?>", "\n", t)
    t = _re.sub(r"(?i)<(div|p|li|ol|ul)[^>]*>", "\n", t)
    t = _re.sub(r"(?i)</(ol|ul)>", "\n", t)
    lines = [ln.replace("&nbsp;", " ").strip() for ln in t.split("\n")]
    lines = [ln for ln in lines if _TAG.sub("", ln).strip()]
    labelled = bool(lines) and all(
        (m := _PREFIX.match(_TAG.sub("", ln))) and m.group(1).upper() == LETTERS[i] for i, ln in enumerate(lines)
    )
    if labelled:
        lines = [_re.sub(r"^((?:<[^>]*>)*)\s*\(?[A-Za-z][\.\):]\s+", r"\1", ln) for ln in lines]
    return lines


def answer_index(field_html: str) -> int:
    m = _re.search(r"[A-Za-z]", _html.unescape(_TAG.sub("", field_html or "")))
    return LETTERS.index(m.group(0).upper()) if m else -1


def is_mcq_notetype(nt: dict | None) -> bool:
    if not nt:
        return False
    names = {f["name"] for f in nt.get("flds", [])}
    return {"Question", "Choices", "Answer"} <= names
