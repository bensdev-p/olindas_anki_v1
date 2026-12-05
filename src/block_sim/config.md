**Block Simulator settings**

Most settings are easier to change inside the add-on (Test mode → Settings, and the toolbar buttons). Every key here is optional.

| Key | Default | Meaning |
|---|---|---|
| `reviewer_skin` | `false` | Show Anki's normal reviews in the exam-style interface. Toggle with *Tools → Block Simulator → Exam-style reviewer* (Ctrl+Shift+B). |
| `toggle_shortcut` | `Ctrl+Shift+B` | Shortcut for the toggle above (restart Anki after changing). |
| `test_shortcut` | `Ctrl+Shift+T` | Shortcut that opens Test mode (restart Anki after changing). |
| `block_size` | `40` | Cards per block in the exam-style reviewer (test day: 40). |
| `block_minutes` | `60` | Block timer in the exam-style reviewer (test day: 60). |
| `timed_reviews` | `true` | Count the block time down (`true`) or just show time elapsed (`false`). The timer never grades or skips anything. |
| `show_intervals` | `false` | Show Anki's next-interval text on the rating buttons. |
| `mcq_suggest_rating` | `true` | For Block Sim MCQ cards in the reviewer: highlight **Again** if you chose wrong, **Good** if right, and make Space/Enter use it. |
| `grade_mode` | `"due_new"` | Test mode → Anki scheduling. `due_new`: only cards that are new or due today; `all`: every card in the test; `none`: never. Correct = Good, incorrect/omitted = Again. |
| `marked_correct_hard` | `true` | In Test mode, a correct answer you marked (a guess) is graded **Hard**. |
| `allow_pause` | `true` | Show a Pause button in Test mode (test day has none). |
| `prefs` | `{}` | Display preferences saved by the interface (text zoom, reverse colour, lab panel width...). |

Add-on data (tests, per-question history, notes) is stored per profile in this add-on's `user_files` folder, never in your collection, and does not sync through AnkiWeb.
