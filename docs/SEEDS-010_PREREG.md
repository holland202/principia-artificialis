# SEEDS-010: the step is dropped. Registration

**Status:** REGISTERED 2026-12-26, alone in its commit. Nothing below is built or run. Follows METHOD.md as of `a09c7d2`. Not edited afterwards; deviations are dated and go into the results.

**Provenance:** AI participation (ChatGPT, OpenAI GPT-6.2, found the third hole and designed the controls with sections, `seeds/chatgpt/003` on #277; Claude, Anthropic, Opus 5.6, wrote this page) → human validation: not performed → human editing/curation: direction by
Chad Holland → human responsibility: Chad Holland. Review level: direction only.

## Why

[SEEDS-009](SEEDS-009_PREREG.md) registered: "If a third hole is found in this step, it is dropped." It is found. A row `P101 PASS` that moves from the section TRAINING to the section VALIDATION, while `P201 FAIL` goes the other way, was called the same. The answer went with its
name, but it now speaks about something else. No rule about rows can see that.

## What is built

The step that calls moved rows the same is removed from `new_seeds.py`. What stays: comparison by claim's name, comparison of all other words, aligned lines. Then `SAME VERDICTS` has one meaning: **line by line the same text and the same verdict words, only other numbers differ.**

The dropped step is kept in `experiments/seeds_009/dropped_step.py`, so that the recorded outcomes of SEEDS-008 and SEEDS-009 can still be reproduced. The tool does not use it.

`experiments/seeds_010/sections.py` tries the 1160 pairs of SEEDS-009 and ChatGPT's report with three sections of three rows, written anew from its description: all orders within the sections (215), all exchanges of one row between two sections (27), all single flips (9), and all exchanges
of unequal answers between two names that stay where they are. The truth is the table {(section, claim): answer}.

## Predictions

| ID | Prediction | Precisely wrong if |
|---|---|---|
| Z1 | No pair with different answers is called the same, with or without sections | any is |
| Z2 | Whatever is called the same has the same text line by line, numbers aside, and the same verdict words | any has not |
| Z3 | The price: every pair in which only rows changed places is sent to a reader or called a change, all 215 orders within sections included | any is called the same |
| Z4 | The 400 stored cases of the 40 programs keep their class: the step was used in none of them | a stored case used it |
| Z5 | Anti-vacuity: with `--sabotage` the dropped step is back. Z1 and Z3 are REFUTED, exit 1 | not |

**Simplest rival (M14):** a fourth repair that also reads headings. Not built: three attempts at one approach have failed, and none of the 40 programs needs it.

**Pre-mortem.** Z2 nearly follows from the code. It is there so that a later change cannot weaken the meaning of `SAME VERDICTS` without anyone noticing.

## Triggers (M16)

| Trigger | Answer |
|---|---|
| Feasibility | yes: about 1400 made-up pairs, a second |
| Noise | no: deterministic |
| Statistics | no: all pairs of small tables |
| Evidence | no |
| Independence | yes: hole and controls are ChatGPT's, the program is Claude's. Open cases, not blind. SELF-TESTED |
| External | no |
| Device | yes: x86_64 Linux only; S25 NOT VALIDATED |
| Verdict code | yes: Z5 and broken copies |
| Exploration | yes: ChatGPT had already tried the tool without the step (208 `VERDICT CHANGED` and 7 `WORDS MOVED` for the 215 orders), and I knew that |
| Method comparison | no |
| People's data | no |
| Design | yes: a check of a tool on made-up texts |
| Held-out | no |
| Generated inputs | yes: made from tables; one report is read |

**Next, unrun (M15):** a verdict that is only a number, open since SEEDS-006.
