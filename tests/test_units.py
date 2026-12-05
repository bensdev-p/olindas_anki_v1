"""Fast checks that need no Anki: lab data consistency and answer-choice parsing.

    python3 tests/test_units.py
"""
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
# spot-check computed SI values against standard textbook SI ranges
def si(test):
    for sec in d["sections"]:
        for r in sec["rows"]:
            if r.get("t") == test:
                return r["s"]
expect = {
    "Creatinine": "53–106 µmol/L",
    "Calcium, total": "2.10–2.54 mmol/L",
    "Glucose, fasting": "3.9–5.6 mmol/L",
    "Bilirubin, total": "2–17 µmol/L",
    "Free T₄": "11.6–21.9 pmol/L",
    "Hemoglobin, male": "135–175 g/L",
    "PCO₂": "4.4–6.0 kPa",
}
for t, v in expect.items():
    ok(si(t) == v, f"SI for {t}: {si(t)!r} != {v!r}")
# exam-sheet values that students must know cold
conv = {r["t"]: r["c"] for s in d["sections"] for r in s["rows"] if "t" in r}
for t, v in {"Sodium (Na⁺)": "136–146 mEq/L", "Potassium (K⁺)": "3.5–5.0 mEq/L", "Bicarbonate (HCO₃⁻)": "22–28 mEq/L",
             "Urea nitrogen (BUN)": "7–18 mg/dL", "Calcium, total": "8.4–10.2 mg/dL", "Platelet count": "150,000–400,000/mm³",
             "Mean corpuscular volume (MCV)": "80–100 µm³", "Prothrombin time (PT)": "11–15 seconds",
             "Leukocyte count": "4,500–11,000/mm³", "Thyroid-stimulating hormone (TSH)": "0.4–4.0 µU/mL"}.items():
    ok(conv.get(t) == v, f"{t}: {conv.get(t)!r} != {v!r}")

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
print(f"{'OK' if not fails else str(fails) + ' failure(s)'} — {rows} lab rows, {len(starter_questions.Q)} starter questions")
sys.exit(1 if fails else 0)
