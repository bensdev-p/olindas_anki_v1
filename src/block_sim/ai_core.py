"""Claude question writer: prompt, API call and validation. No Anki imports, so it is unit-testable.

Anki's bundled Python can't install the Anthropic SDK (it depends on compiled packages that an
add-on can't ship for every platform), so this talks to the Messages API over HTTPS with the
``requests`` library that Anki already bundles.
"""

from __future__ import annotations

import html
import json
import random
import re
import time
from typing import Any, Callable

API_URL = "https://api.anthropic.com/v1/messages"
API_VERSION = "2026-10-21"
MODEL = "claude-opus-5-5"
EFFORT = "high"            # question writing is accuracy-sensitive
BATCH = 5                  # cards per request
MAX_CARD_CHARS = 2500
LETTERS = "ABCDE"

DISCIPLINES = ["Anatomy", "Behavioral Science", "Biochemistry", "Biostatistics", "Ethics", "Genetics", "Histology",
               "Immunology", "Microbiology", "Pathology", "Pathophysiology", "Pharmacology", "Physiology",
               "Medicine", "Pediatrics", "Surgery", "Obstetrics", "Gynecology", "Psychiatry", "Neurology"]
SYSTEMS = ["Cardiovascular", "Pulmonary", "Renal", "Gastroenterology", "Endocrine", "Reproductive",
           "Musculoskeletal", "Dermatology", "Nervous System", "Psychiatry", "Hematology", "Oncology",
           "Immunology", "Infectious Disease", "Multisystem", "Biostatistics", "Ethics"]

SYSTEM_PROMPT = """\
You write original USMLE-style (NBME format) one-best-answer multiple-choice questions for a medical \
student. Each question tests the key fact on one of the student's Anki flashcards, so that she practises \
applying what the card teaches in an exam-style vignette.

For each card, in order:
- Write a clinical vignette in NBME style: age and sex, presenting complaint, relevant history, examination \
and, where useful, laboratory or imaging findings. Give lab values in conventional US units. Judge normal and \
abnormal against the NBME reference ranges listed below. Do not print a reference range in the stem for an \
analyte on that list (the student has the lab-values panel, as on test day); for an analyte not on it, you may \
give the normal range in parentheses. Prefer application questions (one or two reasoning steps from the \
findings to the answer) over pure recall. End with a clear lead-in such as "Which of the following is the \
most likely diagnosis?" or "Which of the following is the most appropriate next step in management?".
- Give exactly 5 answer options. They must be homogeneous (all diagnoses, all drugs, all mechanisms...), \
plausible to a student who has not mastered the fact, and listed in alphabetical order (or a natural numeric \
order). Each card has an answer_letter: choose the options so that the correct one lands at that letter in \
alphabetical order, so the correct letter varies the way it does on the real exam. Exactly one is clearly best. No "all of the above", "none of the above" or combined options, and the correct option must \
not stand out by length or wording.
- Accuracy matters more than anything else. Use only well-established facts from standard Step 1 and Step 2 CK \
teaching. Treat the card as the source of the point being tested. If the card is ambiguous, appears to be \
wrong, is too thin to support a fair question, or cannot be tested with a vignette (for example a bare \
mnemonic), set "usable" to false and leave the text fields empty rather than guessing.
- Write new questions. Do not reproduce or paraphrase items from commercial question banks or NBME \
practice material, even if the card mentions a question ID.
- Explanation: 120 to 250 words. Start with why the correct answer is right, tied to the vignette's key \
findings, then one short line for each incorrect option saying why it is wrong, starting with its letter \
(e.g. "<b>(A) Option text:</b> ..."). You may use <b>, <i>, <br>, <sub> and <sup>; no other HTML.
- Objective: one sentence stating the take-away fact, as an "educational objective".
- Choose the discipline and the organ system that best fit the question.
"""


def lab_reference() -> str:
    """The exam-sheet rows of the lab panel, as compact text for the system prompt."""
    try:
        from . import labs_data
    except ImportError:  # running as a plain module in tests
        import labs_data  # type: ignore
    lines = []
    for sec in labs_data.SECTIONS:
        lines.append(f"[{sec['name']}]")
        for r in sec["rows"]:
            if "h" in r or r.get("x"):
                continue
            lines.append(f"{r['t']}: {r['c']}")
    return "\n".join(lines)


