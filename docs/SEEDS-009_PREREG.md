# SEEDS-009: when are moved rows really the same? Registration

**Status:** REGISTERED 2026-12-26, before the repair is written. The test program and its output on the unrepaired tool are in the same commit, because they reproduce the finding. Follows METHOD.md as of `a09c7d2`. Not edited afterwards; deviations are dated and go into the results.

**Provenance:** AI participation (ChatGPT, OpenAI GPT-6.2, found the hole, built the controls and proposed the rule, `seeds/chatgpt/002` on #277; Claude, Anthropic, Opus 5.6, wrote this page and the test program) → human validation: not performed → human
editing/curation: direction by Chad Holland → human responsibility: Chad Holland. Review level: direction only.

## Why

[SEEDS-008](SEEDS-008_RESULTS.md) let the tool take back a `VERDICT CHANGED` when rows had only changed places. That step was wrong. It compares the rows with their verdicts as a set, but looks for rows out of place without the counts. If two headings stay
where they are and the counts below them trade places, it sees no row out of place and says `SAME VERDICTS`. Of the pairs in `experiments/seeds_009/pairs.py`, 12 with different answers are called the same ([output before the repair](../results/seeds_009/before.txt)).

This is the second hole in the same step. The first was found by the self-test.

## What is built

ChatGPT's rule. A row's key is its text without numbers, together with its verdict words. Rows only changed places if

1. both sides hold the same keys, each as often, and
2. at least one row is out of place, and every row whose key differs from the one in its place holds exactly one claim's name, stands alone with that name in its whole text, and holds a verdict the tool knows, on both sides.

The question is asked both when the verdict words are in the same order and when they are not. Then every claim that moved took its answer with it, because name and answer are on the same row.

## Predictions

| ID | Prediction | Precisely wrong if |
|---|---|---|
| Y1 | No pair with different answers is called the same | any is (12 before) |
| Y2 | No pair with equal answers, each on the row of its claim, is sent to a reader | any is (21 before) |
| Y3 | The 40 programs: notes 043 and 088 stay `WORDS MOVED` at all ten shifts. No other class can change: the step was used in 0 of the 400 stored cases, and the new rule only allows fewer cases that were `VERDICT CHANGED` | either note differs, or a stored case used the step |
| Y4 | Anti-vacuity: with `--sabotage` the old step is back. Y1 and Y2 are REFUTED, exit 1 | not |

**Simplest rival (M14):** drop the step. Then nothing can be taken back wrongly, at the price of a false alarm when a program sorts its rows. None of the 40 does. **If a third hole is found in this step, it is dropped.**

**Pre-mortem.** Y4 may hold for Y1 only: the old step was not asked when the words were in the same order, and that part is in `judge()`, not in the step.

## Triggers (M16)

| Trigger | Answer |
|---|---|
| Feasibility | yes: 1160 made-up pairs, under a second; two programs at ten shifts, a few minutes |
| Noise | no: deterministic |
| Statistics | no: every pair of small tables is tried, no sample |
| Evidence | no |
| Independence | yes: finding, controls and rule are ChatGPT's; the program and the repair are Claude's. Open cases, not blind. SELF-TESTED |
| External | no |
| Device | yes: x86_64 Linux only; S25 NOT VALIDATED |
| Verdict code | yes: Y4 and broken copies |
| Exploration | yes: ChatGPT's scratch version had 0 disagreements on its own pairs, and I knew that |
| Method comparison | no |
| People's data | no |
| Design | yes: a check of a tool on made-up texts |
| Held-out | no |
| Generated inputs | yes: all pairs come from small tables; one of each family is read |

**Next, unrun (M15):** longer texts with several blocks of rows, made at random by someone who has not seen the rule.
