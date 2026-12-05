"""Real (billed) smoke test of the Claude question writer, outside Anki.

    ANTHROPIC_API_KEY=... python3 tests/live_batch.py [out.html]

Sends one batch of 5 sample flashcards (about 10–30 cents at Claude Opus 5.5 prices) and writes the questions,
as Test mode would show them, to an HTML file for review. Needs the `requests` package.
"""
import json
import os
import sys
import time

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "src"))
from block_sim import ai_core  # noqa: E402

# Short facts in the style of AnKing cards (written for this test; not copied from any deck).
CARDS = [
    {"text": "ACE inhibitors (e.g. lisinopril) cause a dry cough and angioedema because they block the breakdown of "
             "bradykinin. Switch to an ARB (e.g. losartan), which does not raise bradykinin.",
     "topics": ["Pharmacology / Cardiovascular"]},
    {"text": "Primary hyperparathyroidism: hypercalcemia, hypophosphatemia, elevated PTH; most often a single "
             "parathyroid adenoma. Presents with stones, bones, groans, psychiatric overtones.",
     "topics": ["Endocrine / Pathology"]},
    {"text": "Neisseria meningitidis: gram-negative diplococcus; maltose and glucose fermenter; causes meningitis "
             "with petechial rash in college dorm residents; give ceftriaxone, and rifampin, ciprofloxacin or "
             "ceftriaxone to close contacts as prophylaxis.",
     "topics": ["Microbiology / Nervous system"]},
    {"text": "Methotrexate inhibits dihydrofolate reductase; toxicity includes myelosuppression, mucositis, "
             "hepatotoxicity and pulmonary fibrosis. Leucovorin (folinic acid) rescue reverses bone-marrow toxicity.",
     "topics": ["Pharmacology / Hematology-Oncology"]},
    {"text": "Mnemonic: 'MUDPILES'.", "topics": ["Renal / Acid-base"]},  # too thin: should come back unusable
]


def main() -> int:
    key = os.environ.get("ANTHROPIC_API_KEY") or os.environ.get("BLOCKSIM_CLAUDE_KEY")
    if not key:
        print("Set ANTHROPIC_API_KEY first.")
        return 2
    out = sys.argv[1] if len(sys.argv) > 1 else "live_batch.html"
    t0 = time.time()
    try:
        raw, usage = ai_core.call(key, CARDS)
    except ai_core.ApiError as e:
        print(f"API error: {e}")
        return 1
    secs = time.time() - t0
    by = {q.get("card"): q for q in raw}
    rows, made = [], 0
    for i, c in enumerate(CARDS, 1):
        v = ai_core.validate(by.get(i) or {})
        rows.append(f"<h3>Card {i}</h3><p class=src>{c['text']}</p>")
        if not v:
            rows.append("<p><i>Skipped as unsuitable for a fair question.</i></p>")
            continue
        made += 1
        opts = "".join(f"<li{' class=ok' if 'ABCDE'[j] == v['answer'] else ''}>{'ABCDE'[j]}. {ch}</li>" for j, ch in enumerate(v["choices"]))
        rows.append(f"<p>{v['stem']}</p><ol class=c>{opts}</ol><p><b>Answer: {v['answer']}</b> · {v['discipline']} / {v['system']}</p>"
                    f"<div class=e>{v['explanation']}</div><p><b>Educational objective:</b> {v['objective']}</p><hr>")
    cost = ai_core.cost_usd(usage)
    head = (f"<p>{made} question(s) from {len(CARDS)} cards · {secs:.0f} s · "
            f"{usage.get('input_tokens', 0)} input / {usage.get('output_tokens', 0)} output tokens · about ${cost:.2f}</p>")
    with open(out, "w", encoding="utf-8") as f:
        f.write("<!doctype html><meta charset=utf-8><title>Claude question writer: live batch</title><style>"
                "body{font:15px/1.5 system-ui;max-width:860px;margin:24px auto;padding:0 16px}.src{color:#555;font-size:13px}"
                ".c{list-style:none;padding:0}.c li{padding:2px 0}.ok{font-weight:700;color:#176b2c}.e{background:#f4f7fa;padding:10px}"
                "</style><h1>Claude question writer: live batch</h1>" + head + "".join(rows))
    print(json.dumps({"questions": made, "seconds": round(secs), "usage": usage, "cost_usd": round(cost, 3), "out": out}))
    return 0


if __name__ == "__main__":
    sys.exit(main())
