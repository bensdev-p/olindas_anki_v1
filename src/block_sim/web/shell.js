/* Block Simulator: exam-interface shell shared by the reviewer skin and Test mode.
 * Builds the bars, navigator, lab values panel, calculator, notes, highlighter and dialogs.
 * Everything here is presentation; scheduling is only ever changed from Python. */
(function () {
  "use strict";
  if (window.BS) return;

  // ------------------------------------------------------------------ helpers
  function el(tag, attrs, kids) {
    var e = document.createElement(tag);
    if (attrs) for (var k in attrs) {
      var v = attrs[k];
      if (v == null || v === false) continue;
      if (k === "class") e.className = v;
      else if (k === "html") e.innerHTML = v;
      else if (k === "text") e.textContent = v;
      else if (k.slice(0, 2) === "on") e.addEventListener(k.slice(2), v);
      else e.setAttribute(k, v === true ? "" : v);
    }
    (kids || []).forEach(function (c) { if (c != null) e.appendChild(typeof c === "string" ? document.createTextNode(c) : c); });
    return e;
  }
  function esc(s) {
    return String(s == null ? "" : s).replace(/[&<>"']/g, function (c) {
      return { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c];
    });
  }
  function fmtTime(ms, withHours) {
    var neg = ms < 0; ms = Math.abs(ms);
    var s = Math.floor(ms / 1000), h = Math.floor(s / 3600), m = Math.floor((s % 3600) / 60), x = s % 60;
    var p = function (n) { return (n < 10 ? "0" : "") + n; };
    return (neg ? "−" : "") + ((withHours || h) ? p(h) + ":" : "") + p(m) + ":" + p(x);
  }
  // pycmd() appears only once Anki's web channel is up; queue messages until then.
  var queue = [];
  function whenBridge(fn) {
    if (typeof pycmd === "function") { fn(); return; }
    queue.push(fn);
    if (queue.length === 1) {
      var t0 = Date.now();
      (function wait() {
        if (typeof pycmd === "function") { var q = queue; queue = []; q.forEach(function (f) { f(); }); }
        else if (Date.now() - t0 < 15000) setTimeout(wait, 30);
      })();
    }
  }
  function call(cmd, data) {
    return new Promise(function (resolve) {
      var msg = "bsim:" + JSON.stringify({ cmd: cmd, data: data || {} });
      whenBridge(function () { pycmd(msg, function (res) { resolve(res); }); });
    });
  }
  function send(cmd, data) {
    var msg = "bsim:" + JSON.stringify({ cmd: cmd, data: data || {} });
    whenBridge(function () { pycmd(msg); });
  }

  var ICON = {
    prev: '<svg viewBox="0 0 24 24"><path d="M15 5l-7 7 7 7"/></svg>',
    next: '<svg viewBox="0 0 24 24"><path d="M9 5l7 7-7 7"/></svg>',
    flag: '<svg viewBox="0 0 24 24"><path d="M5 21V4M5 4h11l-2 4 2 4H5"/></svg>',
    labs: '<svg viewBox="0 0 24 24"><path d="M9 3h6M10 3v6l-5 9a2 2 0 0 0 2 3h10a2 2 0 0 0 2-3l-5-9V3M7.5 14h9"/></svg>',
    calc: '<svg viewBox="0 0 24 24"><rect x="5" y="3" width="14" height="18" rx="2"/><path d="M8 7h8M8 11h1M12 11h0M15.5 11h.5M8 14.5h1M12 14.5h0M15.5 14.5h.5M8 18h1M12 18h0M15.5 18h.5"/></svg>',
    notes: '<svg viewBox="0 0 24 24"><path d="M6 3h9l4 4v14H6zM14 3v5h5M9 12h7M9 16h7"/></svg>',
    reverse: '<svg viewBox="0 0 24 24"><circle cx="12" cy="12" r="8"/><path d="M12 4a8 8 0 0 1 0 16z" fill="currentColor"/></svg>',
    zoom: '<svg viewBox="0 0 24 24"><path d="M4 18L9 6l5 12M5.8 14h6.4M15 18l3-7 3 7M15.9 16h4.2"/></svg>',
    full: '<svg viewBox="0 0 24 24"><path d="M4 9V4h5M15 4h5v5M20 15v5h-5M9 20H4v-5"/></svg>',
    pause: '<svg viewBox="0 0 24 24"><path d="M9 6v12M15 6v12"/></svg>',
    stop: '<svg viewBox="0 0 24 24"><rect x="6" y="6" width="12" height="12" rx="1"/></svg>',
    gear: '<svg viewBox="0 0 24 24"><circle cx="12" cy="12" r="3"/><path d="M12 2v3M12 19v3M4.2 4.2l2.1 2.1M17.7 17.7l2.1 2.1M2 12h3M19 12h3M4.2 19.8l2.1-2.1M17.7 6.3l2.1-2.1"/></svg>',
    help: '<svg viewBox="0 0 24 24"><circle cx="12" cy="12" r="9"/><path d="M9.5 9.5a2.5 2.5 0 1 1 3.5 2.3c-.6.3-1 .9-1 1.6V14M12 17.5h0"/></svg>',
    exit: '<svg viewBox="0 0 24 24"><path d="M14 4h5v16h-5M10 8l-4 4 4 4M6 12h10"/></svg>',
    eye: '<svg viewBox="0 0 24 24"><path d="M2 12s3.5-7 10-7 10 7 10 7-3.5 7-10 7S2 12 2 12z"/><circle cx="12" cy="12" r="3"/></svg>',
    suspend: '<svg viewBox="0 0 24 24"><path d="M6 4h12v16H6zM9 9h6M9 13h6"/></svg>',
  };

  function btn(id, label, icon, onclick, title) {
    return el("button", { class: "bs-btn", id: id, title: title || label, "aria-label": title || label, onclick: onclick,
      html: (ICON[icon] || "") + '<span class="bs-lbl">' + esc(label) + "</span>" });
  }

  // ------------------------------------------------------------------ prefs (persist per machine)
  var PREF_KEY = "bsim.prefs.v1";
  var prefs = {};
  try { prefs = JSON.parse(localStorage.getItem(PREF_KEY) || "{}") || {}; } catch (e) { prefs = {}; }
  try { var srv = window.__bsPrefs || {}; for (var pk in srv) prefs[pk] = srv[pk]; } catch (e) {}
  function setPref(k, v) {
    prefs[k] = v;
    try { localStorage.setItem(PREF_KEY, JSON.stringify(prefs)); } catch (e) {}
    send("pref", { key: k, value: v });
  }
  var ZOOMS = [1, 1.15, 1.3, 1.5];
  function applyPrefs() {
    document.documentElement.classList.toggle("bs-reverse", !!prefs.reverse);
    document.documentElement.style.setProperty("--bs-zoom", ZOOMS[prefs.zoom || 0] || 1);
    if (prefs.sideW) document.documentElement.style.setProperty("--bs-side-w", prefs.sideW + "px");
  }

  // ------------------------------------------------------------------ remote control (Bluetooth remotes send keys)
  var REMOTE_ACTIONS = [
    ["up", "Up", "Previous answer choice (or scroll up)", "joystick up"],
    ["down", "Down", "Next answer choice (or scroll down)", "joystick down"],
    ["prev", "Previous", "Previous question", "joystick left"],
    ["next", "Next", "Next question · reviewer: show answer, then rate", "joystick right"],
    ["confirm", "Confirm", "Submit / reveal / next · OK in dialogs · reviewer: show answer, then rate", "the A button"],
    ["again", "Again", "Reviewer: rate Again", "the X button"],
    ["hard", "Hard", "Reviewer: rate Hard", ""],
    ["good", "Good", "Reviewer: rate Good", ""],
    ["easy", "Easy", "Reviewer: rate Easy", ""],
    ["undo", "Undo", "Reviewer: undo the last rating", "the Y button"],
    ["mark", "Mark", "Mark (flag) the question", "the B button"],
    ["labs", "Lab values", "Open or close Lab Values", "a side button"],
  ];
  var REMOTE_DEFAULT = { up: ["ArrowUp"], down: ["ArrowDown"], prev: ["ArrowLeft", "PageUp"], next: ["ArrowRight", "PageDown"],
    confirm: ["Enter"], again: [], hard: [], good: [], easy: [], undo: [], mark: [], labs: [] };
  var MOVES = { up: 1, down: 1, prev: 1, next: 1 };
  function keyName(e) {
    var k = e.key;
    if (k === " " || k === "Spacebar") return "Space";
    if (k && k.length === 1) return k.toUpperCase();
    if (!k || k === "Unidentified") return e.code || "";
    return k;
  }
  function remoteMap() { var m = prefs.remote; return m && typeof m === "object" ? m : REMOTE_DEFAULT; }
  function remoteAction(e) {
    if (e.ctrlKey || e.metaKey || e.altKey) return null;
    var n = keyName(e), m = remoteMap();
    for (var i = 0; i < REMOTE_ACTIONS.length; i++) {
      var a = REMOTE_ACTIONS[i][0];
      if ((m[a] || []).indexOf(n) >= 0) return (e.repeat && !MOVES[a]) ? "ignore" : a;
    }
    return null;
  }
  function prettyKey(k) {
    var names = { ArrowUp: "↑", ArrowDown: "↓", ArrowLeft: "←", ArrowRight: "→", PageUp: "Page Up", PageDown: "Page Down",
      AudioVolumeUp: "Volume +", AudioVolumeDown: "Volume −", MediaPlayPause: "Play/Pause", MediaTrackNext: "Next track",
      MediaTrackPrevious: "Previous track" };
    return names[k] || k;
  }
  function remoteSetup() {
    var work = {};
    var cur = remoteMap();
    REMOTE_ACTIONS.forEach(function (a) { work[a[0]] = (cur[a[0]] || []).slice(); });
    var rows = REMOTE_ACTIONS.map(function (a) {
      return "<tr data-a='" + a[0] + "'><td><b>" + esc(a[1]) + "</b><div class=bs-help style='margin:0'>" + esc(a[2]) +
        (a[3] ? " · suggested: " + esc(a[3]) : "") + "</div></td><td class='bs-rkeys'></td>" +
        "<td style='white-space:nowrap'><button class='bs-pbtn bs-ghost bs-rset'>Set</button> <button class='bs-link2 bs-rclr'>Clear</button></td></tr>";
    }).join("");
    var html = "<p>Press <b>Set</b>, then press the button on your remote. Use <b>Set up step by step</b> to go through every action " +
      "in order (press <span class=bs-kbd>Esc</span> to skip one). A button can do one action; up to 3 buttons per action.</p>" +
      "<p><button class='bs-pbtn' id='bs-rwizard'>Set up step by step</button> <button class='bs-link2' id='bs-rdefault'>Reset to defaults</button></p>" +
      "<div id='bs-rprompt' class='bs-rprompt' style='display:none'></div>" +
      "<table class='bs-table bs-rtable'><tbody>" + rows + "</tbody></table>" +
      "<p class=bs-help>In Anki's reviewer, Anki's own keys (Space, Enter, 1–4) keep their usual meaning. " +
      "If pressing a remote button shows nothing here, the remote is in gamepad or mouse mode: switch it to its keyboard " +
      "(\"key\") mode, following its manual.</p>";
    var p = modal("Remote setup", html, [{ label: "Cancel", value: false }, { label: "Save", value: true, primary: true }]);
    function paint() {
      [].forEach.call(document.querySelectorAll(".bs-rtable tr"), function (tr) {
        var ks = work[tr.getAttribute("data-a")] || [];
        tr.querySelector(".bs-rkeys").innerHTML = ks.length ? ks.map(function (k) { return "<span class=bs-kbd>" + esc(prettyKey(k)) + "</span>"; }).join(" ") : "<span class=bs-help>none</span>";
      });
    }
    var capturing = null, queue = [];
    var prompt = document.getElementById("bs-rprompt");
    function startCapture(a) {
      capturing = a;
      var meta = REMOTE_ACTIONS.filter(function (x) { return x[0] === a; })[0];
      prompt.style.display = "";
      prompt.innerHTML = "Press the remote button for <b>" + esc(meta[1]) + "</b>" + (meta[3] ? " (suggested: " + esc(meta[3]) + ")" : "") +
        " · <span class=bs-kbd>Esc</span> to skip";
      [].forEach.call(document.querySelectorAll(".bs-rtable tr"), function (tr) { tr.classList.toggle("bs-cur", tr.getAttribute("data-a") === a); });
    }
    function stopCapture() {
      capturing = null; prompt.style.display = "none";
      [].forEach.call(document.querySelectorAll(".bs-rtable tr"), function (tr) { tr.classList.remove("bs-cur"); });
    }
    function nextInQueue() { if (queue.length) startCapture(queue.shift()); else stopCapture(); }
    function onCap(e) {
      if (!capturing) return;
      e.preventDefault(); e.stopPropagation(); e.stopImmediatePropagation();
      if (e.repeat || ["Shift", "Control", "Alt", "Meta", "CapsLock"].indexOf(e.key) >= 0) return;
      if (e.key === "Escape") { nextInQueue(); return; }
      var n = keyName(e); if (!n) return;
      for (var a in work) work[a] = work[a].filter(function (k) { return k !== n; });
      var list = work[capturing];
      list.push(n); if (list.length > 3) list.shift();
      paint(); nextInQueue();
    }
    window.addEventListener("keydown", onCap, true);
    [].forEach.call(document.querySelectorAll(".bs-rtable tr"), function (tr) {
      var a = tr.getAttribute("data-a");
      tr.querySelector(".bs-rset").onclick = function (ev) { ev.currentTarget.blur(); queue = []; startCapture(a); };
      tr.querySelector(".bs-rclr").onclick = function () { work[a] = []; paint(); };
    });
    document.getElementById("bs-rwizard").onclick = function (ev) {
      ev.currentTarget.blur(); queue = REMOTE_ACTIONS.map(function (x) { return x[0]; }); nextInQueue();
    };
    document.getElementById("bs-rdefault").onclick = function () {
      REMOTE_ACTIONS.forEach(function (a) { work[a[0]] = (REMOTE_DEFAULT[a[0]] || []).slice(); }); paint();
    };
    paint();
    return p.then(function (ok) {
      window.removeEventListener("keydown", onCap, true);
      if (ok) { setPref("remote", work); toast("Remote buttons saved"); }
      return ok;
    });
  }

  // ------------------------------------------------------------------ toast / modal
  var toastEl, toastTimer;
  function toast(msg, ms) {
    if (!toastEl) { toastEl = el("div", { class: "bs-toast", role: "status" }); document.body.appendChild(toastEl); }
    toastEl.textContent = msg;
    toastEl.classList.add("bs-open");
    clearTimeout(toastTimer);
    toastTimer = setTimeout(function () { toastEl.classList.remove("bs-open"); }, ms || 1800);
  }
  var modalOpen = 0;
  function modal(title, bodyHtml, buttons) {
    // buttons: [{label, value, primary}] -> Promise(value)
    return new Promise(function (resolve) {
      modalOpen++;
      var back = el("div", { class: "bs-modal-back" });
      var box = el("div", { class: "bs-modal", role: "dialog", "aria-modal": "true", "aria-label": title });
      var btns = el("div", { class: "bs-modal-btns" });
      function done(v) { modalOpen--; back.remove(); document.removeEventListener("keydown", onKey, true); resolve(v); }
      (buttons || [{ label: "OK", value: true, primary: true }]).forEach(function (b) {
        btns.appendChild(el("button", { class: "bs-pbtn" + (b.primary ? "" : " bs-ghost"), text: b.label,
          onclick: function () { done(b.value); } }));
      });
      function onKey(e) {
        if (e.key === "Escape") { e.preventDefault(); e.stopPropagation(); done(null); return; }
        var typing = typingTarget(e.target);
        var a = typing ? null : remoteAction(e);
        if (a === "ignore") { e.preventDefault(); e.stopPropagation(); return; }
        if (e.key === "Enter" || a === "confirm") {
          e.preventDefault(); e.stopPropagation();
          var f = document.activeElement;
          if (!typing && f && f.parentNode === btns) { f.click(); return; }
          var p = (buttons || []).filter(function (b) { return b.primary; })[0];
          done(p ? p.value : true);
          return;
        }
        if (a === "prev" || a === "up" || a === "next" || a === "down") {
          var list = [].slice.call(btns.querySelectorAll("button"));
          if (!list.length) return;
          var i = list.indexOf(document.activeElement);
          var d = (a === "prev" || a === "up") ? -1 : 1;
          list[(i < 0 ? 0 : i + d + list.length) % list.length].focus();
          e.preventDefault(); e.stopPropagation();
        }
      }
      document.addEventListener("keydown", onKey, true);
      box.appendChild(el("div", { class: "bs-panel-head", text: title }));
      box.appendChild(el("div", { class: "bs-modal-body", html: bodyHtml }));
      box.appendChild(btns);
      back.appendChild(box);
      document.body.appendChild(back);
      var pb = btns.querySelector(".bs-pbtn:not(.bs-ghost)") || btns.firstChild;
      if (pb) pb.focus();
    });
  }

  // ------------------------------------------------------------------ draggable floating windows
  function makeWin(id, title, body, pos) {
    var w = el("div", { class: "bs-win", id: id, role: "dialog", "aria-label": title });
    var head = el("div", { class: "bs-panel-head" }, [el("span", { text: title }),
      el("button", { class: "bs-x", "aria-label": "Close " + title, html: "&times;", onclick: function () { closeWin(w); } })]);
    w.appendChild(head);
    var b = el("div", { class: "bs-win-body" }, [body]);
    w.appendChild(b);
    w.style.left = (pos && pos.left) || "auto";
    w.style.top = (pos && pos.top) || "80px";
    w.style.right = (pos && pos.right) || "auto";
    var sx, sy, ox, oy, drag = false;
    head.addEventListener("mousedown", function (e) {
      if (e.target.closest(".bs-x")) return;
      drag = true; var r = w.getBoundingClientRect(); sx = e.clientX; sy = e.clientY; ox = r.left; oy = r.top;
      w.style.right = "auto"; e.preventDefault();
    });
    document.addEventListener("mousemove", function (e) {
      if (!drag) return;
      var nx = Math.max(0, Math.min(window.innerWidth - 80, ox + e.clientX - sx));
      var ny = Math.max(0, Math.min(window.innerHeight - 40, oy + e.clientY - sy));
      w.style.left = nx + "px"; w.style.top = ny + "px";
    });
    document.addEventListener("mouseup", function () { drag = false; });
    document.body.appendChild(w);
    return w;
  }
  function openWin(w) { w.classList.add("bs-open"); }
  function releaseFocus(w) { if (w.contains(document.activeElement)) document.activeElement.blur(); }
  function closeWin(w) { w.classList.remove("bs-open"); releaseFocus(w); refreshToolStates(); }
  function toggleWin(w) {
    w.classList.toggle("bs-open");
    if (!w.classList.contains("bs-open")) releaseFocus(w);
    refreshToolStates(); return w.classList.contains("bs-open");
  }

  // ------------------------------------------------------------------ calculator
  // A small recursive-descent parser: no eval().
  function evaluate(src) {
    var s = src.replace(/×/g, "*").replace(/÷/g, "/").replace(/−/g, "-").replace(/\s+/g, "");
    var i = 0;
    function peek() { return s[i]; }
    function num() {
      var m = /^(\d+\.?\d*|\.\d+)(e[+-]?\d+)?/i.exec(s.slice(i));
      if (!m) throw new Error("syntax");
      i += m[0].length; return parseFloat(m[0]);
    }
    function atom() {
      var c = peek();
      if (c === "(") { i++; var v = expr(); if (peek() !== ")") throw new Error("paren"); i++; return post(v); }
      if (c === "-") { i++; return -atom(); }
      if (c === "+") { i++; return atom(); }
      if (s.slice(i, i + 4) === "sqrt") { i += 4; return Math.sqrt(atom()); }
      if (s.slice(i, i + 1) === "√") { i += 1; return Math.sqrt(atom()); }
      if (s.slice(i, i + 2) === "ln") { i += 2; return Math.log(atom()); }
      if (s.slice(i, i + 3) === "log") { i += 3; return Math.log10(atom()); }
      return post(num());
    }
    function post(v) {
      while (peek() === "%" || peek() === "²") { if (peek() === "%") v = v / 100; else v = v * v; i++; }
      return v;
    }
    function power() { var b = atom(); if (peek() === "^") { i++; return Math.pow(b, power()); } return b; }
    function term() {
      var v = power();
      while (peek() === "*" || peek() === "/") { var op = s[i++]; var r = power(); v = op === "*" ? v * r : v / r; }
      return v;
    }
    function expr() {
      var v = term();
      while (peek() === "+" || peek() === "-") { var op = s[i++]; var r = term(); v = op === "+" ? v + r : v - r; }
      return v;
    }
    var v = expr();
    if (i !== s.length) throw new Error("syntax");
    if (!isFinite(v)) throw new Error("math");
    return v;
  }
  function fmtNum(v) {
    if (Math.abs(v) >= 1e12 || (Math.abs(v) < 1e-6 && v !== 0)) return v.toExponential(6);
    return String(parseFloat(v.toPrecision(12)));
  }
  var CONV = [
    // [label, factor A->B, A unit, B unit]  (B = A × factor)
    ["Glucose", 1 / 18.016, "mg/dL", "mmol/L"],
    ["Creatinine", 88.42, "mg/dL", "µmol/L"],
    ["BUN → urea", 0.357, "mg/dL", "mmol/L"],
    ["Calcium", 0.2495, "mg/dL", "mmol/L"],
    ["Magnesium", 0.4114, "mg/dL", "mmol/L"],
    ["Phosphorus", 0.3229, "mg/dL", "mmol/L"],
    ["Cholesterol", 0.02586, "mg/dL", "mmol/L"],
    ["Triglycerides", 0.01129, "mg/dL", "mmol/L"],
    ["Bilirubin", 17.104, "mg/dL", "µmol/L"],
    ["Hemoglobin", 10, "g/dL", "g/L"],
    ["Albumin", 10, "g/dL", "g/L"],
    ["Pressure", 0.13332, "mm Hg", "kPa"],
    ["Weight", 0.45359, "lb", "kg"],
    ["Height", 2.54, "in", "cm"],
    ["Temperature", null, "°F", "°C"],
  ];
  function buildCalc() {
    var state = { expr: "", val: "0", mem: 0, hist: [], tab: "calc", justEval: false };
    var disp = el("div", { class: "bs-calc-display" });
    var exprEl = el("div", { class: "bs-calc-expr" }), valEl = el("div", { class: "bs-calc-val", text: "0" });
    disp.appendChild(exprEl); disp.appendChild(valEl);
    var hist = el("div", { class: "bs-hist" });
    function render() {
      exprEl.textContent = state.expr;
      valEl.textContent = state.val;
      hist.innerHTML = "";
      state.hist.slice(-8).reverse().forEach(function (h) {
        hist.appendChild(el("div", { text: h[0] + " = " + h[1], title: "Use this result",
          onclick: function () { state.expr = h[1]; state.val = h[1]; render(); } }));
      });
    }
    function press(k) {
      if (k === "C") { state.expr = ""; state.val = "0"; }
      else if (k === "⌫") { state.expr = state.expr.slice(0, -1); }
      else if (k === "=") {
        try { var v = fmtNum(evaluate(state.expr || "0")); state.hist.push([state.expr, v]); state.val = v; state.expr = v; state.justEval = true; }
        catch (e) { state.val = "Error"; }
        render(); return;
      }
      else if (k === "±") { state.expr = state.expr ? "-(" + state.expr + ")" : "-"; }
      else if (k === "MC") state.mem = 0;
      else if (k === "MR") state.expr += fmtNum(state.mem);
      else if (k === "M+") { try { state.mem += evaluate(state.expr || "0"); toast("Memory: " + fmtNum(state.mem)); } catch (e) {} }
      else if (k === "√") { state.expr += "√("; }
      else if (k === "x²") { state.expr += "²"; }
      else if (k === "1/x") { state.expr = "1/(" + (state.expr || "0") + ")"; }
      else {
        if (state.justEval && /[0-9.]/.test(k)) state.expr = "";
        state.expr += k;
      }
      state.justEval = false;
      try { if (state.expr) state.val = fmtNum(evaluate(state.expr)); } catch (e) {}
      render();
    }
    var keys = ["MC", "MR", "M+", "C", "⌫", "7", "8", "9", "÷", "√", "4", "5", "6", "×", "x²", "1", "2", "3", "−", "1/x",
                "0", ".", "±", "+", "=", "(", ")", "%", "^", "ln"];
    var grid = el("div", { class: "bs-calc-grid" });
    keys.forEach(function (k) {
      var cls = /^[÷×−+^%]$/.test(k) ? "bs-op" : (k === "=" ? "bs-eq" : "");
      grid.appendChild(el("button", { class: cls, text: k, tabindex: "-1", onclick: function () {
        press(k === "−" ? "-" : (k === "ln" ? "ln(" : k)); } }));
    });
    var calcPane = el("div", {}, [disp, grid, hist]);
    // conversions
    var sel = el("select", { "aria-label": "Conversion" });
    CONV.forEach(function (c, i) { sel.appendChild(el("option", { value: i, text: c[0] + " (" + c[2] + " ↔ " + c[3] + ")" })); });
    var dir = el("select", { "aria-label": "Direction" });
    var inp = el("input", { type: "number", step: "any", placeholder: "Value", "aria-label": "Value" });
    var out = el("div", { class: "bs-conv-out", text: "—" });
    function fillDir() {
      var c = CONV[+sel.value];
      dir.innerHTML = "";
      dir.appendChild(el("option", { value: "ab", text: c[2] + " → " + c[3] }));
      dir.appendChild(el("option", { value: "ba", text: c[3] + " → " + c[2] }));
      conv();
    }
    function conv() {
      var c = CONV[+sel.value], v = parseFloat(inp.value);
      if (isNaN(v)) { out.textContent = "—"; return; }
      var r, unit;
      if (c[1] === null) { r = dir.value === "ab" ? (v - 32) * 5 / 9 : v * 9 / 5 + 32; unit = dir.value === "ab" ? c[3] : c[2]; }
      else { r = dir.value === "ab" ? v * c[1] : v / c[1]; unit = dir.value === "ab" ? c[3] : c[2]; }
      out.textContent = fmtNum(parseFloat(r.toPrecision(4))) + " " + unit;
    }
    sel.addEventListener("change", fillDir); dir.addEventListener("change", conv); inp.addEventListener("input", conv);
    var convPane = el("div", { class: "bs-conv", style: "display:none" }, [sel, dir, inp, out]);
    fillDir();
    var tCalc = el("button", { class: "bs-cur", text: "Calculator" }), tConv = el("button", { text: "Unit conversions" });
    function tab(which) {
      state.tab = which;
      tCalc.classList.toggle("bs-cur", which === "calc"); tConv.classList.toggle("bs-cur", which === "conv");
      calcPane.style.display = which === "calc" ? "" : "none"; convPane.style.display = which === "conv" ? "" : "none";
    }
    tCalc.onclick = function () { tab("calc"); }; tConv.onclick = function () { tab("conv"); };
    var body = el("div", { style: "width:300px" }, [el("div", { class: "bs-calc-tabs" }, [tCalc, tConv]), calcPane, convPane]);
    var w = makeWin("bs-calc", "Calculator", body, { right: "24px", top: "70px" });
    // typing into the calculator
    w.tabIndex = -1;
    w.addEventListener("keydown", function (e) {
      if (state.tab !== "calc" || e.target.tagName === "INPUT" || e.target.tagName === "SELECT") return;
      var k = e.key, map = { "*": "×", "/": "÷", "Enter": "=", "Backspace": "⌫", "Escape": null, "Delete": "C" };
      if (/^[0-9.+\-()^%]$/.test(k)) { press(k); }
      else if (k in map) { if (map[k]) press(map[k]); else closeWin(w); }
      else return;
      e.preventDefault(); e.stopPropagation();
    });
    w.addEventListener("mousedown", function () { setTimeout(function () { if (!w.contains(document.activeElement)) w.focus(); }, 0); });
    return w;
  }

  // ------------------------------------------------------------------ notes
  function buildNotes(onSave) {
    var ta = el("textarea", { "aria-label": "Notes", placeholder: "Notes for this item…" });
    var hint = el("div", { class: "bs-note-hint", text: "Saved automatically." });
    var w = makeWin("bs-notes", "Notes", el("div", { class: "bs-notes" }, [ta, hint]), { left: "120px", top: "90px" });
    var key = null, t;
    ta.addEventListener("input", function () { clearTimeout(t); t = setTimeout(function () { if (key != null) onSave(key, ta.value); }, 300); });
    return {
      win: w,
      load: function (k, text) { if (key != null && key !== k) onSave(key, ta.value); key = k; ta.value = text || ""; },
      flush: function () { if (key != null) onSave(key, ta.value); },
      focus: function () { ta.focus(); },
    };
  }

  // ------------------------------------------------------------------ lab values panel
  var labs = { data: null, tab: "serum", q: "", si: !!prefs.labsSI, extras: prefs.labsExtras !== false };
  function hiText(text, q) {
    var t = esc(text);
    if (!q) return t;
    var re = new RegExp("(" + q.replace(/[.*+?^${}()|[\]\\]/g, "\\$&") + ")", "ig");
    return t.replace(re, "<mark>$1</mark>");
  }
  function renderLabs(body) {
    var d = labs.data; body.innerHTML = "";
    if (!d) { body.appendChild(el("div", { style: "padding:14px", text: "Loading…" })); return; }
    var q = labs.q.trim().toLowerCase();
    var tbl = el("table", { class: "bs-labs-table" });
    if (labs.tab === "formulas" && !q) {
      tbl.innerHTML = "<thead><tr><th>Formula</th><th>Expression</th></tr></thead>";
      var tb = el("tbody");
      d.formulas.forEach(function (f) {
        if (f.h) { tb.appendChild(el("tr", { class: "bs-grp", html: "<td colspan=2>" + esc(f.h) + "</td>" })); return; }
        tb.appendChild(el("tr", { html: "<td>" + esc(f.t) + "</td><td><span class=bs-formula>" + esc(f.f) + "</span>" +
          (f.n ? "<span class=bs-note>" + esc(f.n) + "</span>" : "") + "</td>" }));
      });
      tbl.appendChild(tb); body.appendChild(tbl); return;
    }
    var unitHead = labs.si ? "SI Reference Intervals" : "Reference Range";
    tbl.innerHTML = "<thead><tr><th>" + (q ? "Search results" : "Test") + "</th><th>" + unitHead + "</th></tr></thead>";
    var tb2 = el("tbody"), shown = 0;
    var secs = q ? d.sections : d.sections.filter(function (s) { return s.id === labs.tab; });
    secs.forEach(function (s) {
      var group = null, pending = [];
      s.rows.forEach(function (r) {
        if (r.h) { group = r.h; return; }
        if (r.x && !labs.extras) return;
        var hay = (r.t + " " + r.c + " " + r.s + " " + (group || "") + " " + s.name + " " + (r.n || "")).toLowerCase();
        if (q && hay.indexOf(q) < 0) return;
        pending.push([group, r]);
      });
      var lastG = null;
      pending.forEach(function (p) {
        var g = p[0], r = p[1];
        if (g !== lastG) {
          tb2.appendChild(el("tr", { class: "bs-grp", html: "<td colspan=2>" + (q ? esc(s.name) + " · " : "") + esc(g || s.name) + "</td>" }));
          lastG = g;
        }
        var val = labs.si ? (r.s || r.c) : r.c;
        tb2.appendChild(el("tr", { class: (r.sub ? "bs-sub " : "") + (r.x ? "bs-x" : ""), html:
          "<td>" + hiText(r.t, q) + (r.x ? '<span class="bs-badge" title="Common clinical reference; not on the exam lab sheet">extra</span>' : "") +
          (r.n ? "<span class=bs-note>" + hiText(r.n, q) + "</span>" : "") + "</td><td>" + hiText(val, q) + "</td>" }));
        shown++;
      });
    });
    if (q) {
      d.formulas.forEach(function (f) {
        if (f.h) return;
        var hay = (f.t + " " + f.f + " " + f.n).toLowerCase();
        if (hay.indexOf(q) < 0) return;
        if (!tb2.querySelector(".bs-fgrp")) tb2.appendChild(el("tr", { class: "bs-grp bs-fgrp", html: "<td colspan=2>Formulas</td>" }));
        tb2.appendChild(el("tr", { html: "<td>" + hiText(f.t, q) + "</td><td><span class=bs-formula>" + hiText(f.f, q) + "</span></td>" }));
        shown++;
      });
      if (!shown) tb2.appendChild(el("tr", { html: "<td colspan=2 style='padding:14px'>No matches for “" + esc(labs.q) + "”.</td>" }));
    }
    tbl.appendChild(tb2); body.appendChild(tbl);
  }
  function buildLabs(side) {
    side.innerHTML = "";
    var body = el("div", { class: "bs-labs-body" });
    var tabs = el("div", { class: "bs-tabs", role: "tablist" });
    var TABS = [["serum", "Serum"], ["csf", "Cerebrospinal"], ["blood", "Blood"], ["urine", "Urine & BMI"], ["formulas", "Formulas"]];
    function paintTabs() {
      Array.prototype.forEach.call(tabs.children, function (b) { b.classList.toggle("bs-cur", b.dataset.t === labs.tab && !labs.q); });
    }
    TABS.forEach(function (t) {
      tabs.appendChild(el("button", { class: "bs-tab", role: "tab", "data-t": t[0], text: t[1], onclick: function () {
        labs.tab = t[0]; labs.q = ""; search.value = ""; paintTabs(); renderLabs(body); body.scrollTop = 0; } }));
    });
    var search = el("input", { type: "search", placeholder: "Search lab values…", "aria-label": "Search lab values" });
    search.addEventListener("input", function () { labs.q = search.value; paintTabs(); renderLabs(body); });
    search.addEventListener("keydown", function (e) { if (e.key === "Escape") { e.stopPropagation(); if (search.value) { search.value = ""; labs.q = ""; paintTabs(); renderLabs(body); } else closeSide(); } });
    var si = el("input", { type: "checkbox" }); si.checked = labs.si;
    si.addEventListener("change", function () { labs.si = si.checked; setPref("labsSI", labs.si); renderLabs(body); });
    var ex = el("input", { type: "checkbox" }); ex.checked = labs.extras;
    ex.addEventListener("change", function () { labs.extras = ex.checked; setPref("labsExtras", labs.extras); renderLabs(body); });
    var tools = el("div", { class: "bs-labs-tools" }, [search,
      el("label", { title: "Show SI reference intervals" }, [si, "SI units"]),
      el("label", { title: "Show common clinical values that are not on the exam lab sheet" }, [ex, "Extras"])]);
    var foot = el("div", { class: "bs-labs-foot", html: "Values and SI units as printed on the <span class='bs-rev'>NBME lab sheet</span>; rows marked " +
      "<b>extra</b> are common clinical values not on the exam sheet. If NBME revises it, the " +
      "<a id='bs-official'>official NBME table</a> takes precedence." });
    var resize = el("div", { class: "bs-side-resize", title: "Drag to resize" });
    var head = el("div", { class: "bs-panel-head" }, [el("span", { text: "Lab Values" }),
      el("button", { class: "bs-x", "aria-label": "Close lab values", html: "&times;", onclick: closeSide })]);
    [resize, head, tabs, tools, body, foot].forEach(function (x) { side.appendChild(x); });
    foot.querySelector("#bs-official").onclick = function () { send("open_url", { which: "labs" }); };
    var drag = false;
    resize.addEventListener("mousedown", function (e) { drag = true; e.preventDefault(); });
    document.addEventListener("mousemove", function (e) {
      if (!drag) return;
      var w = Math.max(300, Math.min(window.innerWidth - 300, window.innerWidth - e.clientX));
      document.documentElement.style.setProperty("--bs-side-w", w + "px");
    });
    document.addEventListener("mouseup", function () {
      if (drag) { drag = false; setPref("sideW", parseInt(getComputedStyle(document.documentElement).getPropertyValue("--bs-side-w"), 10) || 440); }
    });
    paintTabs(); renderLabs(body);
    labs.focus = function () { search.focus(); };
    labs.rerender = function () { renderLabs(body); };
  }
  var sideEl = null;
  function openSide() {
    if (!sideEl) return;
    if (!labs.data) call("labs").then(function (d) {
      labs.data = d; if (labs.rerender) labs.rerender();
      var rv = document.querySelector(".bs-labs-foot .bs-rev"); if (rv && d && d.revision) rv.textContent = d.revision;
    });
    sideEl.classList.add("bs-open"); refreshToolStates();
    setTimeout(function () { labs.focus && labs.focus(); }, 30);
  }
  function closeSide() { if (sideEl) { sideEl.classList.remove("bs-open"); releaseFocus(sideEl); } refreshToolStates(); }
  function toggleSide() { if (sideEl && sideEl.classList.contains("bs-open")) closeSide(); else openSide(); }

  // ------------------------------------------------------------------ highlighter / strike
  var hlEnabled = true;
  function wrapRange(range, color) {
    // Wrap every text node (or part of one) inside the range in <mark>.
    var root = range.commonAncestorContainer.nodeType === 1 ? range.commonAncestorContainer : range.commonAncestorContainer.parentNode;
    var walker = document.createTreeWalker(root, NodeFilter.SHOW_TEXT, null);
    var nodes = [];
    while (walker.nextNode()) { var n = walker.currentNode; if (range.intersectsNode(n) && n.nodeValue.trim()) nodes.push(n); }
    nodes.forEach(function (n) {
      var start = n === range.startContainer ? range.startOffset : 0;
      var end = n === range.endContainer ? range.endOffset : n.nodeValue.length;
      if (end <= start) return;
      if (n.parentNode && n.parentNode.closest && n.parentNode.closest("script,style,textarea,button,.bs-nohl")) return;
      var mid = n.splitText(start); mid.splitText(end - start);
      var m = document.createElement("mark"); m.className = "bs-hl"; m.setAttribute("data-c", color);
      mid.parentNode.insertBefore(m, mid); m.appendChild(mid);
    });
  }
  function unwrap(m) { var p = m.parentNode; while (m.firstChild) p.insertBefore(m.firstChild, m); p.removeChild(m); p.normalize(); }
  var popEl = null;
  function closePop() { if (popEl) { popEl.remove(); popEl = null; } }
  function showPop(x, y, items) {
    closePop();
    popEl = el("div", { class: "bs-pop", role: "toolbar", "aria-label": "Highlight" });
    items.forEach(function (it) {
      popEl.appendChild(el("button", { "data-c": it.c, title: it.t, "aria-label": it.t, html: it.h || "",
        onmousedown: function (e) { e.preventDefault(); }, onclick: function (e) { e.stopPropagation(); it.f(); closePop(); } }));
    });
    document.body.appendChild(popEl);
    var r = popEl.getBoundingClientRect();
    popEl.style.left = Math.max(4, Math.min(window.innerWidth - r.width - 4, x - r.width / 2)) + "px";
    popEl.style.top = Math.max(4, y - r.height - 10) + "px";
  }
  var COLORS = [["yellow", "Yellow"], ["green", "Green"], ["blue", "Blue"], ["pink", "Pink"]];
  function attachHighlighter(container, onChange) {
    container.addEventListener("mouseup", function (e) {
      if (!hlEnabled || e.button !== 0) return;
      setTimeout(function () {
        var sel = window.getSelection();
        if (!sel || sel.isCollapsed || !sel.rangeCount) return;
        var range = sel.getRangeAt(0);
        if (!container.contains(range.commonAncestorContainer)) return;
        if (range.toString().trim().length < 1) return;
        var color = e.altKey ? "strike" : (prefs.hlColor || "yellow");
        if (prefs.hlQuick !== false || e.altKey) {
          wrapRange(range, color); sel.removeAllRanges(); onChange && onChange(); return;
        }
        var rect = range.getBoundingClientRect();
        var items = COLORS.map(function (c) {
          return { c: c[0], t: "Highlight " + c[1], f: function () { setPref("hlColor", c[0]); wrapRange(range, c[0]); sel.removeAllRanges(); onChange && onChange(); } };
        });
        items.push({ c: "strike", t: "Strike out", h: "S", f: function () { wrapRange(range, "strike"); sel.removeAllRanges(); onChange && onChange(); } });
        showPop(rect.left + rect.width / 2, rect.top, items);
      }, 0);
    });
    container.addEventListener("click", function (e) {
      var m = e.target.closest && e.target.closest("mark.bs-hl");
      if (!m || !window.getSelection().isCollapsed) return;
      var r = m.getBoundingClientRect();
      var items = COLORS.map(function (c) { return { c: c[0], t: "Change to " + c[1], f: function () { m.setAttribute("data-c", c[0]); onChange && onChange(); } }; });
      items.push({ c: "strike", t: "Strike out", h: "S", f: function () { m.setAttribute("data-c", "strike"); onChange && onChange(); } });
      items.push({ c: "x", t: "Remove highlight", h: "&times;", f: function () { unwrap(m); onChange && onChange(); } });
      showPop(r.left + r.width / 2, r.top, items);
      e.stopPropagation();
    });
    document.addEventListener("mousedown", function (e) { if (popEl && !popEl.contains(e.target)) closePop(); });
  }

  // ------------------------------------------------------------------ chrome
  var ui = {}, handlers = {};
  function refreshToolStates() {
    if (!ui.root) return;
    var set = function (id, on) { var b = document.getElementById(id); if (b) b.classList.toggle("bs-active", !!on); };
    set("bs-b-labs", sideEl && sideEl.classList.contains("bs-open"));
    set("bs-b-calc", ui.calc && ui.calc.classList.contains("bs-open"));
    set("bs-b-notes", ui.notes && ui.notes.win.classList.contains("bs-open"));
    set("bs-b-reverse", prefs.reverse);
  }
  function build(opts) {
    // opts: {mode: "review"|"exam", onPrev, onNext, onMark, onNav(i), onNotesSave(key, text), onEnd, onPause, onSuspend}
    handlers = opts || {};
    applyPrefs();
    document.documentElement.classList.add("bs-on");
    var root = el("div", { class: "bs-root" + (handlers.mode === "review" ? " bs-rv" : ""), id: "bs-root" });
    var info = el("div", { class: "bs-info", "aria-live": "polite" }, [el("b", { id: "bs-item", text: "" }), el("span", { id: "bs-sub", text: "" })]);
    var mark = el("button", { class: "bs-btn bs-mark", id: "bs-b-mark", title: "Mark this item (Alt+M)", "aria-pressed": "false",
      html: '<span class="bs-box"></span>' + ICON.flag + "<span>Mark</span>", onclick: function () { handlers.onMark && handlers.onMark(); } });
    var top = el("div", { class: "bs-top", role: "toolbar", "aria-label": "Exam toolbar" }, [
      info, mark, el("div", { class: "bs-grow" }),
      btn("bs-b-prev", "Previous", "prev", function () { handlers.onPrev && handlers.onPrev(); }, "Previous (← or Alt+P)"),
      btn("bs-b-next", "Next", "next", function () { handlers.onNext && handlers.onNext(); }, "Next (→ or Alt+N)"),
      el("div", { class: "bs-grow" }),
      btn("bs-b-full", "Full Screen", "full", function () { send("fullscreen"); }),
      btn("bs-b-labs", "Lab Values", "labs", toggleSide, "Lab Values (Alt+L)"),
      btn("bs-b-calc", "Calculator", "calc", function () { if (toggleWin(ui.calc)) ui.calc.focus(); }, "Calculator (Alt+C)"),
      btn("bs-b-notes", "Notes", "notes", function () { if (toggleWin(ui.notes.win)) ui.notes.focus(); }, "Notes (Alt+T)"),
      btn("bs-b-reverse", "Reverse Color", "reverse", function () { setPref("reverse", !prefs.reverse); applyPrefs(); refreshToolStates(); }),
      btn("bs-b-zoom", "Text Zoom", "zoom", function () {
        var z = ((prefs.zoom || 0) + 1) % ZOOMS.length; setPref("zoom", z); applyPrefs();
        toast("Text size " + Math.round(ZOOMS[z] * 100) + "%"); }),
    ]);
    if (handlers.extraTop) handlers.extraTop.forEach(function (b) { top.appendChild(b); });
    var nav = el("div", { class: "bs-nav", role: "listbox", "aria-label": "Items" });
    var main = el("div", { class: "bs-main", id: "bs-main" });
    var content = el("div", { class: "bs-content" + (handlers.mode === "review" ? " bs-rv-content" : ""), id: "bs-content" });
    var pause = el("div", { class: "bs-pause", id: "bs-pause" }, [el("div", { text: "Paused" }),
      el("div", { style: "font-size:14px;opacity:.75", text: "The block timer is stopped. Content is hidden." }),
      el("button", { class: "bs-pbtn", text: "Resume", onclick: function () { handlers.onPause && handlers.onPause(false); } })]);
    main.appendChild(content); main.appendChild(pause);
    sideEl = el("div", { class: "bs-side", id: "bs-side" });
    var timer = el("div", { class: "bs-timer", id: "bs-timer", title: "Click to hide or show the time", html:
      '<span class="bs-tl">Block Time Remaining:</span> <span class="bs-tv">--:--</span>',
      onclick: function () { setPref("hideTimer", !prefs.hideTimer); timer.classList.toggle("bs-hidden-val", !!prefs.hideTimer); } });
    timer.classList.toggle("bs-hidden-val", !!prefs.hideTimer);
    var bottom = el("div", { class: "bs-bottom" }, [timer, el("div", { class: "bs-grow" }),
      el("div", { class: "bs-rate", id: "bs-rate" }), el("div", { class: "bs-grow" })]);
    (handlers.bottomRight || []).forEach(function (b) { bottom.appendChild(b); });
    root.appendChild(top); root.appendChild(nav); root.appendChild(main); root.appendChild(sideEl); root.appendChild(bottom);
    document.body.appendChild(root);
    ui = { root: root, nav: nav, main: main, content: content, pause: pause, timer: timer, rate: document.getElementById("bs-rate"),
      bottom: bottom, mark: mark, top: top };
    buildLabs(sideEl);
    ui.calc = buildCalc();
    ui.notes = buildNotes(function (k, t) { handlers.onNotesSave && handlers.onNotesSave(k, t); });
    attachHighlighter(content, function () { handlers.onHighlight && handlers.onHighlight(); });
    if (!window.__bsKeysBound) { document.addEventListener("keydown", onKey, true); window.__bsKeysBound = true; }
    refreshToolStates();
    return ui;
  }
  function typingTarget(t) {
    return t && (t.tagName === "INPUT" || t.tagName === "TEXTAREA" || t.tagName === "SELECT" || t.isContentEditable || (t.closest && t.closest("#bs-calc")));
  }
  function onKey(e) {
    if (modalOpen) return;
    if (e.key === "Escape") {
      if (popEl) { closePop(); e.preventDefault(); return; }
      var open = document.querySelector(".bs-win.bs-open");
      if (open) { closeWin(open); e.preventDefault(); e.stopPropagation(); return; }
      if (sideEl && sideEl.classList.contains("bs-open")) { closeSide(); e.preventDefault(); e.stopPropagation(); return; }
      return;
    }
    if (typingTarget(e.target)) return;
    var ra = remoteAction(e);
    if (ra === "ignore") { e.preventDefault(); e.stopPropagation(); return; }
    if (ra && handlers.onRemote && handlers.onRemote(ra, e) === true) { e.preventDefault(); e.stopPropagation(); return; }
    if (handlers.onKey && handlers.onKey(e) === true) { e.preventDefault(); e.stopPropagation(); }
  }
  function scrollMain(dir) {
    var m = document.getElementById("bs-main") || document.scrollingElement;
    if (m) m.scrollBy({ top: dir * Math.max(80, m.clientHeight * 0.4), behavior: "smooth" });
  }
  function setNav(items, cur, onClick) {
    // items: [{label, cls, marked, title}]
    var nav = ui.nav; if (!nav) return;
    nav.innerHTML = "";
    items.forEach(function (it, i) {
      var row = el("div", { class: "bs-nav-item " + (it.cls || "") + (i === cur ? " bs-cur" : "") + (it.marked ? " bs-marked" : ""),
        role: "option", "aria-selected": i === cur ? "true" : "false", title: it.title || "",
        html: '<span class="bs-dot"></span><span class="bs-num">' + esc(it.label) + "</span>" + ICON.flag.replace("<svg", '<svg class="bs-flag"'),
        onclick: function () { if (!/bs-future/.test(it.cls || "")) onClick && onClick(i); } });
      nav.appendChild(row);
    });
    var c = nav.children[cur];
    if (c) { var r = c.getBoundingClientRect(), nr = nav.getBoundingClientRect(); if (r.top < nr.top || r.bottom > nr.bottom) c.scrollIntoView({ block: "center" }); }
  }
  function setHeader(item, sub) {
    var a = document.getElementById("bs-item"), b = document.getElementById("bs-sub");
    if (a) a.textContent = item || ""; if (b) b.textContent = sub || "";
  }
  function setMark(on) { if (ui.mark) { ui.mark.classList.toggle("bs-on", !!on); ui.mark.setAttribute("aria-pressed", on ? "true" : "false"); } }
  function setTimer(label, ms, low) {
    if (!ui.timer) return;
    ui.timer.querySelector(".bs-tl").textContent = label;
    ui.timer.querySelector(".bs-tv").textContent = ms == null ? "" : fmtTime(ms, true);
    ui.timer.classList.toggle("bs-low", !!low);
  }
  function setPaused(on) { if (ui.pause) ui.pause.classList.toggle("bs-open", !!on); }

  window.BS = {
    el: el, esc: esc, call: call, send: send, fmtTime: fmtTime, toast: toast, modal: modal, icon: ICON, btn: btn,
    build: build, setNav: setNav, setHeader: setHeader, setMark: setMark, setTimer: setTimer, setPaused: setPaused,
    toggleLabs: toggleSide, openLabs: openSide, closeLabs: closeSide, ui: function () { return ui; },
    notes: function () { return ui.notes; }, calc: function () { return ui.calc; }, toggleWin: toggleWin,
    setHighlighting: function (on) { hlEnabled = !!on; }, prefs: prefs, setPref: setPref, evaluate: evaluate,
    attachHighlighter: attachHighlighter, closePop: closePop, isTyping: typingTarget,
    modalOpen: function () { return modalOpen > 0; },
    remoteSetup: remoteSetup, remoteAction: remoteAction, keyName: keyName, scrollMain: scrollMain,
  };
})();