def system_prompt() -> str:
    return SYSTEM_PROMPT + "\n<nbme_reference_ranges>\n" + lab_reference() + "\n</nbme_reference_ranges>\n"


def answer_letters(n: int, rng: random.Random | None = None) -> list[str]:
    """Balanced, shuffled target letters so correct answers don't cluster on one position."""
    rng = rng or random.Random()
    pool: list[str] = []
    while len(pool) < n:
        block = list(LETTERS)
        rng.shuffle(block)
        pool.extend(block)
    return pool[:n]


def schema() -> dict:
    q = {
        "type": "object",
        "properties": {
            "card": {"type": "integer", "description": "The card's index attribute"},
            "usable": {"type": "boolean"},
            "stem": {"type": "string"},
            "choices": {"type": "array", "items": {"type": "string"}},
            "answer": {"type": "string", "enum": list(LETTERS)},
            "explanation": {"type": "string"},
            "objective": {"type": "string"},
            "discipline": {"type": "string", "enum": DISCIPLINES},
            "system": {"type": "string", "enum": SYSTEMS},
        },
        "required": ["card", "usable", "stem", "choices", "answer", "explanation", "objective", "discipline", "system"],
        "additionalProperties": False,
    }
    return {"type": "object", "properties": {"questions": {"type": "array", "items": q}},
            "required": ["questions"], "additionalProperties": False}


# ----------------------------------------------------------------------------- card text

_TAG_RE = re.compile(r"<[^>]+>")


def card_text(rendered_html: str) -> str:
    """Plain text of a rendered card side: no scripts, styles, media or markup."""
    t = rendered_html or ""
    t = re.sub(r"(?is)<(script|style)[^>]*>.*?</\1>", " ", t)
    t = re.sub(r"\[sound:[^\]]*\]", " ", t)
    t = re.sub(r"(?i)<br\s*/?>|</(div|p|li|tr|h\d)>", "\n", t)
    t = _TAG_RE.sub(" ", t)
    t = html.unescape(t)
    t = re.sub(r"[ \t ]+", " ", t)
    t = re.sub(r"\s*\n\s*", "\n", t).strip()
    return t[:MAX_CARD_CHARS]


def parse_qids(text: str) -> list[str]:
    """UWorld question IDs from pasted text (any separators), de-duplicated, order kept."""
    out: list[str] = []
    for m in re.findall(r"\d{2,7}", text or ""):
        q = str(int(m))
        if q not in out:
            out.append(q)
    return out


def user_message(cards: list[dict], letters: list[str] | None = None) -> str:
    letters = letters or answer_letters(len(cards))
    parts = [f"Write one question for each of these {len(cards)} flashcards."]
    for i, c in enumerate(cards, 1):
        topics = ", ".join(c.get("topics") or [])
        parts.append(f'<card index="{i}" answer_letter="{letters[i - 1]}">\n<text>\n{c["text"]}\n</text>' + (f"\n<topics>{html.escape(topics)}</topics>" if topics else "")
                     + "\n</card>")
    return "\n\n".join(parts)


# ----------------------------------------------------------------------------- output checks

_ALLOWED = r"b|i|u|em|strong|br|sub|sup|p|ul|ol|li"


def clean_html(s: str) -> str:
    """Escape everything, then restore a small set of harmless formatting tags."""
    t = html.escape(s or "", quote=False)
    t = re.sub(r"&lt;(/?)(%s)\s*/?&gt;" % _ALLOWED, r"<\1\2>", t, flags=re.I)
    return t.replace("\n", "<br>").strip()


_LABEL = re.compile(r"^\s*\(?[A-Ea-e][\.\):]\s+")


def validate(q: dict) -> dict | None:
    """Return a cleaned question, or None if it is unusable."""
    if not isinstance(q, dict) or not q.get("usable"):
        return None
    choices = [str(c).strip() for c in (q.get("choices") or []) if str(c).strip()]
    choices = [_LABEL.sub("", c) for c in choices]
    stem = str(q.get("stem") or "").strip()
    ans = str(q.get("answer") or "").strip().upper()[:1]
    if len(choices) != 5 or len(set(c.lower() for c in choices)) != 5 or not stem or ans not in LETTERS:
        return None
    if not str(q.get("explanation") or "").strip():
        return None
    return {
        "stem": clean_html(stem),
        "choices": [html.escape(c, quote=False) for c in choices],
        "answer": ans,
        "explanation": clean_html(str(q["explanation"])),
        "objective": clean_html(str(q.get("objective") or "")),
        "discipline": q.get("discipline") if q.get("discipline") in DISCIPLINES else "",
        "system": q.get("system") if q.get("system") in SYSTEMS else "",
    }


