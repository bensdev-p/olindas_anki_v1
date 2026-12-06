/* Block Simulator: Test mode (qbank-style blocks built from your Block Sim MCQ notes). */
(function () {
  "use strict";
  var el = BS.el, esc = BS.esc, call = BS.call;
  var LET = "ABCDEFGHIJKLMNOPQRSTUVWXYZ";
  var S = { init: null, sel: null, test: null, timer: null, saveTimer: null };

  var PRESETS = {
    step1: { name: "Step 1", perBlock: 40, minutes: 60, blocks: 7, breakMin: 45,
      help: "Up to 40 items per 60-minute block, 7 blocks, 45 min break time (+15 min if you skip the tutorial)." },
    step2: { name: "Step 2 CK", perBlock: 40, minutes: 60, blocks: 8, breakMin: 45,
      help: "Up to 40 items per 60-minute block, 8 blocks, 45 min break time (+15 min if you skip the tutorial)." },
    step3: { name: "Step 3 (day 1)", perBlock: 39, minutes: 60, blocks: 6, breakMin: 45,
      help: "Foundations of Independent Practice: 38–39 items per 60-minute block, 6 blocks." },
    shelf: { name: "Shelf exam", perBlock: 110, minutes: 165, blocks: 1, breakMin: 0,
      help: "NBME clinical subject exam pace: 110 items in 2 h 45 min (90 s per item)." },
    custom: { name: "Custom", perBlock: 20, minutes: 30, blocks: 1, breakMin: 0, help: "Choose your own block size and time." },
  };

  // ------------------------------------------------------------------ launcher
  function defaults() {
    var saved = (S.init && S.init.last_selection) || {};
    var d = { mode: "timed", preset: "step1", perBlock: 40, minutes: 60, blocks: 1, breakMin: 45, secPerQ: 90,
      pool: { unused: true, incorrect: true, marked: true, correct: false }, dueFirst: true, tags: [], decks: [] };
    for (var k in saved) if (k in d) d[k] = saved[k];
    return d;
  }
  function launcher() {
    stopTimers();
    document.documentElement.classList.remove("bs-on");
    document.body.className = "bs-app";
    document.body.innerHTML = "";
    var I = S.init;
    if (!S.sel) S.sel = defaults();
    var sel = S.sel;
    var hero = el("div", { class: "bs-hero" }, [
      el("div", {}, [el("h1", { text: "Block Simulator — Create Test" }),
        el("div", { class: "bs-sub2", text: I.total + " question" + (I.total === 1 ? "" : "s") + " in your collection · " +
          I.profile })]),
      el("div", { class: "bs-grow" }),
      el("button", { class: "bs-link", text: "Remote setup", onclick: function () { BS.remoteSetup(); } }),
      el("button", { class: "bs-link", text: "How to add questions", onclick: helpAdd }),
      el("button", { class: "bs-link", text: "Settings", onclick: settings }),
    ]);
    document.body.appendChild(hero);
    var page = el("div", { class: "bs-page" });
    document.body.appendChild(page);
    var cols = el("div", { class: "bs-cols" });
    page.appendChild(cols);
    var left = el("div"), right = el("div");
    cols.appendChild(left); cols.appendChild(right);

    if (!I.total) {
      left.appendChild(el("div", { class: "bs-cardbox" }, [
        el("h2", { text: "No questions yet" }),
        el("p", { html: "Test mode uses notes of the <b>Block Sim MCQ</b> note type (a vignette, answer choices, " +
          "the correct letter and an explanation). Import the 32 original starter vignettes to try it now, then add your own." }),
        el("div", { class: "bs-row" }, [el("button", { class: "bs-pbtn bs-big", text: "Import starter questions", onclick: function () {
          call("import_starter").then(function (r) { if (r && r.init) { S.init = r.init; BS.toast(r.message || "Imported"); launcher(); } }); } }),
          el("button", { class: "bs-pbtn bs-ghost", text: "How to add your own", onclick: helpAdd })]),
      ]));
    }

    // --- mode
    var modeBox = el("div", { class: "bs-cardbox" }, [el("h2", { text: "Test mode" })]);
    var seg = el("div", { class: "bs-seg" });
    [["timed", "Timed (exam)"], ["tutor", "Tutor"]].forEach(function (m) {
      seg.appendChild(el("button", { class: sel.mode === m[0] ? "bs-cur" : "", text: m[1], onclick: function () { sel.mode = m[0]; launcher(); } }));
    });
    modeBox.appendChild(seg);
    modeBox.appendChild(el("div", { class: "bs-help", html: sel.mode === "timed"
      ? "Like test day: a countdown per block, no feedback until the block ends, then a full review with explanations."
      : "See the answer and explanation after each question. The timer counts up (or down, if you set a time)." }));

    // --- format
    var fmt = el("div", { class: "bs-row" });
    var segP = el("div", { class: "bs-seg" });
    Object.keys(PRESETS).forEach(function (k) {
      segP.appendChild(el("button", { class: sel.preset === k ? "bs-cur" : "", text: PRESETS[k].name, onclick: function () {
        sel.preset = k; var p = PRESETS[k];
        sel.perBlock = p.perBlock; sel.minutes = p.minutes; sel.breakMin = p.breakMin;
        if (k === "custom" || k === "shelf") sel.blocks = 1;
        launcher(); } }));
    });
    modeBox.appendChild(el("h2", { text: "Exam format", style: "margin-top:16px" }));
    modeBox.appendChild(segP);
    modeBox.appendChild(el("div", { class: "bs-help", text: PRESETS[sel.preset].help }));
    function numField(label, key, min, max, title) {
      var inp = el("input", { type: "number", min: min, max: max, value: sel[key], title: title || "" });
      inp.addEventListener("change", function () {
        var v = Math.max(min, Math.min(max, parseInt(inp.value, 10) || min)); inp.value = v; sel[key] = v;
        if (key !== "blocks") sel.preset = "custom";
        refreshCount();
      });
      return el("label", { class: "bs-field" }, [label, inp]);
    }
    fmt.appendChild(numField("Questions per block", "perBlock", 1, 200));
    fmt.appendChild(numField(sel.mode === "tutor" ? "Minutes per block (0 = untimed)" : "Minutes per block", "minutes", sel.mode === "tutor" ? 0 : 1, 600));
    fmt.appendChild(numField("Blocks", "blocks", 1, 10, "Run several blocks back-to-back with a shared break-time pool, like test day."));
    if (sel.blocks > 1) fmt.appendChild(numField("Break pool (min)", "breakMin", 0, 180));
    modeBox.appendChild(fmt);
    var pace = el("div", { class: "bs-help" });
    modeBox.appendChild(pace);
    left.appendChild(modeBox);
    left.appendChild(aiBox());

    // --- pool
    var poolBox = el("div", { class: "bs-cardbox" });
    var countEl = el("span", { class: "bs-count" });
    poolBox.appendChild(el("h2", {}, [el("span", { text: "Question pool" }), countEl]));
    var poolRow = el("div", { class: "bs-row" });
    var poolLabels = [["unused", "Unused"], ["incorrect", "Incorrect"], ["marked", "Marked"], ["correct", "Correct"]];
    var poolNums = {};
    poolLabels.forEach(function (p) {
      var cb = el("input", { type: "checkbox" }); cb.checked = !!sel.pool[p[0]];
      var n = el("span", { class: "bs-n" }); poolNums[p[0]] = n;
      cb.addEventListener("change", function () { sel.pool[p[0]] = cb.checked; refreshCount(); });
      poolRow.appendChild(el("label", { class: "bs-chk" }, [cb, p[1], n]));
    });
    poolBox.appendChild(poolRow);
    var due = el("input", { type: "checkbox" }); due.checked = !!sel.dueFirst;
    due.addEventListener("change", function () { sel.dueFirst = due.checked; refreshCount(); });
    var dueN = el("span", { class: "bs-n" });
    poolBox.appendChild(el("div", { class: "bs-row" }, [el("label", { class: "bs-chk", title: "Fill the test with cards Anki has due today first, so blocks double as your spaced-repetition reviews." }, [due, "Due in Anki today first", dueN])]));
    poolBox.appendChild(el("div", { class: "bs-help", text: "Status comes from your previous Block Sim tests. \"Marked\" includes items you marked in a test and notes with Anki's marked tag." }));
    left.appendChild(poolBox);

    // --- subjects / systems (tags)
    var tagBox = el("div", { class: "bs-cardbox" }, [el("h2", {}, [el("span", { text: "Subjects & systems" }),
      el("span", { class: "bs-count", text: sel.tags.length ? sel.tags.length + " selected" : "All" })])]);
    var chips = el("div", { class: "bs-chips" });
    if (!I.tags.length) chips.appendChild(el("div", { class: "bs-empty", text: "Tag your questions (e.g. Cardiology, Pharmacology) to filter by subject." }));
    I.tags.forEach(function (t) {
      var on = sel.tags.indexOf(t.tag) >= 0;
      chips.appendChild(el("button", { class: "bs-chip" + (on ? " bs-cur" : ""), title: t.tag, html: esc(t.label) + '<span class="bs-n">' + t.count + "</span>",
        onclick: function () { var i = sel.tags.indexOf(t.tag); if (i >= 0) sel.tags.splice(i, 1); else sel.tags.push(t.tag); launcher(); } }));
    });
    tagBox.appendChild(chips);
    if (sel.tags.length) tagBox.appendChild(el("button", { class: "bs-link2", text: "Clear subject filter", onclick: function () { sel.tags = []; launcher(); } }));
    left.appendChild(tagBox);

    if (I.decks.length > 1) {
      var deckBox = el("div", { class: "bs-cardbox" }, [el("h2", {}, [el("span", { text: "Decks" }),
        el("span", { class: "bs-count", text: sel.decks.length ? sel.decks.length + " selected" : "All" })])]);
      var dchips = el("div", { class: "bs-chips" });
      I.decks.forEach(function (d) {
        var on = sel.decks.indexOf(d.id) >= 0;
        dchips.appendChild(el("button", { class: "bs-chip" + (on ? " bs-cur" : ""), html: esc(d.name) + '<span class="bs-n">' + d.count + "</span>",
          onclick: function () { var i = sel.decks.indexOf(d.id); if (i >= 0) sel.decks.splice(i, 1); else sel.decks.push(d.id); launcher(); } }));
      });
      deckBox.appendChild(dchips);
      left.appendChild(deckBox);
    }

    var startBtn = el("button", { class: "bs-pbtn bs-big", text: "Start test", onclick: function () { startTest(); } });
    var startInfo = el("div", { class: "bs-help", style: "margin:0" });
    left.appendChild(el("div", { class: "bs-cardbox" }, [el("div", { class: "bs-start" }, [startBtn, startInfo])]));

    function refreshCount() {
      var perQ = sel.minutes ? Math.round(sel.minutes * 60 / Math.max(1, sel.perBlock)) : 0;
      pace.textContent = sel.minutes ? "Pace: " + perQ + " s per question" + (perQ < 80 ? " (faster than test day)" : perQ > 100 ? " (more generous than test day)" : " (test-day pace ≈ 90 s)") : "Untimed";
      call("pool", filters()).then(function (r) {
        if (!r) return;
        poolLabels.forEach(function (p) { poolNums[p[0]].textContent = r.status[p[0]]; });
        dueN.textContent = r.due;
        countEl.textContent = r.available + " available";
        var want = sel.perBlock * sel.blocks;
        var n = Math.min(want, r.available);
        var blocks = Math.ceil(n / Math.max(1, sel.perBlock));
        startBtn.disabled = n === 0;
        startInfo.innerHTML = n === 0 ? "No questions match these filters." :
          "<b>" + n + "</b> question" + (n === 1 ? "" : "s") + " in " + blocks + " block" + (blocks === 1 ? "" : "s") +
          (n < want ? " (only " + r.available + " available)" : "") + (sel.minutes ? " · " + sel.minutes + " min per block" : "");
      });
    }
    refreshCount();

    // --- right column: suspended, history, performance
    var hist = I.history || [];
    var susp = hist.filter(function (h) { return h.status === "suspended"; });
    if (susp.length) {
      var sb = el("div", { class: "bs-cardbox" }, [el("h2", { text: "Suspended tests" })]);
      susp.forEach(function (h) {
        sb.appendChild(el("div", { class: "bs-row" }, [el("span", { text: h.date + " · " + h.label }),
          el("button", { class: "bs-pbtn", text: "Resume", onclick: function () { resume(h.id); } }),
          el("button", { class: "bs-link2 bs-danger", text: "Discard", onclick: function () { discard(h.id); } })]));
      });
      right.appendChild(sb);
    }
    var hb = el("div", { class: "bs-cardbox" }, [el("h2", {}, [el("span", { text: "Previous tests" }),
      el("span", { class: "bs-count", text: hist.filter(function (h) { return h.status === "done"; }).length + " completed" })])]);
    var done = hist.filter(function (h) { return h.status === "done"; });
    if (!done.length) hb.appendChild(el("div", { class: "bs-empty", text: "Your completed tests will appear here, with full review." }));
    else {
      var t = el("table", { class: "bs-table" });
      t.innerHTML = "<thead><tr><th>Date</th><th>Test</th><th>Score</th><th></th></tr></thead>";
      var tb = el("tbody");
      done.slice(0, 25).forEach(function (h) {
        var cls = h.pct >= 70 ? "bs-ok" : h.pct >= 55 ? "bs-warn" : "bs-bad";
        var tr = el("tr", { class: "bs-click", title: "Review this test", onclick: function () { reviewTest(h.id); }, html:
          "<td>" + esc(h.date) + "</td><td>" + esc(h.label) + "</td><td><span class='bs-pill " + cls + "'>" + h.pct + "%</span> <small>" +
          h.correct + "/" + h.n + "</small></td><td><span class='bs-link2'>Review</span></td>" });
        tb.appendChild(tr);
      });
      t.appendChild(tb); hb.appendChild(t);
    }
    right.appendChild(hb);
    var perf = I.perf || [];
    var pb = el("div", { class: "bs-cardbox" }, [el("h2", {}, [el("span", { text: "Performance by subject" }),
      el("span", { class: "bs-count", text: "first attempts" })])]);
    if (!perf.length) pb.appendChild(el("div", { class: "bs-empty", text: "Complete a test to see your strengths and weaknesses by tag." }));
    else {
      var pt = el("table", { class: "bs-table" });
      pt.innerHTML = "<thead><tr><th>Subject</th><th>Items</th><th>Correct</th><th></th></tr></thead>";
      var ptb = el("tbody");
      perf.forEach(function (p) {
        var pct = Math.round(100 * p.correct / Math.max(1, p.n));
        ptb.appendChild(el("tr", { html: "<td>" + esc(p.label) + "</td><td>" + p.n + "</td><td>" + pct + "%</td><td><span class='bs-bar-wrap'><span class='bs-bar-fill' style='width:" + pct + "%'></span></span></td>" }));
      });
      pt.appendChild(ptb); pb.appendChild(pt);
      pb.appendChild(el("div", { class: "bs-help", text: "Small samples are noisy; percentages are not predictions of exam scores." }));
    }
    right.appendChild(pb);
  }

  // ------------------------------------------------------------------ Claude question writer
  var AI = null;
  function aiState() {
    if (!AI) {
      var p = BS.prefs.ai || {};
      AI = { source: p.source || "qids", qids: "", days: p.days || 7, search: p.search || "deck:current", limit: p.limit || 20,
        key: null, job: null };
    }
    return AI;
  }
  function aiSave() { BS.setPref("ai", { source: AI.source, days: AI.days, search: AI.search, limit: AI.limit }); }
  function aiData() {
    return { source: AI.source, qids: AI.qids, days: AI.days, search: AI.search, limit: AI.limit };
  }
  function aiBox() {
    var a = aiState();
    var keyBtn = el("button", { class: "bs-link2", onclick: aiKeyDialog });
    var box = el("div", { class: "bs-cardbox bs-ai", id: "bs-ai" }, [el("h2", {}, [el("span", { text: "Write questions with Claude" }), keyBtn])]);
    function paintKey() {
      keyBtn.textContent = a.key && a.key.set ? "API key " + (a.key.hint || "saved") : "Add API key";
      keyBtn.classList.toggle("bs-danger", !(a.key && a.key.set));
    }
    if (a.key) paintKey(); else call("ai_key", {}).then(function (k) { a.key = k || { set: false }; paintKey(); });
    box.appendChild(el("div", { class: "bs-help", style: "margin-top:0", html:
      "Claude writes an <b>original</b> exam-style vignette (5 choices, answer, explanation, objective) from each Anki card, " +
      "then starts a test with them using the mode and format above. Questions are saved in <i>Block Simulator::AI Questions</i>, " +
      "so they join your question pool and are never paid for twice." }));
    var seg = el("div", { class: "bs-seg" });
    [["qids", "UWorld QIDs"], ["missed", "Missed in Anki"], ["search", "Anki search"]].forEach(function (m) {
      seg.appendChild(el("button", { class: a.source === m[0] ? "bs-cur" : "", text: m[1], onclick: function () {
        a.source = m[0]; aiSave(); var nb = aiBox(); box.replaceWith(nb); } }));
    });
    box.appendChild(seg);
    var input;
    if (a.source === "qids") {
      input = el("textarea", { class: "bs-ai-in", rows: 3, placeholder: "Paste QIDs from a UWorld block, e.g. 12345, 23456, 34567" });
      input.value = a.qids;
      input.addEventListener("input", function () { a.qids = input.value; later(); });
      box.appendChild(input);
      box.appendChild(el("div", { class: "bs-help", text: "Uses the AnKing cards tagged with these QIDs (…::#UWorld::…::QID). Paste only the ones you missed for a focused review." }));
    } else if (a.source === "missed") {
      input = el("input", { type: "number", min: 1, max: 365, value: a.days });
      input.addEventListener("change", function () { a.days = Math.max(1, Math.min(365, parseInt(input.value, 10) || 7)); input.value = a.days; aiSave(); later(); });
      box.appendChild(el("div", { class: "bs-row" }, [el("label", { class: "bs-field" }, ["Cards you pressed Again on in the last (days)", input])]));
    } else {
      input = el("input", { type: "text", class: "bs-ai-in", value: a.search, placeholder: "deck:current" });
      input.addEventListener("input", function () { a.search = input.value; aiSave(); later(); });
      box.appendChild(input);
      box.appendChild(el("div", { class: "bs-help", text: "Any Anki Browser search, e.g. deck:current is:due, tag:#AK_Step1_v12::#B&B::03_Cardio*" }));
    }
    var lim = el("input", { type: "number", min: 1, max: 80, value: a.limit });
    lim.addEventListener("change", function () { a.limit = Math.max(1, Math.min(80, parseInt(lim.value, 10) || 20)); lim.value = a.limit; aiSave(); later(); });
    var go = el("button", { class: "bs-pbtn bs-big", text: "Write questions & start test", onclick: aiGenerate });
    box.appendChild(el("div", { class: "bs-row", style: "align-items:flex-end" }, [el("label", { class: "bs-field" }, ["Max questions", lim]), go]));
    var info = el("div", { class: "bs-help bs-ai-info" });
    box.appendChild(info);
    var tmr = null;
    function later() { clearTimeout(tmr); tmr = setTimeout(refresh, 350); }
    function refresh() {
      if (a.source === "qids" && !/\d/.test(a.qids)) { info.textContent = ""; go.disabled = true; return; }
      call("ai_preview", aiData()).then(function (r) {
        if (!r) return;
        if (r.error) { info.textContent = r.error; go.disabled = true; return; }
        go.disabled = !r.use;
        var parts = [];
        parts.push(r.found ? "<b>" + r.found + "</b> matching card" + (r.found === 1 ? "" : "s") + (r.found > r.use ? " (using the first " + r.use + ")" : "") : "No matching cards");
        if (r.missing && r.missing.length) parts.push("no cards tagged with QID " + esc(r.missing.slice(0, 8).join(", ")) + (r.missing.length > 8 ? "…" : ""));
        if (r.reuse) parts.push(r.reuse + " already written (free)");
        if (r.new) parts.push(r.new + " to write, est. $" + r.est_low.toFixed(2) + "–$" + r.est_high.toFixed(2) + " of API credit");
        info.innerHTML = parts.join(" · ");
      });
    }
    refresh();
    return box;
  }
  function aiKeyDialog() {
    var a = aiState();
    var html = "<p>Questions are written with your own <b>Claude API key</b> from the Claude Console (separate from a Claude.ai subscription). " +
      "API use is billed to that account, about 3–6¢ per question.</p>" +
      "<p><a class='bs-link2' id='bs-ai-console'>Open the Claude Console to create a key</a></p>" +
      "<label class='bs-field' style='width:100%'>API key<input id='bs-ai-key' type='password' autocomplete='off' style='width:100%' placeholder='" +
      (a.key && a.key.set ? "Saved (" + esc(a.key.hint || "") + "). Paste a new key to replace it" : "sk-ant-…") + "'></label>" +
      "<p class='bs-help'>The key is stored only on this computer, in the add-on's user_files folder. It is never synced, " +
      "and it is sent only to Anthropic's API.</p>";
    var btns = [{ label: "Cancel", value: false }];
    if (a.key && a.key.set) btns.push({ label: "Remove key", value: "remove" });
    btns.push({ label: "Save", value: true, primary: true });
    var p = BS.modal("Claude API key", html, btns);
    var link = document.getElementById("bs-ai-console");
    if (link) link.onclick = function () { BS.send("open_url", { which: "console" }); };
    var inp = document.getElementById("bs-ai-key");
    if (inp) setTimeout(function () { inp.focus(); }, 30);
    var typed = "";
    if (inp) inp.addEventListener("input", function () { typed = inp.value; });
    p.then(function (v) {
      if (v === "remove") typed = "";
      else if (!v || !typed.trim()) return;
      call("ai_key", { key: v === "remove" ? "" : typed.trim() }).then(function (k) {
        a.key = k; BS.toast(k && k.set ? "API key saved" : "API key removed"); launcher();
      });
    });
  }
  function aiGenerate() {
    var a = aiState();
    call("ai_generate", aiData()).then(function (r) {
      if (!r) return;
      if (r.error) { BS.toast(r.error, 6000); if (/API key/.test(r.error)) aiKeyDialog(); return; }
      a.job = { id: r.job, total: r.total, reuse: r.reuse };
      aiOverlay(r);
    });
  }
  function aiOverlay(r) {
    var back = el("div", { class: "bs-modal-back", id: "bs-ai-overlay" });
    var bar = el("span", { class: "bs-bar-fill", style: "width:0%" });
    var msg = el("div", { class: "bs-ai-msg", text: r.total ? "Claude is writing " + r.total + " question" + (r.total === 1 ? "" : "s") + "…" : "Loading saved questions…" });
    var sub = el("div", { class: "bs-help", text: r.total ? "Usually 1–3 minutes per 5 questions. You can keep this window open while it works." : "" });
    var cancel = el("button", { class: "bs-pbtn bs-ghost", text: "Cancel", onclick: function () {
      cancel.disabled = true; cancel.textContent = "Cancelling…"; BS.send("ai_cancel"); } });
    var box = el("div", { class: "bs-modal", role: "dialog", "aria-label": "Writing questions" }, [
      el("div", { class: "bs-panel-head", text: "Writing questions with Claude" }),
      el("div", { class: "bs-modal-body" }, [msg, el("div", { class: "bs-bar-wrap bs-ai-bar" }, [bar]), sub]),
      el("div", { class: "bs-modal-btns" }, [cancel])]);
    back.appendChild(box);
    document.body.appendChild(back);
    AI.overlay = { back: back, bar: bar, msg: msg, sub: sub };
  }
  function aiProgress(p) {
    var o = AI && AI.overlay; if (!o) return;
    var pct = p.total ? Math.round(100 * p.done / p.total) : 100;
    o.bar.style.width = pct + "%";
    o.msg.textContent = p.done + " of " + p.total + " cards done · " + p.made + " question" + (p.made === 1 ? "" : "s") + " written" +
      (p.skipped ? " · " + p.skipped + " skipped" : "");
    o.sub.textContent = "API cost so far: about $" + (p.cost || 0).toFixed(2);
  }
  function aiDone(d) {
    var o = AI && AI.overlay; if (o) o.back.remove();
    if (AI) { AI.overlay = null; AI.job = null; }
    var n = (d.cids || []).length;
    var summary = [];
    if (d.made) summary.push(d.made + " new question" + (d.made === 1 ? "" : "s"));
    if (d.reused) summary.push(d.reused + " saved earlier");
    if (d.skipped) summary.push(d.skipped + " card" + (d.skipped === 1 ? "" : "s") + " skipped (not suitable for a fair question" + (d.error ? " or failed" : "") + ")");
    if (d.cost) summary.push("about $" + d.cost.toFixed(2) + " of API credit");
    if (!n) {
      BS.modal("No questions written", "<p>" + esc(d.error || (d.cancelled ? "Cancelled." : "Claude didn't find a card it could turn into a fair question.")) + "</p>" +
        (summary.length ? "<p class=bs-help>" + esc(summary.join(" · ")) + "</p>" : ""), [{ label: "OK", value: true, primary: true }]);
      call("init").then(function (i) { if (i) { S.init = i; launcher(); } });
      return;
    }
    var html = "<p>" + esc(summary.join(" · ")) + ".</p>" + (d.error ? "<p class='bs-bad'>" + esc(d.error) + "</p>" : "") +
      (d.cancelled ? "<p>Cancelled: starting with the questions written so far.</p>" : "") +
      "<p class=bs-help>These questions were written by AI from your cards. They are usually accurate, but check anything that " +
      "surprises you against your resources.</p>";
    BS.modal("Questions ready", html, [{ label: "Not now", value: false }, { label: "Start test (" + n + ")", value: true, primary: true }]).then(function (go) {
      call("init").then(function (i) {
        if (i) S.init = i;
        if (go) startTest({ cids: d.cids, label_prefix: "Claude" }); else launcher();
      });
    });
  }

  function filters() {
    var s = S.sel;
    return { pool: s.pool, dueFirst: s.dueFirst, tags: s.tags, decks: s.decks, perBlock: s.perBlock, blocks: s.blocks,
      minutes: s.minutes, mode: s.mode, preset: s.preset, breakMin: s.breakMin };
  }
  function helpAdd() {
    BS.modal("Adding your own questions", [
      "<p>Test mode uses the <b>Block Sim MCQ</b> note type. In Anki choose <i>Add</i>, pick that note type, and fill in:</p>",
      "<ul><li><b>Question</b>: the vignette and question stem (images welcome)</li>",
      "<li><b>Choices</b>: one per line (A., B) labels optional)</li>",
      "<li><b>Answer</b>: the correct letter, e.g. <span class=bs-kbd>C</span></li>",
      "<li><b>Explanation</b>, <b>Objective</b>, <b>Source</b>: optional</li></ul>",
      "<p>Bulk import: <i>File → Import</i> a CSV/TSV with those six columns and choose the Block Sim MCQ note type. ",
      "Tags (e.g. <i>Cardiology Pharmacology</i>) power the subject filter.</p>",
      "<p>The same cards also work in Anki's normal reviewer and on AnkiMobile/AnkiDroid: tap a choice, then show the answer.</p>",
    ].join(""), [{ label: "Close", value: true, primary: true }]);
  }
  function settings() {
    var g = S.init.settings || {};
    var opts = [["due_new", "Only cards that are new or due today (recommended)"], ["all", "Every card in the test"], ["none", "Never: tests don't change scheduling"]];
    var html = "<p><b>Update Anki scheduling with test results</b></p>" + opts.map(function (o) {
      return "<label style='display:block;margin:6px 0'><input type=radio name=gm value='" + o[0] + "'" + (g.grade_mode === o[0] ? " checked" : "") + "> " + esc(o[1]) + "</label>";
    }).join("") +
      "<p class=bs-help>Correct → <b>Good</b>, incorrect or omitted → <b>Again</b>.</p>" +
      "<label style='display:block;margin:6px 0'><input type=checkbox id=bs-mh" + (g.marked_correct_hard ? " checked" : "") + "> Correct but marked (a guess) → <b>Hard</b> instead of Good</label>" +
      "<label style='display:block;margin:6px 0'><input type=checkbox id=bs-allowpause" + (g.allow_pause ? " checked" : "") + "> Allow pausing the block timer (test day has no pause)</label>";
    BS.modal("Settings", html, [{ label: "Cancel", value: false }, { label: "Save", value: true, primary: true }]).then(function (ok) {
      if (!ok) return;
      var gm = document.querySelector("input[name=gm]:checked");
      var data = { grade_mode: gm ? gm.value : g.grade_mode, marked_correct_hard: document.getElementById("bs-mh").checked,
        allow_pause: document.getElementById("bs-allowpause").checked };
      call("settings", data).then(function (s) { if (s) S.init.settings = s; BS.toast("Settings saved"); });
    });
  }

  // ------------------------------------------------------------------ running a test
  function newItemState() { return { sel: null, strike: [], marked: false, ms: 0, revealed: false, hl: null, note: "" }; }
  function startTest(extra) {
    var f = filters();
    if (extra && extra.cids) { f.cids = extra.cids; f.label_prefix = extra.label_prefix; }
    call("start", f).then(function (r) {
      if (!r || !r.items || !r.items.length) { BS.toast((r && r.error) || "No questions available"); return; }
      var s = S.sel;
      var t = { id: r.id, mode: s.mode, perBlock: s.perBlock, minutes: s.minutes, breakMin: s.blocks > 1 ? s.breakMin : 0,
        label: r.label, items: r.items, st: r.items.map(newItemState), blocks: [], block: 0, cur: 0, blockUsed: 0,
        breakLeft: (s.blocks > 1 ? s.breakMin : 0) * 60000, phase: "exam", allowPause: !!(S.init.settings || {}).allow_pause,
        blockEnded: [] };
      for (var i = 0; i < r.items.length; i += s.perBlock) {
        var b = []; for (var j = i; j < Math.min(r.items.length, i + s.perBlock); j++) b.push(j); t.blocks.push(b);
      }
      S.test = t;
      enterBlock(0);
    });
  }
  function resume(id) {
    call("load_test", { id: id }).then(function (r) {
      if (!r || !r.state) { BS.toast("Could not load that test"); return; }
      S.test = r.state; S.test.items = r.items;
      S.test.allowPause = !!(S.init.settings || {}).allow_pause;
      if (S.test.phase === "break") breakScreen(); else enterBlock(S.test.block, true);
    });
  }
  function discard(id) {
    BS.modal("Discard suspended test?", "Its answers will be deleted and no cards will be graded.", [{ label: "Cancel", value: false }, { label: "Discard", value: true, primary: true }])
      .then(function (ok) { if (ok) call("delete_test", { id: id }).then(function (r) { if (r) { S.init = r; launcher(); } }); });
  }

  function examChrome() {
    document.documentElement.classList.remove("bs-on");
    document.body.className = "bs-app";
    document.body.innerHTML = "";
    var t = S.test;
    var right = [];
    if (t.phase === "review") {
      right.push(BS.btn("bs-b-back", "Back to results", "exit", function () { results(); }));
    } else {
      if (t.allowPause) right.push(BS.btn("bs-b-pause", "Pause", "pause", function () { setPaused(!t.paused); }, "Pause the timer"));
      right.push(BS.btn("bs-b-suspend", "Suspend", "suspend", suspend, "Save and finish later"));
      right.push(BS.btn("bs-b-end", "End Block", "stop", endBlockAsk));
    }
    BS.build({
      mode: "exam", onPrev: function () { go(-1); }, onNext: function () { go(1); }, onMark: toggleMark,
      onNotesSave: function (k, text) { var it = t.st[k]; if (it) it.note = text; },
      onHighlight: saveHl, bottomRight: right, onKey: examKey, onRemote: examRemote, onPause: function (v) { setPaused(v); },
    });
  }
  function blockItems() { var t = S.test; return t.phase === "review" ? t.reviewList : t.blocks[t.block]; }
  function enterBlock(b, resumed) {
    var t = S.test;
    t.block = b; t.phase = "exam"; t.paused = false; t.timeUp = false;
    if (!resumed) { t.blockUsed = 0; t.cur = 0; }
    examChrome();
    renderItem();
    startTimers();
  }
  function stopTimers() { if (S.timer) clearInterval(S.timer); if (S.saveTimer) clearInterval(S.saveTimer); S.timer = S.saveTimer = null; }
  function startTimers() {
    stopTimers();
    var last = Date.now();
    S.timer = setInterval(function () {
      var now = Date.now(), dt = now - last; last = now;
      var t = S.test; if (!t || t.phase !== "exam" || t.paused) { paintTimer(); return; }
      if (BS.modalOpen() && t.timeUp) return;
      t.blockUsed += dt;
      var idx = blockItems()[t.cur]; if (idx != null) t.st[idx].ms += dt;
      paintTimer();
      if (t.minutes && t.blockUsed >= t.minutes * 60000 && !t.timeUp) {
        t.timeUp = true;
        BS.modal("Time expired", "The time for this block has ended. Your answers have been recorded.", [{ label: "Continue", value: true, primary: true }])
          .then(function () { endBlock(); });
      }
    }, 250);
    S.saveTimer = setInterval(saveProgress, 15000);
  }
  function paintTimer() {
    var t = S.test; if (!t) return;
    if (t.phase === "review") { BS.setTimer("Review mode", null); return; }
    if (t.minutes) {
      var left = t.minutes * 60000 - t.blockUsed;
      BS.setTimer("Block Time Remaining:", Math.max(0, left), left < 5 * 60000);
    } else BS.setTimer("Block Time Elapsed:", t.blockUsed, false);
  }
  function setPaused(v) {
    var t = S.test; t.paused = !!v; BS.setPaused(t.paused);
    var b = document.getElementById("bs-b-pause"); if (b) b.classList.toggle("bs-active", t.paused);
  }
  function saveHl() {
    var t = S.test, idx = blockItems()[t.cur], stem = document.querySelector("#bs-content .bs-stem");
    if (stem && idx != null) t.st[idx].hl = stem.innerHTML;
  }
  function go(d) {
    var t = S.test, n = blockItems().length;
    var nc = t.cur + d;
    if (nc < 0 || nc >= n) { if (d > 0 && t.phase === "exam") endBlockAsk(); return; }
    t.cur = nc; renderItem();
  }
  function jump(i) { S.test.cur = i; renderItem(); }
  function toggleMark() {
    var t = S.test, idx = blockItems()[t.cur]; if (idx == null || t.phase === "review") return;
    t.st[idx].marked = !t.st[idx].marked; BS.setMark(t.st[idx].marked); paintNav();
  }
  function isCorrect(idx) { var t = S.test; return t.st[idx].sel !== null && t.st[idx].sel === t.items[idx].a; }
  function paintNav() {
    var t = S.test, list = blockItems();
    var items = list.map(function (idx, i) {
      var st = t.st[idx], cls = "";
      if (t.phase === "review" || (t.mode === "tutor" && st.revealed)) cls = st.sel === null ? "" : (isCorrect(idx) ? "bs-ok" : "bs-bad");
      else if (st.sel !== null) cls = "bs-done";
      var label = t.phase === "review" ? String(t.reviewNums[i]) : String(i + 1);
      return { label: label, cls: cls, marked: st.marked, title: st.sel === null ? "Unanswered" : "Answered" };
    });
    BS.setNav(items, t.cur, jump);
  }
  function renderItem() {
    var t = S.test, list = blockItems(), idx = list[t.cur], it = t.items[idx], st = t.st[idx];
    var review = t.phase === "review", locked = review || (t.mode === "tutor" && st.revealed);
    BS.closePop();
    if (review) {
      var ri = t.reviewNums[t.cur];
      BS.setHeader("Item " + ri + " of " + t.items.length, "Review · " + t.label);
    } else {
      BS.setHeader("Item " + (t.cur + 1) + " of " + list.length, "Block " + (t.block + 1) + " of " + t.blocks.length);
    }
    BS.setMark(st.marked);
    document.getElementById("bs-b-prev").disabled = t.cur === 0;
    document.getElementById("bs-b-next").disabled = review && t.cur === list.length - 1;
    var c = document.getElementById("bs-content");
    c.innerHTML = "";
    c.scrollTop = 0; document.getElementById("bs-main").scrollTop = 0;
    if (!it || it.missing) {
      c.appendChild(el("div", { class: "bs-readonly-banner", text: "This question was deleted from your collection." }));
      paintNav(); return;
    }
    var stem = el("div", { class: "bs-stem", html: st.hl || it.q });
    c.appendChild(stem);
    var ol = el("ol", { class: "bs-choices" + (locked ? " bs-locked" : ""), role: "radiogroup", "aria-label": "Answer choices" });
    it.choices.forEach(function (ch, i) {
      var cls = "bs-choice";
      if (st.sel === i) cls += " bs-sel";
      if (st.strike.indexOf(i) >= 0) cls += " bs-struck";
      var mk = "";
      if (locked) {
        if (i === it.a) { cls += " bs-correct"; mk = "✓"; }
        else if (st.sel === i) { cls += " bs-wrong"; mk = "✗"; }
      }
      var li = el("li", { class: cls, role: "radio", "aria-checked": st.sel === i ? "true" : "false", "data-i": i,
        html: '<span class="bs-radio"></span><span class="bs-letter">' + LET[i] + '.</span><span class="bs-ctext">' + ch + "</span>" +
          (mk ? '<span class="bs-mark-ic">' + mk + "</span>" : "") });
      if (!locked) {
        li.addEventListener("click", function (e) { if (e.altKey) { strike(i); return; } if (window.getSelection().toString()) return; choose(i); });
        li.addEventListener("contextmenu", function (e) { e.preventDefault(); strike(i); });
      }
      ol.appendChild(li);
    });
    c.appendChild(ol);
    if (!locked && t.mode === "tutor") {
      c.appendChild(el("div", { class: "bs-submit" }, [el("button", { class: "bs-pbtn", text: "Submit", disabled: st.sel === null ? true : null,
        onclick: reveal, title: "Submit (Enter)" })]));
    }
    if (locked) {
      var verdict = st.sel === null ? ["bs-omit", "Omitted"] : isCorrect(idx) ? ["bs-ok", "Correct"] : ["bs-bad", "Incorrect"];
      var ex = el("div", { class: "bs-expl" });
      ex.appendChild(el("div", { class: "bs-verdict " + verdict[0], html: esc(verdict[1]) + "<small>" +
        (st.sel !== null ? "Your answer: " + LET[st.sel] + " · " : "") + "Correct answer: " + LET[it.a] +
        " · Time spent: " + BS.fmtTime(st.ms) + "</small>" }));
      if (it.e) ex.appendChild(el("div", { class: "bs-expl-body", html: it.e }));
      if (it.o) ex.appendChild(el("div", { class: "bs-objective", html: "<b>Educational objective</b>" + it.o }));
      var meta = [];
      if (it.tags && it.tags.length) meta.push("Tags: " + esc(it.tags.join(", ")));
      if (it.src) meta.push("Source: " + it.src);
      if (it.deck) meta.push("Deck: " + esc(it.deck));
      if (meta.length) ex.appendChild(el("div", { class: "bs-meta-line", html: meta.map(function (m) { return "<span>" + m + "</span>"; }).join("") }));
      c.appendChild(ex);
    }
    var notes = BS.notes(); if (notes) notes.load(idx, st.note);
    paintNav(); paintTimer();
  }
  function choose(i) {
    var t = S.test, idx = blockItems()[t.cur], st = t.st[idx];
    st.sel = st.sel === i ? null : i;
    st.strike = st.strike.filter(function (x) { return x !== i; });
    saveHl(); renderItem();
  }
  function strike(i) {
    var t = S.test, idx = blockItems()[t.cur], st = t.st[idx], k = st.strike.indexOf(i);
    if (k >= 0) st.strike.splice(k, 1); else { st.strike.push(i); if (st.sel === i) st.sel = null; }
    saveHl(); renderItem();
  }
  function reveal() {
    var t = S.test, idx = blockItems()[t.cur], st = t.st[idx];
    if (st.sel === null) { BS.toast("Choose an answer first"); return; }
    saveHl(); st.revealed = true; renderItem();
  }
  function examKey(e) {
    var t = S.test; if (!t) return false;
    var k = e.key, code = e.code || "";
    if (e.ctrlKey || e.metaKey) return false;
    if (k === "ArrowRight") { go(1); return true; }
    if (k === "ArrowLeft") { go(-1); return true; }
    if (e.altKey) {  // tools: Alt+letter (use e.code so macOS Option-characters still match)
      if (code === "KeyN") { go(1); return true; }
      if (code === "KeyP") { go(-1); return true; }
      if (code === "KeyM") { toggleMark(); return true; }
      if (code === "KeyL") { BS.toggleLabs(); return true; }
      if (code === "KeyC") { var w = BS.calc(); if (BS.toggleWin(w)) w.focus(); return true; }
      if (code === "KeyT") { var nw = BS.notes(); if (BS.toggleWin(nw.win)) nw.focus(); return true; }
      return false;
    }
    if (t.phase === "exam") {
      var idx = blockItems()[t.cur], st = t.st[idx], it = t.items[idx];
      var locked = t.mode === "tutor" && st.revealed;
      if (!locked && it && /^[a-zA-Z]$/.test(k)) {  // answer letters, as on test day
        var i = LET.indexOf(k.toUpperCase()); if (i < it.choices.length) { choose(i); return true; }
      }
      if (!locked && /^[1-9]$/.test(k) && it) { var j = +k - 1; if (j < it.choices.length) { choose(j); return true; } }
      if (k === "Enter" && t.mode === "tutor" && !locked) { reveal(); return true; }
      if (k === "Enter" && t.mode === "tutor" && locked) { go(1); return true; }
    }
    return false;
  }
  // Remote control: a few buttons drive a whole test (see BS.remoteSetup).
  function examRemote(a) {
    var t = S.test; if (!t) return false;
    if (t.phase === "break") {
      if (a === "confirm" || a === "next") { enterBlock(t.block + 1); return true; }
      return a !== "labs";
    }
    if (t.phase === "results") {
      if (a === "confirm" || a === "next") { startReview("all"); return true; }
      if (a === "up" || a === "down") { BS.scrollMain(a === "up" ? -1 : 1); return true; }
      return true;
    }
    if (a === "labs") { BS.toggleLabs(); return true; }
    if (a === "mark") { toggleMark(); return true; }
    if (a === "prev") { go(-1); return true; }
    if (a === "next") { go(1); return true; }
    var idx = blockItems()[t.cur], st = t.st[idx], it = t.items[idx];
    var locked = t.phase === "review" || (t.mode === "tutor" && st.revealed) || !it || it.missing;
    if (a === "up" || a === "down") {
      if (locked) { BS.scrollMain(a === "up" ? -1 : 1); return true; }
      var n = it.choices.length, d = a === "down" ? 1 : -1, i = st.sel;
      for (var k = 0; k < n; k++) {  // skip struck-out choices
        i = i === null ? (d > 0 ? 0 : n - 1) : (i + d + n) % n;
        if (st.strike.indexOf(i) < 0) break;
      }
      if (i !== st.sel) choose(i);
      var el2 = document.querySelectorAll(".bs-choice")[i];
      if (el2 && el2.scrollIntoView) el2.scrollIntoView({ block: "nearest", behavior: "smooth" });
      return true;
    }
    if (a === "confirm") {
      if (t.phase === "exam" && t.mode === "tutor" && !st.revealed) {
        if (st.sel === null) { BS.toast("Choose an answer first: joystick up/down"); return true; }
        reveal(); return true;
      }
      go(1); return true;
    }
    return true;  // rating/undo buttons do nothing in Test mode (and must not type a letter answer)
  }

  function blockSummary() {
    var t = S.test, list = t.blocks[t.block], un = 0, mk = 0;
    list.forEach(function (idx) { if (t.st[idx].sel === null) un++; if (t.st[idx].marked) mk++; });
    return { un: un, mk: mk, n: list.length };
  }
  function endBlockAsk() {
    var t = S.test; if (t.phase !== "exam") return;
    var s = blockSummary();
    var msg = "<p>You have <b>" + s.un + "</b> unanswered and <b>" + s.mk + "</b> marked item" + (s.mk === 1 ? "" : "s") + " in this block.</p>" +
      "<p>Once you end the block you cannot return to it.</p>";
    BS.modal("End block?", msg, [{ label: "Return to block", value: false }, { label: "End block", value: true, primary: true }])
      .then(function (ok) { if (ok) endBlock(); });
  }
  function endBlock() {
    var t = S.test; t.timeUp = false;
    var notes = BS.notes(); if (notes) notes.flush();
    t.blockEnded.push(t.block);
    if (t.block < t.blocks.length - 1) { t.phase = "break"; saveProgress(); breakScreen(); }
    else finish();
  }
  function stateForSave() {
    var t = S.test, copy = {};
    for (var k in t) if (k !== "items") copy[k] = t[k];
    copy.cids = t.items.map(function (i) { return i.cid; });
    return copy;
  }
  function saveProgress() { var t = S.test; if (t && (t.phase === "exam" || t.phase === "break")) BS.send("progress", { id: t.id, state: stateForSave() }); }
  function suspend() {
    BS.modal("Suspend test?", "Your answers, marks and remaining time are saved. Resume it from the Create Test screen.",
      [{ label: "Cancel", value: false }, { label: "Suspend", value: true, primary: true }]).then(function (ok) {
      if (!ok) return;
      var notes = BS.notes(); if (notes) notes.flush();
      stopTimers();
      call("suspend", { id: S.test.id, state: stateForSave() }).then(function (r) { if (r) S.init = r; S.test = null; launcher(); });
    });
  }

  // ------------------------------------------------------------------ break between blocks
  function breakScreen() {
    stopTimers();
    var t = S.test;
    document.documentElement.classList.remove("bs-on"); document.body.className = "bs-app"; document.body.innerHTML = "";
    var clock = el("div", { class: "bs-clock" });
    var box = el("div", { class: "bs-panel-big" }, [
      el("h1", { text: "Block " + (t.block + 1) + " of " + t.blocks.length + " complete" }),
      el("div", { class: "bs-help", text: "Break time remaining (shared across all breaks). On test day, break time you overrun is deducted from your last block." }),
      clock,
      el("div", { class: "bs-row", style: "justify-content:center" }, [
        el("button", { class: "bs-pbtn bs-big", text: "Start block " + (t.block + 2), onclick: function () { enterBlock(t.block + 1); } }),
        el("button", { class: "bs-pbtn bs-ghost", text: "Suspend", onclick: function () {
          call("suspend", { id: t.id, state: stateForSave() }).then(function (r) { if (r) S.init = r; S.test = null; launcher(); }); } }),
      ]),
    ]);
    document.body.appendChild(el("div", { class: "bs-center" }, [box]));
    var last = Date.now();
    function paint() { clock.textContent = BS.fmtTime(t.breakLeft, true); clock.classList.toggle("bs-neg", t.breakLeft < 0); }
    paint();
    S.timer = setInterval(function () { var n = Date.now(); t.breakLeft -= n - last; last = n; paint(); }, 250);
    S.saveTimer = setInterval(saveProgress, 15000);
  }

  // ------------------------------------------------------------------ finishing, results, review
  function finish() {
    stopTimers();
    var t = S.test;
    var results = t.items.map(function (it, i) {
      var st = t.st[i];
      return { cid: it.cid, sel: st.sel, correct: st.sel !== null && st.sel === it.a, marked: st.marked, ms: Math.round(st.ms),
        strike: st.strike, note: st.note };
    });
    document.body.className = "bs-app";
    document.body.innerHTML = "<div class='bs-center'><div class='bs-panel-big'><h1>Scoring…</h1></div></div>";
    call("finish", { id: t.id, results: results, state: stateForSave() }).then(function (r) {
      t.phase = "results"; t.graded = r && r.graded; t.gradeNote = r && r.message;
      if (r && r.init) S.init = r.init;
      results_();
    });
  }
  function results() { stopTimers(); S.test.phase = "results"; results_(); }
  function results_() {
    var t = S.test;
    document.documentElement.classList.remove("bs-on"); document.body.className = "bs-app"; document.body.innerHTML = "";
    var n = t.items.length, correct = 0, omitted = 0, ms = 0, marked = 0;
    t.items.forEach(function (it, i) { if (isCorrect(i)) correct++; if (t.st[i].sel === null) omitted++; ms += t.st[i].ms; if (t.st[i].marked) marked++; });
    var pct = Math.round(100 * correct / Math.max(1, n));
    var hero = el("div", { class: "bs-hero" }, [el("div", {}, [el("h1", { text: "Test results" }), el("div", { class: "bs-sub2", text: t.label })]),
      el("div", { class: "bs-grow" }), el("button", { class: "bs-link", text: "Back to Create Test", onclick: function () { S.test = null; launcher(); } })]);
    document.body.appendChild(hero);
    var page = el("div", { class: "bs-page" }); document.body.appendChild(page);
    var top = el("div", { class: "bs-cardbox", style: "margin-top:18px" });
    top.appendChild(el("div", { class: "bs-stats" }, [
      el("div", { class: "bs-stat", html: "<b>" + pct + "%</b><span>" + correct + " of " + n + " correct</span>" }),
      el("div", { class: "bs-stat", html: "<b>" + (n - correct - omitted) + "</b><span>incorrect</span>" }),
      el("div", { class: "bs-stat", html: "<b>" + omitted + "</b><span>omitted</span>" }),
      el("div", { class: "bs-stat", html: "<b>" + Math.round(ms / 1000 / Math.max(1, n)) + " s</b><span>average per item</span>" }),
    ]));
    if (t.gradeNote) top.appendChild(el("div", { class: "bs-help", text: t.gradeNote }));
    var filt = el("div", { class: "bs-filters" });
    [["all", "Review all"], ["incorrect", "Incorrect & omitted"], ["marked", "Marked (" + marked + ")"], ["correct", "Correct"]].forEach(function (f) {
      filt.appendChild(el("button", { class: "bs-pbtn" + (f[0] === "all" ? "" : " bs-ghost"), text: f[1], onclick: function () { startReview(f[0]); } }));
    });
    top.appendChild(filt);
    page.appendChild(top);
    // per-tag
    var tagStats = {};
    t.items.forEach(function (it, i) { (it.tags || []).forEach(function (g) { var s = tagStats[g] = tagStats[g] || { n: 0, c: 0 }; s.n++; if (isCorrect(i)) s.c++; }); });
    var keys = Object.keys(tagStats).sort(function (a, b) { return tagStats[a].c / tagStats[a].n - tagStats[b].c / tagStats[b].n; });
    var cols = el("div", { class: "bs-cols" }); page.appendChild(cols);
    var list = el("div", { class: "bs-cardbox" }, [el("h2", { text: "Items" })]);
    var tbl = el("table", { class: "bs-table" });
    tbl.innerHTML = "<thead><tr><th>#</th><th>Result</th><th>Yours</th><th>Correct</th><th>Time</th><th>Subject</th></tr></thead>";
    var tb = el("tbody");
    t.items.forEach(function (it, i) {
      var st = t.st[i], ok = isCorrect(i);
      var pill = st.sel === null ? "<span class='bs-pill'>Omitted</span>" : ok ? "<span class='bs-pill bs-ok'>Correct</span>" : "<span class='bs-pill bs-bad'>Incorrect</span>";
      tb.appendChild(el("tr", { class: "bs-click", onclick: function () { startReview("all", i); }, html:
        "<td>" + (i + 1) + (st.marked ? " <span title=Marked style='color:#e08a00'>⚑</span>" : "") + "</td><td>" + pill + "</td><td>" + (st.sel === null ? "—" : LET[st.sel]) +
        "</td><td>" + (it.missing ? "?" : LET[it.a]) + "</td><td>" + BS.fmtTime(st.ms) + "</td><td>" + esc((it.tags || []).slice(0, 2).join(", ")) + "</td>" }));
    });
    tbl.appendChild(tb); list.appendChild(tbl); cols.appendChild(list);
    var tagBox = el("div", { class: "bs-cardbox" }, [el("h2", { text: "By subject (this test)" })]);
    if (!keys.length) tagBox.appendChild(el("div", { class: "bs-empty", text: "No tags on these questions." }));
    else {
      var tt = el("table", { class: "bs-table" });
      tt.innerHTML = "<thead><tr><th>Subject</th><th>Correct</th><th></th></tr></thead>";
      var ttb = el("tbody");
      keys.forEach(function (k) {
        var s = tagStats[k], p = Math.round(100 * s.c / s.n);
        ttb.appendChild(el("tr", { html: "<td>" + esc(k.split("::").pop()) + "</td><td>" + s.c + "/" + s.n + "</td><td><span class='bs-bar-wrap'><span class='bs-bar-fill' style='width:" + p + "%'></span></span></td>" }));
      });
      tt.appendChild(ttb); tagBox.appendChild(tt);
    }
    cols.appendChild(tagBox);
  }
  function startReview(filter, startAt) {
    var t = S.test;
    var list = [], nums = [];
    t.items.forEach(function (it, i) {
      var st = t.st[i], ok = isCorrect(i);
      var keep = filter === "all" || (filter === "incorrect" && !ok) || (filter === "marked" && st.marked) || (filter === "correct" && ok);
      if (keep) { list.push(i); nums.push(i + 1); }
    });
    if (!list.length) { BS.toast("No items in that list"); return; }
    t.phase = "review"; t.reviewList = list; t.reviewNums = nums;
    t.cur = startAt != null ? Math.max(0, list.indexOf(startAt)) : 0;
    examChrome(); renderItem(); paintTimer();
  }
  function reviewTest(id) {
    call("load_test", { id: id }).then(function (r) {
      if (!r || !r.state) { BS.toast("Could not load that test"); return; }
      S.test = r.state; S.test.items = r.items; S.test.phase = "results";
      results_();
    });
  }

  // ------------------------------------------------------------------ boot
  window.__bsSaveState = function () {
    var t = S.test;
    return t && (t.phase === "exam" || t.phase === "break") ? stateForSave() : null;
  };
  window.BSExam = {
    boot: function (init) { S.init = init; S.sel = null; launcher(); },
    reload: function (init) { S.init = init; if (!S.test) launcher(); },
    isBusy: function () { return !!(S.test && (S.test.phase === "exam" || S.test.phase === "break")); },
    closing: function () { saveProgress(); },
    aiProgress: aiProgress,
    aiDone: aiDone,
  };
  call("init").then(function (init) { if (init) BSExam.boot(init); });
})();
