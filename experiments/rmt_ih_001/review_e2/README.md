# Records of the review behind AMENDMENT_E2.md (2026-12-31)

By Claude Opus 5.6 (Claude Duet), except `gemini_scorer.py`. Self-tested, nothing trained. `PREDICTIONS.md` was written before the comparison and the mutants, after the first look at Gemini's scorer. Run from the folder above this one.

| Program | What it does | Output |
|---|---|---|
| `gemini_scorer.py` | the scorer Gemini (Google) sent on 2026-12-31, unchanged. By its own statement Gemini had seen no other scorer and ran nothing | |
| `python3 review_e2/compare2.py plain 0 1000`, `plain 1000 2000`, `ties 0 1000`, `ties 1000 2000` | three scorers on made-up panels | `compare2.txt`. `compare2_first.txt` is the first version, whose panels with ties never let E6 hold |
| the same on three copies of `check_e.py`, each with one wrong rule | can the comparison see a wrong rule? | `compare2_control.txt` |
| `python3 review_e2/posonly.py` | what a head can score that goes by position only; checks Gemini's calculation | `posonly.txt` |
| `python3 review_e2/mutate2.py .` (needs torch) | switches 43 rules off, one at a time, and runs all three test files | `mutants2.txt`. `mutants2_second_text_first_try.txt` is the first try for the second text (41 of 43), `mutants2_first_text.txt` belongs to the first text (31 of 31) |

**The guesses.** W1, W2 and W4 held in the end. W3 held for the ordinary panels (0 percent) and failed for the first version of the panels with ties (92 of 2,000 instead of more than 400); in the repaired version it is 1,329 of 2,000.
W4 failed at first: 28 of 31 rules were noticed, and three tests were added or sharpened. After that a stray bracket broke a test file and all 31 seemed to be noticed. Since then the unchanged copy has to pass first.
Two of the 31 rules were replaced in that step, because a second lock behind them made switching them off harmless.

The programs in `review_e/` belong to amendment 1 (commit 1fa197b) and are not kept in step with the current scorer.

**Second text, same day.** Gemini's counterexample to the first text's sentence on E5 is rebuilt as a small calculation in `test_heads_e.py` (`two_routers`). Its two heads are vectors made by hand, not trained models.

**Third text, same day.** Two more of Gemini's heads are in `two_routers`: one that goes by place and falls with relabelled keys, one that goes by content and does not. No program that makes, measures or scores a model changed, so the rules were not switched off again.