# ----------------------------------------------------------------------------- API


class ApiError(Exception):
    def __init__(self, msg: str, fatal: bool = False):
        super().__init__(msg)
        self.fatal = fatal  # stop the whole job (bad key, no credit...)


def request_body(cards: list[dict], letters: list[str] | None = None) -> dict:
    return {
        "model": MODEL,
        "max_tokens": 16000,
        "system": system_prompt(),
        "messages": [{"role": "user", "content": user_message(cards, letters)}],
        "thinking": {"type": "adaptive"},
        "output_config": {"effort": EFFORT, "format": {"type": "json_schema", "schema": schema()}},
        # On a safety decline, re-run on Anthropic's recommended fallback model instead of failing the batch.
        "fallbacks": "default",
    }


def headers(key: str) -> dict:
    return {"x-api-key": key, "anthropic-version": API_VERSION, "content-type": "application/json",
            "anthropic-beta": "server-side-fallback-2026-07-01"}


def _http_post(url: str, hdrs: dict, body: dict, timeout: float):
    import requests  # bundled with Anki

    return requests.post(url, headers=hdrs, data=json.dumps(body), timeout=(15, timeout))


def call(key: str, cards: list[dict], post: Callable | None = None, tries: int = 4) -> tuple[list[dict], dict]:
    """Generate questions for up to BATCH cards. Returns (raw questions, usage)."""
    post = post or _http_post
    body = request_body(cards)
    delay = 5.0
    for attempt in range(tries):
        try:
            r = post(API_URL, headers(key), body, 600)
        except Exception as e:  # network problem
            if attempt + 1 >= tries:
                raise ApiError(f"Couldn't reach the Claude API ({type(e).__name__}). Check your internet connection.")
            time.sleep(delay)
            delay *= 2
            continue
        code = getattr(r, "status_code", 0)
        try:
            data = r.json()
        except Exception:
            data = {}
        msg = ((data.get("error") or {}).get("message") or "") if isinstance(data, dict) else ""
        if code == 200:
            return _parse(data)
        if code == 401:
            raise ApiError("The Claude API key was rejected. Check it with the API key button on the Write questions with Claude panel.", fatal=True)
        if code == 403:
            raise ApiError(f"This API key isn't allowed to use {MODEL}. {msg}".strip(), fatal=True)
        if code == 400 and "credit" in msg.lower():
            raise ApiError("Your Anthropic account is out of API credit. Add credit in the Claude Console.", fatal=True)
        if code in (429, 500, 502, 503, 504, 529) and attempt + 1 < tries:
            ra = 0.0
            try:
                ra = float(r.headers.get("retry-after") or 0)
            except Exception:
                pass
            time.sleep(max(delay, min(ra, 120)))
            delay *= 2
            continue
        raise ApiError(f"Claude API error {code}: {msg or 'unknown error'}", fatal=code == 400)
    raise ApiError("The Claude API is busy. Please try again in a few minutes.")


def _parse(data: dict) -> tuple[list[dict], dict]:
    usage = data.get("usage") or {}
    if data.get("stop_reason") == "refusal":
        return [], usage
    text = "".join(b.get("text", "") for b in data.get("content") or [] if b.get("type") == "text")
    if data.get("stop_reason") == "max_tokens":
        raise ApiError("The response was cut off; try fewer cards.")
    try:
        qs = json.loads(text).get("questions") or []
    except Exception:
        raise ApiError("Claude returned an unreadable response.")
    return [q for q in qs if isinstance(q, dict)], usage


def cost_usd(usage: dict) -> float:
    """Approximate cost of a response at Claude Opus 5.5 list prices ($4 in / $20 out per million tokens)."""
    its = usage.get("iterations")
    if isinstance(its, list) and its:  # per-attempt usage when a fallback ran
        return sum(cost_usd({k: v for k, v in it.items() if k != "iterations"}) for it in its if isinstance(it, dict))
    i = (usage.get("input_tokens") or 0) + 1.25 * (usage.get("cache_creation_input_tokens") or 0) \
        + 0.05 * (usage.get("cache_read_input_tokens") or 0)
    return (i * 4 + (usage.get("output_tokens") or 0) * 20) / 1_000_000
