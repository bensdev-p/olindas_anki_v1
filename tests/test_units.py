"""Fast checks that need no Anki: lab data consistency and answer-choice parsing.

    python3 tests/test_units.py
"""
import json
import os
import re
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "src"))
from block_sim import labs_data, notetype, starter_questions  # noqa: E402

fails = 0


def ok(cond, msg):
    global fails
    if not cond:
        fails += 1
        print("FAIL", msg)


NUM = re.compile(r"[\d,]+(?:\.\d+)?")


def nums(s):
    return [float(x.replace(",", "")) for x in NUM.findall(s.split(" ")[0] + " " + " ".join(s.split(" ")[1:2]))]


d = labs_data.dataset()
rows = 0
for sec in d["sections"]:
    for r in sec["rows"]:
        if "h" in r:
            continue
        rows += 1
        ok(r["t"] and r["c"], f"row has test and value: {r}")
        # ranges must be ordered
        m = re.match(r"^([\d,.]+)–([\d,.]+)", r["c"])
        if m:
            lo, hi = float(m.group(1).replace(",", "")), float(m.group(2).replace(",", ""))
            ok(lo <= hi, f"ordered range {r['t']}: {r['c']}")
ok(rows >= 120, f"at least 120 lab rows (got {rows})")

# Exam rows must match the official NBME sheet (April 2026) exactly, SI column included.
rowmap = {}
for sec in d["sections"]:
    for r in sec["rows"]:
        if "t" in r and not r["x"]:
            rowmap.setdefault(r["t"], r)
SHEET = {
    "Sodium (Na⁺)": ("136–146 mEq/L", "136–146 mmol/L"),
    "Potassium (K⁺)": ("3.5–5.0 mEq/L", "3.5–5.0 mmol/L"),
    "Bicarbonate (HCO₃⁻)": ("22–28 mEq/L", "22–28 mmol/L"),
    "Urea nitrogen (BUN)": ("7–18 mg/dL", "2.5–6.4 mmol/L"),
    "Creatinine": ("0.6–1.2 mg/dL", "53–106 µmol/L"),
    "Glucose, fasting": ("70–100 mg/dL", "3.8–5.6 mmol/L"),
    "Calcium": ("8.4–10.2 mg/dL", "2.1–2.6 mmol/L"),
    "Magnesium (Mg²⁺)": ("1.5–2.0 mg/dL", "0.75–1.0 mmol/L"),
    "Phosphorus (inorganic)": ("3.0–4.5 mg/dL", "1.0–1.5 mmol/L"),
    "Lipase": ("13–60 U/L", "13–60 U/L"),
    "Troponin I": ("≤ 0.04 ng/mL", "≤ 0.04 µg/L"),
    "Intact PTH": ("10–60 pg/mL", "10–60 ng/L"),
    "Free T₄": ("0.9–1.7 ng/dL", "12.0–21.9 pmol/L"),
    "TSH": ("0.4–4.0 µU/mL", "0.4–4.0 mIU/L"),
    "PCO₂": ("33–45 mm Hg", "4.4–5.9 kPa"),
    "Hemoglobin, male": ("13.5–17.5 g/dL", "135–175 g/L"),
    "Mean corpuscular volume (MCV)": ("80–100 µm³", "80–100 fL"),
    "Leukocyte count (WBC)": ("4,500–11,000/mm³", "4.5–11.0 × 10⁹/L"),
    "Platelet count": ("150,000–400,000/mm³", "150–400 × 10⁹/L"),
    "Prothrombin time (PT)": ("11–15 seconds", "11–15 seconds"),
    "D-dimer": ("≤ 250 ng/mL", "≤ 1.4 nmol/L"),
    "Hemoglobin A1c": ("≤ 6%", "≤ 42 mmol/mol"),
    "Oxalate": ("8–40 µg/mL", "90–445 µmol/L"),
}
for t, (c, si) in SHEET.items():
    r = rowmap.get(t) or {}
    ok((r.get("c"), r.get("s")) == (c, si), f"{t}: {(r.get('c'), r.get('s'))!r} != {(c, si)!r}")
exam_rows = len(rowmap)
ok(exam_rows >= 100, f"at least 100 exam-sheet rows (got {exam_rows})")
for gone in ("Bleeding time (template)", "Thrombin time"):
    ok(gone not in rowmap, f"{gone} is no longer on the NBME sheet; must be badged extra")

# choice parsing
ok(notetype.split_choices("A. E. coli<br>B. S. aureus<div>C) Listeria</div>") == ["E. coli", "S. aureus", "Listeria"], "labelled choices")
ok(notetype.split_choices("E. coli<br>S. aureus<br>Listeria") == ["E. coli", "S. aureus", "Listeria"], "unlabelled organism names kept")
ok(notetype.split_choices("<div>Alpha</div><div>Beta</div><div><br></div>") == ["Alpha", "Beta"], "editor <div> lines")
ok(notetype.answer_index(" <b>c</b> ") == 2, "answer letter with HTML")
ok(notetype.answer_index("") == -1, "empty answer")
for i, q in enumerate(starter_questions.Q, 1):
    ch = notetype.split_choices("<br>".join(q["c"]))
    ok(len(ch) == len(q["c"]) and 0 <= notetype.answer_index(q["a"]) < len(ch), f"starter #{i} parses")
    ok(q["e"] and q["o"] and q["tags"], f"starter #{i} has explanation, objective, tags")
