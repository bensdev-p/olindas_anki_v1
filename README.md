# Block Simulator: a USMLE-style exam mode for Anki

Block Simulator turns Anki into something that feels like test day. It has two parts:

1. **Test mode** works like a qbank, using your own multiple-choice questions. You build a timed or tutor test from the questions you pick, and take it in an interface modelled on the real exam: 40-item / 60-minute blocks, a navigator, Mark, strike-outs, highlighting, lab values, a calculator, and breaks between blocks. Afterwards you get a score breakdown and a full review with explanations. If you choose, the results also update Anki's spaced-repetition schedule.
2. **Exam-style reviewer** shows your normal Anki reviews (AnKing or any other deck) inside the same exam interface. Cards come in blocks of 40 with a block timer and the same tools, and you can look back at earlier cards without regrading them.

It includes **32 original practice vignettes**, each with an explanation and an educational objective, so Test mode works straight away.

**Demo:** [`docs/block_simulator_demo.mp4`](docs/block_simulator_demo.mp4) (2 min 14 s, vertical 9:16, no sound, captioned).

> Not affiliated with or endorsed by the NBME, FSMB, USMLE, UWorld or AnKing. "USMLE-style" describes the format.

---

## Install (about 1 minute)

1. In Anki choose **File → Create Backup**. This is always a good habit before adding an add-on.
2. Download **[`dist/block_sim-1.2.0.ankiaddon`](dist/block_sim-1.2.0.ankiaddon)** from this repository.
3. Double-click the file, or in Anki go to **Tools → Add-ons → Install from file…** and choose it.
4. Restart Anki. You'll find a new **Tools → Block Simulator** menu.

Tested on Anki desktop **26.09.5** (current) and **25.09**, using automated end-to-end tests that run inside real Anki. Requires the v3 scheduler, which is the default in all current versions.

## Quick start

| What | How |
|---|---|
| Try Test mode | **Tools → Block Simulator → Test mode** (Ctrl+Shift+T), then click **Import starter questions**, then **Start test** |
| Use the exam interface for normal reviews | **Tools → Block Simulator → Exam-style reviewer** (Ctrl+Shift+B), then study any deck as usual |
| Back to Anki's normal reviewer | Click **Normal reviewer** at the bottom right, or untick the menu item |

### Test mode
- **Timed (exam)**: a countdown per block, and no feedback until the block ends, as on test day. **Tutor**: the answer and explanation appear after each question.
- **Exam formats**: *Step 1* (40 items / 60 min, 7 blocks), *Step 2 CK* (40 / 60, 8 blocks), *Step 3 day 1* (39 / 60, 6 blocks), *Shelf* (110 items / 165 min), or *Custom*. Multi-block tests share a **break-time pool** between blocks, as on test day.
- **Question pool**: Unused, Incorrect, Marked or Correct. You can also turn on **Due in Anki today first**, so a block also counts as your spaced-repetition reviews.
- **Subjects & systems** filter built from your tags, plus a deck filter.
- **End Block** warns you about unanswered and marked items. **Suspend** saves the test so you can resume it later. If the window is closed mid-test, the test is saved automatically.
- **Results** show the score, incorrect and omitted counts, average time per item, an item table, and a per-subject breakdown. You can review all items, only incorrect and omitted ones, only marked ones, or only correct ones.
- **Performance by subject** across all tests (first attempts only).
- **Anki scheduling** (Settings): by default, cards in a test that are **new or due today** are graded: correct → Good, incorrect or omitted → Again, and correct-but-marked → Hard, because a marked item was probably a guess. You can also grade every card, or never change scheduling.

### Write questions with Claude (optional, uses your own API key)
In Test mode, the **Write questions with Claude** panel turns Anki cards into new exam-style questions and starts a test with them. Each question has a vignette, 5 choices, the answer, an explanation of every option and an educational objective. Choose the cards in one of three ways:
- **UWorld QIDs**: paste the question IDs from a UWorld block (for example the ones you missed). The add-on finds the **AnKing** cards tagged with those QIDs (`…::#UWorld::…::<QID>`).
- **Missed in Anki**: cards you pressed Again on in the last N days.
- **Anki search**: any Browser search, such as `deck:current is:due`.

