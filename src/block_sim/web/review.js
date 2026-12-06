/* Block Simulator: exam-style skin around Anki's own reviewer (#qa stays Anki's). */
(function () {
  "use strict";
  if (window.BSReview) return;
  var el = BS.el, esc = BS.esc;
  var R = { st: null, base: 0, tick: null, hl: [], cid: null, ro: null };
  var LET = "ABCDEFGHIJ";

  function boot() {
    var qa = document.getElementById("qa");
    if (!qa || !document.body) { setTimeout(boot, 30); return; }
    var pauseBtn = BS.btn("bs-b-pause", "Pause", "pause", function () { BS.send("pause", { on: !(R.st && R.st.paused) }); }, "Pause (Alt+Shift+P)");
    var endBtn = BS.btn("bs-b-end", "End Block", "stop", endAsk, "End this session and return to the deck overview");
    var testBtn = BS.btn("bs-b-test", "Test mode", "suspend", function () { BS.send("test_mode"); }, "Open Test mode (qbank-style blocks)");
    var exitBtn = BS.btn("bs-b-exit", "Normal reviewer", "exit", function () { BS.send("exit_skin"); }, "Switch back to Anki's normal reviewer");
    BS.build({ mode: "review", onPrev: prev, onNext: next, onMark: function () { BS.send("mark"); },
      onNotesSave: function (cid, text) { BS.send("note", { cid: cid, text: text }); },
      onHighlight: rememberHighlights, onKey: key, onRemote: remote, onPause: function (v) { BS.send("pause", { on: v }); },
      bottomRight: [pauseBtn, testBtn, exitBtn, endBtn] });
    var content = document.getElementById("bs-content");
    var ro = el("div", { id: "bs-ro", style: "display:none" });
    content.appendChild(ro);
    ["_mark", "_flag"].forEach(function (id) { var m = document.getElementById(id); if (m) content.appendChild(m); });
    content.appendChild(qa);
    R.ro = ro;
    // Tell Python when focus is in a tool so Anki's single-key shortcuts never fire there.
    var typing = false;
    function checkFocus() {
      var t = document.activeElement, on = !!(t && t !== document.body && BS.isTyping(t));
      if (on !== typing) { typing = on; BS.send("typing", { on: on }); }
    }
    document.addEventListener("focusin", checkFocus, true);
    document.addEventListener("focusout", function () { setTimeout(checkFocus, 0); }, true);
    document.addEventListener("mousedown", function (e) {
      // clicking back onto the card returns keyboard focus to Anki
      if (!BS.isTyping(e.target) && document.activeElement && BS.isTyping(document.activeElement)) document.activeElement.blur();
    }, true);
    document.addEventListener("bsim:choice", function () { /* template selected a choice */ });
    // Anki fades #qa in (opacity 0 -> 1) once a card has rendered and its scripts have run.
    // (Anki empties its onShownHook list on every card, so we watch the element instead.)
    var shownT;
    new MutationObserver(function () {
      if (qa.style.opacity === "1" || qa.style.opacity === "") { clearTimeout(shownT); shownT = setTimeout(afterShown, 0); }
    }).observe(qa, { attributes: true, attributeFilter: ["style"] });
    R.tick = setInterval(function () { paintTimer(); checkFocus(); }, 500);
    R.built = true;
    if (R.early) { var e = R.early; R.early = null; update(e); }
    BS.send("ready");
  }

  // ------------------------------------------------------------------ state from Python
  function update(st) {
    if (!R.built) { R.early = st; return; }  // chrome not built yet: apply right after boot
    var prevCid = R.cid;
    if (st.readonly == null && R.roIdx != null) {  // Python moved on (new card, undo...): leave look-back
      R.roIdx = null; R.ro.style.display = "none"; R.ro.innerHTML = "";
      document.getElementById("qa").style.display = "";
    }
    R.st = st; R.base = Date.now();
    if (st.cid !== prevCid) { R.hl = []; R.cid = st.cid; }
    var n = st.items.length, size = st.size;
    BS.setHeader("Item " + (st.idx + 1) + " of " + size, "Block " + st.block + (st.counts ? " · " + (st.counts[0] + st.counts[1] + st.counts[2]) + " due" : ""));
    BS.setMark(st.marked);
    var nav = [];
    for (var i = 0; i < size; i++) {
      var it = st.items[i];
      var cls = !it ? "bs-future" : (it.ease ? "bs-r" + it.ease : "");
      nav.push({ label: String(i + 1), cls: cls, title: !it ? "Not reached yet" : (it.ease ? ["", "Again", "Hard", "Good", "Easy"][it.ease] : "Current") });
    }
    BS.setNav(nav, st.idx, function (i) { if (i < st.idx && st.items[i] && st.items[i].ease) BS.send("readonly", { idx: i }); else if (i === st.idx) live(); });
    document.getElementById("bs-b-prev").disabled = st.idx === 0;
    document.getElementById("bs-b-next").disabled = !R.roIdx && R.roIdx !== 0;
    BS.setPaused(st.paused);
    var pb = document.getElementById("bs-b-pause"); if (pb) pb.classList.toggle("bs-active", !!st.paused);
    var notes = BS.notes(); if (notes && st.cid != null) notes.load(st.cid, st.note);
    paintRate();
    paintTimer();
    if (st.blockDone) blockDone(st.blockDone);
  }
  function paintTimer() {
    var st = R.st; if (!st) return;
    var el2 = st.paused ? st.elapsed : st.elapsed + (Date.now() - R.base);
    if (st.minutes) { var left = st.minutes * 60000 - el2; BS.setTimer(left >= 0 ? "Block Time Remaining:" : "Over time:", Math.abs(left), left < 5 * 60000); }
    else BS.setTimer("Block Time Elapsed:", el2, false);
  }
  function paintRate() {
    var st = R.st, box = document.getElementById("bs-rate"); if (!box) return;
    box.innerHTML = "";
    if (R.roIdx != null) {
      box.appendChild(el("button", { class: "bs-rbtn bs-primary", text: "Back to current item", onclick: live }));
      return;
    }
    if (st.side === "question") {
      var lbl = st.mcq ? "Submit" : "Show Answer";
      box.appendChild(el("button", { class: "bs-rbtn bs-primary", title: "Space / Enter", html: esc(lbl) + "<small>Space</small>", onclick: function () { pycmd("ans"); } }));
      return;
    }
    (st.buttons || []).forEach(function (b) {
      var sug = st.suggest === b.ease;
      box.appendChild(el("button", { class: "bs-rbtn" + (sug ? " bs-suggest" : ""), "data-ease": b.ease,
        title: b.label + " (" + b.ease + ")" + (sug ? " — suggested from your answer" : ""),
        html: esc(b.label) + "<small>" + (st.showIvl && b.ivl ? esc(b.ivl) : b.ease) + "</small>",
        onclick: function () { pycmd("ease" + b.ease); } }));
    });
  }

  // ------------------------------------------------------------------ card shown (question or answer)
  function afterShown() {
    reapplyHighlights();
    var res = document.getElementById("bsim-result");
    if (res && R.roIdx == null) {
      var c = res.getAttribute("data-correct");
      var v = c === "1" ? true : c === "0" ? false : null;
      BS.send("mcq", { correct: v });
      if (R.st) { R.st.suggest = v === null ? null : (v ? 3 : 1); paintRate(); }
    }
    var main = document.getElementById("bs-main");
    if (main && R.st && R.st.side === "question") main.scrollTop = 0;
  }
  function rememberHighlights() {
    var qa = document.getElementById("qa"); if (!qa) return;
    R.hl = Array.prototype.map.call(qa.querySelectorAll("mark.bs-hl"), function (m) { return [m.textContent, m.getAttribute("data-c")]; });
  }
  function reapplyHighlights() {
    // Carry question-side highlights over to the answer side where the same text is present.
    var qa = document.getElementById("qa"); if (!qa || !R.hl.length) return;
    R.hl.forEach(function (h) {
      var text = h[0]; if (!text || text.length < 2) return;
      var walker = document.createTreeWalker(qa, NodeFilter.SHOW_TEXT, null);
      while (walker.nextNode()) {
        var n = walker.currentNode, i = n.nodeValue.indexOf(text);
        if (i < 0 || (n.parentNode.closest && n.parentNode.closest("mark.bs-hl,script,style"))) continue;
        var mid = n.splitText(i); mid.splitText(text.length);
        var m = document.createElement("mark"); m.className = "bs-hl"; m.setAttribute("data-c", h[1]);
        mid.parentNode.insertBefore(m, mid); m.appendChild(mid);
        break;
      }
    });
  }

  // ------------------------------------------------------------------ previous items (read-only)
  function prev() {
    var st = R.st; if (!st) return;
    var target = (R.roIdx != null ? R.roIdx : st.idx) - 1;
    if (target >= 0 && st.items[target] && st.items[target].ease) BS.send("readonly", { idx: target });
  }
  function next() {
    var st = R.st; if (!st || R.roIdx == null) return;
    var target = R.roIdx + 1;
    if (target >= st.idx) live(); else BS.send("readonly", { idx: target });
  }
  function showReadonly(idx, html, rating) {
    R.roIdx = idx;
    var qa = document.getElementById("qa"); qa.style.display = "none";
    R.ro.style.display = "";
    R.ro.innerHTML = "";
    R.ro.appendChild(el("div", { class: "bs-readonly-banner" }, [
      el("span", { html: "Item " + (idx + 1) + " · rated <b>" + esc(rating) + "</b> · read-only (nothing is recorded)" }),
      el("button", { class: "bs-pbtn", text: "Back to current item", onclick: live })]));
    var holder = el("div", { class: "bs-ro-card" });
    holder.innerHTML = html;
    R.ro.appendChild(holder);
    // re-run template scripts (e.g. the MCQ template) for this copy
    Array.prototype.forEach.call(holder.querySelectorAll("script"), function (old) {
      var s = document.createElement("script");
      if (old.src) s.src = old.src; else s.textContent = old.textContent;
      old.parentNode.replaceChild(s, old);
    });
    BS.setHeader("Item " + (idx + 1) + " of " + R.st.size, "Block " + R.st.block + " · reviewing");
    document.getElementById("bs-b-prev").disabled = idx === 0;
    document.getElementById("bs-b-next").disabled = false;
    BS.setNav(navItems(), idx, null);
    paintRate();
    document.getElementById("bs-main").scrollTop = 0;
  }
  function navItems() {
    var st = R.st, out = [];
    for (var i = 0; i < st.size; i++) { var it = st.items[i]; out.push({ label: String(i + 1), cls: !it ? "bs-future" : (it.ease ? "bs-r" + it.ease : "") }); }
    return out;
  }
  function live() {
    if (R.roIdx == null) return;
    R.roIdx = null;
    R.ro.style.display = "none"; R.ro.innerHTML = "";
    document.getElementById("qa").style.display = "";
    BS.send("live");
    if (R.st) update(R.st);
  }

  // ------------------------------------------------------------------ block end / end session
  function blockDone(s) {
    BS.send("locked", { on: true });
    var mins = Math.floor(s.ms / 60000), secs = Math.round((s.ms % 60000) / 1000);
    var html = "<p><b>" + s.n + "</b> cards in " + mins + " min " + secs + " s (" + Math.round(s.ms / 1000 / Math.max(1, s.n)) + " s per card).</p>" +
      "<table class='bs-table' style='width:100%'><tr><td>Again</td><td><b>" + s.again + "</b></td><td>Hard</td><td><b>" + s.hard + "</b></td>" +
      "<td>Good</td><td><b>" + s.good + "</b></td><td>Easy</td><td><b>" + s.easy + "</b></td></tr></table>" +
      "<p style='color:#5f6b78;font-size:13px'>Take a short break if you need one: the next block's timer starts when you continue.</p>";
    BS.modal("Block " + s.block + " complete", html, [{ label: "End session", value: "end" }, { label: "Start next block", value: "go", primary: true }])
      .then(function (v) { if (v === "end") BS.send("end"); else BS.send("block_ack"); });
  }
  function endAsk() {
    var st = R.st || { items: [] };
    var done = st.items.filter(function (i) { return i.ease; }).length;
    BS.modal("End block?", "<p>You rated <b>" + done + "</b> card" + (done === 1 ? "" : "s") + " in this block. Your ratings are already saved in Anki; ending simply returns to the deck overview.</p>",
      [{ label: "Return to block", value: false }, { label: "End block", value: true, primary: true }]).then(function (ok) { if (ok) BS.send("end"); });
  }

  // ------------------------------------------------------------------ keys (Anki keeps Space/Enter/1–4/U etc.)
  function key(e) {
    var code = e.code || "";
    if (e.altKey && !e.ctrlKey && !e.metaKey) {
      if (code === "KeyL") { BS.toggleLabs(); return true; }
      if (code === "KeyC") { var w = BS.calc(); if (BS.toggleWin(w)) w.focus(); return true; }
      if (code === "KeyT") { var nw = BS.notes(); if (BS.toggleWin(nw.win)) nw.focus(); return true; }
      if (code === "KeyM") { BS.send("mark"); return true; }
      if (code === "KeyP" && e.shiftKey) { BS.send("pause", { on: !(R.st && R.st.paused) }); return true; }
      if (code === "KeyP" || code === "BracketLeft") { prev(); return true; }
      if (code === "KeyN" || code === "BracketRight") { next(); return true; }
      return false;
    }
    if (e.ctrlKey || e.metaKey) return false;
    // MCQ question: Anki's single-key shortcuts are paused by the add-on, so letters/digits pick a choice.
    // Detect from the DOM rather than pushed state, which can arrive a moment after the card is shown.
    var onMcqQuestion = window.bsimCard && document.querySelector("#qa .bsim-card") &&
      !document.getElementById("bsim-answer-src") && !(R.st && R.st.side === "answer");
    if (onMcqQuestion && R.roIdx == null) {
      var i = -1;
      if (/^[a-jA-J]$/.test(e.key)) i = LET.indexOf(e.key.toUpperCase());
      else if (/^[1-9]$/.test(e.key)) i = +e.key - 1;
      if (i >= 0 && i < window.bsimCard.count()) { window.bsimCard.choose(i); return true; }
    }
    return false;
  }

  // Remote control. Keys Anki binds itself (Space, Enter, 1-4) are handled by Anki before they reach the page.
  function onMcqQuestion() {
    return !!(window.bsimCard && document.querySelector("#qa .bsim-card") && !document.getElementById("bsim-answer-src") &&
      !(R.st && R.st.side === "answer"));
  }
  function remote(a) {
    var ro = R.roIdx != null;
    if (a === "up" || a === "down") {
      if (!ro && onMcqQuestion()) {
        var n = window.bsimCard.count(), s = window.bsimCard.selected(), d = a === "down" ? 1 : -1;
        var i = (s === null || s === undefined) ? (d > 0 ? 0 : n - 1) : (s + d + n) % n;
        window.bsimCard.choose(i);
        var c = document.querySelectorAll("#qa .bsim-choice")[i];
        if (c && c.scrollIntoView) c.scrollIntoView({ block: "nearest", behavior: "smooth" });
      } else BS.scrollMain(a === "up" ? -1 : 1);
      return true;
    }
    if (a === "prev") { prev(); return true; }
    if (a === "next" || a === "confirm") {
      if (ro) { if (a === "next") next(); else live(); } else BS.send("remote", { a: "confirm" });
      return true;
    }
    if (a === "again" || a === "hard" || a === "good" || a === "easy" || a === "undo") {
      if (!ro) BS.send("remote", { a: a });
      return true;
    }
    if (a === "mark") { BS.send("mark"); return true; }
    if (a === "labs") { BS.toggleLabs(); return true; }
    return false;
  }

  window.BSReview = { update: update, showReadonly: showReadonly, live: live };
  boot();
})();