# ---------------------------------------------------------------- Claude question writer (no network)
from block_sim import ai_core  # noqa: E402

ok(ai_core.parse_qids("12345, 23456\n12345 QID: 7890") == ["12345", "23456", "7890"], "QID parsing")
ok(ai_core.card_text("<style>x{}</style><div>Fact&nbsp;<b>one</b></div><script>alert(1)</script>[sound:a.mp3]") == "Fact one", "card text cleaned")
ok(ai_core.clean_html("<b>ok</b><img src=x onerror=alert(1)><script>x</script>") == "<b>ok</b>&lt;img src=x onerror=alert(1)&gt;&lt;script&gt;x&lt;/script&gt;", "explanation HTML sanitised")
good = {"card": 1, "usable": True, "stem": "A 24-year-old woman...", "choices": ["A. Alpha", "B. Beta", "C. Gamma", "D. Delta", "E. Epsilon"],
        "answer": "c", "explanation": "Because.", "objective": "Learn it.", "discipline": "Pharmacology", "system": "Renal"}
v = ai_core.validate(good)
ok(v and v["choices"][0] == "Alpha" and v["answer"] == "C", f"valid question accepted, labels stripped: {v}")
ok(ai_core.validate(dict(good, usable=False)) is None, "unusable card skipped")
ok(ai_core.validate(dict(good, choices=good["choices"][:4])) is None, "needs exactly 5 choices")
ok(ai_core.validate(dict(good, choices=["X"] * 5)) is None, "choices must differ")
body = ai_core.request_body([{"text": "Fact", "topics": ["Renal"]}])
ok(body["model"] == "claude-opus-5-5" and body["fallbacks"] == "default" and body["output_config"]["format"]["type"] == "json_schema"
   and body["thinking"] == {"type": "adaptive"} and "temperature" not in body, "request body")
import collections, random as _r  # noqa: E401,E402
lets = ai_core.answer_letters(40, _r.Random(7))
ok(set(collections.Counter(lets).values()) == {8}, f"target answer letters balanced: {collections.Counter(lets)}")
ok('answer_letter="' in body["messages"][0]["content"], "each card carries a target answer letter")
ok("Intact PTH: 10–60 pg/mL" in body["system"] and "Lipase: 13–60 U/L" in body["system"] and "extra" not in body["system"].lower().split("<nbme_reference_ranges>")[1],
   "system prompt includes NBME sheet ranges (exam rows only)")
ok(ai_core.headers("k")["anthropic-beta"] == "server-side-fallback-2026-07-01", "fallback beta header")


class FakeResp:
    def __init__(self, code, data, hdrs=None):
        self.status_code, self._d, self.headers = code, data, hdrs or {}

    def json(self):
        return self._d


def fake(seq):
    calls = []

    def post(url, h, b, t):
        calls.append(b)
        r = seq[min(len(calls) - 1, len(seq) - 1)]
        if isinstance(r, Exception):
            raise r
        return r
    return post, calls


okmsg = {"stop_reason": "end_turn", "usage": {"input_tokens": 4000, "output_tokens": 6000},
         "content": [{"type": "thinking", "thinking": ""}, {"type": "text", "text": json.dumps({"questions": [good]})}]}
ai_core.time.sleep = lambda s: None  # no real waiting in tests
post, calls = fake([FakeResp(200, okmsg)])
qs, usage = ai_core.call("k", [{"text": "t"}], post=post)
ok(len(qs) == 1 and len(calls) == 1, "200 parsed")
ok(abs(ai_core.cost_usd(usage) - 0.136) < 1e-6, f"cost estimate {ai_core.cost_usd(usage)}")
post, calls = fake([FakeResp(529, {"error": {"message": "overloaded"}}), FakeResp(200, okmsg)])
qs, _ = ai_core.call("k", [{"text": "t"}], post=post)
ok(len(qs) == 1 and len(calls) == 2, "overloaded then retried")
post, calls = fake([FakeResp(401, {"error": {"message": "invalid x-api-key"}})])
try:
    ai_core.call("k", [{"text": "t"}], post=post)
    ok(False, "401 should raise")
except ai_core.ApiError as e:
    ok(e.fatal and "rejected" in str(e) and len(calls) == 1, "401 is fatal, not retried")
post, _ = fake([FakeResp(200, {"stop_reason": "refusal", "content": [], "usage": {}})])
ok(ai_core.call("k", [{"text": "t"}], post=post)[0] == [], "refusal yields no questions")
post, calls = fake([ConnectionError("x")])
try:
    ai_core.call("k", [{"text": "t"}], post=post)
    ok(False, "network error should raise")
except ai_core.ApiError as e:
    ok(not e.fatal and len(calls) == 4, "network errors retried then reported")

print(f"{'OK' if not fails else str(fails) + ' failure(s)'} — {rows} lab rows ({exam_rows} from the NBME sheet), {len(starter_questions.Q)} starter questions")
sys.exit(1 if fails else 0)