How it works and what to expect:
- The questions are **original**. UWorld doesn't let you export its questions, so Claude writes new ones from the facts on your cards; it doesn't try to recreate UWorld items.
- Questions are saved in the deck *Block Simulator::AI Questions*, tagged by discipline, system and QID. After that they behave like any other question: they join the Unused / Incorrect / Marked pools and their stats count toward performance. A card that already has a question is reused, so you never pay twice.
- Cards that can't support a fair question (a bare mnemonic, an ambiguous or doubtful fact) are skipped rather than guessed.
- **Cost**: it uses Claude Opus 5.5 billed to your Anthropic API account, roughly **3–6¢ per question**. The panel shows an estimate before you start and the running cost while it works.
- **Setup**: create an API key in the [Claude Console](https://console.anthropic.com/settings/keys). This is separate from a Claude.ai subscription. Then click **Add API key** on the panel. The key is stored only on this computer, in the add-on's `user_files` folder.
- **Accuracy**: AI-written questions are usually right, but not always. Every question says it was AI-written, and **Tutor** mode is a good way to check explanations as you go.

### Exam-style reviewer (any deck)
- Shows "Item 12 of 40 · Block 3", a navigator coloured by rating, and a 60-minute block countdown. The timer is display-only and never grades or skips a card.
- **Previous** lets you look at earlier cards in the block read-only. Pressing a rating key there never grades anything.
- **Mark** uses Anki's own *marked* tag, so marked cards are searchable in the Browser.
- **Notes** are saved per card. Highlights made on the question carry over to the answer side.
- After each block of 40 you get a summary (Again / Hard / Good / Easy counts and time), and the next block's timer starts when you continue.
- With **Block Sim MCQ** cards, pressing A–J or 1–9 picks a choice. After you reveal the answer, **Again** (wrong) or **Good** (right) is pre-selected, so Space does the right thing.

### Study with a remote (hands-free)
Small Bluetooth "Anki remotes" and study clickers act as a keyboard: each button sends a key. Block Simulator lets you choose what each button does, so you can work through a test or a review session without touching the keyboard. Creating a test still uses the keyboard and mouse.

**Set up once:** *Tools → Block Simulator → Remote setup* (or **Remote setup** at the top of Test mode). Press **Set up step by step**, then press the button you want for each action. Press Esc to skip one, then **Save**. The setup applies to both Test mode and the reviewer, and it's kept between sessions.

Suggested layout for a gamepad-style remote held with the buttons on top and the joystick under the thumb:

| Remote | Action | Test mode | Exam-style reviewer |
|---|---|---|---|
| Joystick up / down | Up / Down | Move between answer choices (skips struck-out choices) | MCQ cards: move between choices. Other cards: scroll |
| Joystick left / right | Previous / Next | Previous / next question | Look back read-only / show the answer, then rate |
| A (right) | Confirm | Next question. Tutor: reveal the answer. Dialogs: OK. Break: start the next block | Show the answer, then rate with the highlighted button |
| X (bottom) | Again | — | Rate Again (on the question side it shows the answer first) |
| Y (left) | Undo | — | Undo the last rating |
| B (top) | Mark | Mark the question | Mark the card |
| Side button | Lab values | Open or close Lab Values | Open or close Lab Values |

Hard, Good and Easy can also have their own buttons. In any dialog, joystick left and right move between the buttons and Confirm presses the highlighted one.

If pressing a remote button shows nothing in the setup window, the remote is probably in gamepad or mouse mode. Switch it to keyboard ("key") mode as its manual describes. If a button sends a key that Anki already uses in the reviewer (for example E = edit), the remote action wins while the exam-style reviewer is on.

### Tools in both modes
| Tool | Shortcut | Notes |
|---|---|---|
| Lab Values | Alt+L | Matches the official NBME sheet (April 2026), SI column included. Serum · Cerebrospinal · Blood · Urine & BMI tabs, search with highlighting, SI-unit toggle, a **Formulas** tab, resizable side panel |
| Calculator | Alt+C | Keyboard input, memory, √, x², ^, %, history, plus **unit conversions** (glucose, creatinine, BUN, Ca, Mg, phosphate, lipids, bilirubin, Hb, mm Hg↔kPa, lb↔kg, in↔cm, °F↔°C) |
| Notes | Alt+T | Per question |
| Mark | Alt+M | |
| Previous / Next | ← → (Test mode), Alt+P / Alt+N | |
| Answer choice | A–J or 1–9 (Test mode) | Right-click a choice (or Alt+click) to **strike it out** |
| Highlight | Select text | Yellow by default. Click a highlight to change its colour, strike it out, or remove it. Alt+select strikes text out |
| Reverse Color / Text Zoom | toolbar | Remembered between sessions |

## Adding your own questions

Test mode uses the **Block Sim MCQ** note type, which is created automatically. Its fields are:

| Field | Content |
|---|---|
| Question | Vignette and question stem. Images and tables are fine |
| Choices | One choice per line. "A." / "B)" labels are optional. Names like *E. coli* are safe, because a prefix is only stripped when every line is labelled in order |
| Answer | The correct letter, e.g. `C` |
| Explanation | Shown after answering |
| Objective | Optional "educational objective" take-away |
| Source | Optional |

You can add questions one at a time with Anki's **Add** window, or in bulk with **File → Import** using a CSV like [`templates/questions_template.csv`](templates/questions_template.csv). Choose the *Block Sim MCQ* note type and map the last column to Tags. Tags such as `Cardiology Pharmacology` power the subject filter.

These cards also work **on AnkiMobile and AnkiDroid** without the add-on, because the card template itself is interactive: tap a choice, then show the answer to see correct and incorrect.

## How this improves on Exam Block Reviewer

[Exam Block Reviewer](https://github.com/timmyar/exam-block-reviewer) is a good free add-on that puts Anki reviews in an exam-style layout. Block Simulator keeps that idea (the exam-style reviewer above) and adds the following:

| | Exam Block Reviewer 1.1.1 | Block Simulator |
|---|---|---|
| Real one-best-answer questions with choices, strike-outs and explanations | – | ✓ (note type + Test mode) |
| Timed exam with **no feedback until block end**, then full review | – (you see every answer) | ✓ |
| Test-day formats (40/60 blocks, multi-block with break pool, shelf pace) | 20-card blocks, 30 min by default | ✓ Step 1 / 2 CK / 3 / Shelf presets |
| qbank-style pools (unused / incorrect / marked / correct), subject filter, per-subject performance | – | ✓ |
| Lab values | 48 rows, **off by default**, no bilirubin, phosphorus, uric acid, LDH, INR or ABG | **On by default**, every row of the current official NBME sheet (April 2026) with NBME's own SI values, plus clearly-badged *extra* clinical values and a Formulas tab |
| Turn your AnKing cards / UWorld QIDs into new practice questions | – | ✓ (optional, your Claude API key) |
| Results update Anki scheduling | n/a | Optional, configurable, a single undo step for short tests |
| Works on mobile | – | MCQ cards: ✓ |
| Anki versions | 26.09.4–26.09.5 only | Tested on 25.09 and 26.09.5 |

## Accuracy notes (please read)

- **Lab values**: every exam-table row was checked line by line against NBME's official *Laboratory Values* PDF (April 2026 revision), and both columns, including the SI values, are copied exactly as NBME prints them. `tests/test_units.py` locks in key rows so they can't drift. That check corrected lipase (13–60 U/L) and intact PTH (10–60 pg/mL), added troponin I and D-dimer, and moved bleeding time and thrombin time, which are not on the current sheet, to *extra* rows. Rows badged **extra** (INR, BNP, lactate, B12…) are common clinical references that are *not* on the exam sheet. If NBME publishes a new revision, the **official NBME table** (linked at the bottom of the Lab Values panel) takes precedence.
- **Starter questions** were written for this add-on to follow standard Step 1 / Step 2 CK teaching. They are study material, not clinical guidance.

## Privacy & safety
- No accounts or tracking. Without the Claude feature, the add-on makes no network requests; the only link is the official NBME lab page, which opens in your browser.
- **Write questions with Claude** is off until you add an API key. When you use it, the text of the selected cards (no images, no review history) is sent to Anthropic's API, and nothing else.
- Test history, notes and per-question status are stored locally per profile in the add-on's `user_files` folder. They are never written to the collection and don't sync through AnkiWeb.
- Anki's scheduling changes only through its official scheduler API. That happens when you rate a card, or when a test ends if you have that setting on.

## For developers
```bash
python3 tests/test_units.py        # lab data + parsing (no Anki needed)
pip install "aqt[qt6]"             # then: end-to-end test inside real, headless Anki
python3 tests/run_tests.py         # 64 checks (test mode, grading, Claude writer with a faked API, remote, reviewer skin, MCQ, shortcuts)
python3 tools/build.py             # -> dist/block_sim-<version>.ankiaddon
```

License: MIT.
