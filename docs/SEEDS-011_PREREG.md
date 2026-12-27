# SEEDS-011: one key for each line. Registration

**Status:** REGISTERED 2026-12-26, late evening, before the repair is written. The test program and its output on the unrepaired tool are in the same commit, because they reproduce the finding. Follows METHOD.md as of `a09c7d2`. Not edited afterwards; deviations are dated and
go into the results.

**Provenance:** AI participation (ChatGPT, OpenAI GPT-6.2, found the four faults and designed the count grid, `seeds/chatgpt/004` on #277; Claude, Anthropic, Opus 5.6, wrote this page and the test program) → human validation: not performed → human editing/curation:
direction by Chad Holland → human responsibility: Chad Holland. Review level: direction only.

## Why

[SEEDS-010](SEEDS-010_RESULTS.md) says that `SAME VERDICTS` means the same text and the same verdict words, line by line. The tool does not check that. It compares the texts line by line, but the verdict words only as one list, and it blanks out too much:

| Fault | Example |
|---|---|
| a count is only read after one or two spaces, and nobody asks on which line it stood | `VERDICT 1 of 2` and `VERDICT   0 of 2` trade places |
| spaces are put around each number | `PASS 1` and `PASS1` look the same |
| the mark for a number is the plain character # | `cell #` and `cell 7` look the same |
| a plus or minus between two numbers goes with the number | `1+2` and `1-2` look the same |

[Before the repair](../results/seeds_011/before.txt), 2496 of 18432 pairs of the count grid with other counts pass (1344 as `SAME VERDICTS`, as ChatGPT counted, and 1152 as `NO VERDICT`).

## What is built

One key for each line: its text with slots for the numbers, together with its verdict words. The tool may say `SAME VERDICTS` or `NO VERDICT` only if the two lists of keys are equal.

- Spaces are made even **before** the verdict words are read.
- A slot is a character that no program prints. It is glued to a letter that touches the number, and stands free otherwise, so a wider column is no change.
- A sign belongs to a number only if no number, letter or closing bracket stands directly before it.
- Same text but other verdict words on some line: `VERDICT CHANGED`.

The 40 programs run again at shift 0 and at ten shifts, because every line is now read differently.

## Predictions

| ID | Prediction | Precisely wrong if |
|---|---|---|
| K1 | The nine open cases come out as they should: six are seen, three (only a number, a wider column, a sign) may be called the same | any does not |
| K2 | Count grid with 2 and with 4 spacings: no pair with other counts passes | any does |
| K3 | One changed letter in each line of the 40 records (1345 edits): none passes. This already held before the repair | any passes |
| K4 | The 40 programs: shift 0 is `NOT RANDOM` 40 times, and the class is the one of SEEDS-008 in 400 of 400 cases | any differs |
| K5 | Anti-vacuity: with `--sabotage` spaces and slots are as before. K1 and K2 are REFUTED, exit 1 | not |

**Simplest rival (M14):** call only identical outputs the same, and send everything else to a reader. No fault of this kind is possible then, but every changed number is an alarm, and the check loses its use: that is 197 of the 400 stored cases, where the tool now sends or reports 77.

**If another false "same" is found outside the limits named below,** the tool stops saying `SAME VERDICTS`. It will say `NO CHANGE SEEN`, and the pages will say that it is a filter for a reader and no guarantee.

**Pre-mortem.** K4 is the one that can fail: a program that glues a sign or a number to its text in a way that depends on the value becomes a false alarm.

## Limits, named before the run

- A verdict that is only a number.
- A line with "digest" or "recorded".
- `1 -2` against `1 +2`: with a space before it and none after it, a sign is read as part of the number.
- Spaces themselves: lines that differ only in the number of spaces are the same.

## Triggers (M16)

| Trigger | Answer |
|---|---|
| Feasibility | yes: made-up pairs two seconds; 40 programs at eleven shifts about two minutes each, in three parts |
| Noise | no: deterministic; K4 at shift 0 |
| Statistics | no: whole grids and one edit for each line |
| Evidence | no |
| Independence | yes: faults and grid are ChatGPT's, the program is Claude's. Open cases, not blind. SELF-TESTED |
| External | no |
| Device | yes: x86_64 Linux only; S25 NOT VALIDATED |
| Verdict code | yes: K5 and broken copies |
| Exploration | yes: ChatGPT's results and the output before the repair were known |
| Method comparison | no |
| People's data | no |
| Design | yes: a check of a tool on made-up texts and synthetic programs |
| Held-out | no: the ten shifts of SEEDS-008, because K4 compares with them |
| Generated inputs | yes: the grid from numbers, the edits from the 40 records |

**Next, unrun (M15):** a verdict that is only a number, open since SEEDS-006.
