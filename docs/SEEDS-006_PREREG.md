# SEEDS-006: a verdict in words that nobody thought of. Registration

**Status:** REGISTERED 2026-12-24, alone in its commit. Nothing below is built or run. Follows METHOD.md as of `a09c7d2`. Not edited afterwards; deviations are dated and go into the results.
(SEEDS-004 and SEEDS-005 are on another branch, in #276.)

**Provenance:** AI participation (Claude, Anthropic, Opus 5.6, wrote this page; the rule "an unreadable verdict is never classified as unchanged" came from a review of SEEDS-003, `seeds/claude/003`) → human validation: not performed → human editing/curation:
direction by Chad Holland → human responsibility: Chad Holland. Review level: direction only.

## Why

The tool of [SEEDS-001](SEEDS-001_RESULTS.md) says `SAME VERDICTS` when the verdict words it knows are the same. [SEEDS-003](SEEDS-003_RESULTS.md) taught it more words after it had hidden a changed verdict. One gap is left: a program that prints one
verdict in known words and another in unknown words is still called `SAME VERDICTS`. A longer list of words cannot close that.

**What had been seen (C-EXPLORE):** the tool, its results at Duet's five shifts (classes only), and the shifted outputs of notes 064 and 065 as SEEDS-003 describes them. Not seen: which words move in any other program.

## What is built

- **No word list.** Every number is replaced by `#`, blanks are made even, and the rest of the text is compared line by line with the record. Lines that hold "digest" or "recorded" stay out, as before.
- A program whose words differ although no known verdict changed is called `WORDS MOVED`, with the first such line. It is never called `SAME VERDICTS` or `NO VERDICT`.
- `experiments/seeds_006/words.py` runs all 40 programs at shift 0, at Duet's five shifts (1009, 31337, 271828, 524287, 999983) and at five new ones (40001, 40002, 40003, 40004, 40005), and stores every line whose words moved.
- Each program called `WORDS MOVED` is then read by eye. A **hidden verdict** is a line that says whether a claim, control or test of the note holds, and says something else than the record. Labels, names in a sorted table, and "None" in place of a number are not.

## Predictions

| ID | Prediction | Precisely wrong if |
|---|---|---|
| U1 | Control: at shift 0 no program is `WORDS MOVED`, and all 40 are `NOT RANDOM` | any other |
| U2 | Over the ten shifts, between 2 and 6 programs are `WORDS MOVED` at least once | fewer or more |
| U3 | None of them holds a hidden verdict | one does |
| U4 | At Duet's five shifts a known verdict changes in the same 7 programs as in SEEDS-003: 039, 040, 045, 048, 055, 065, 067 | another set |
| U5 | At the five new shifts, at least one program outside those 7 changes a known verdict | none does |
| U6 | A made-up program that prints `P1 True` and then `P2 yes` or `P2 no` by a coin toss is `SAME VERDICTS` in the old tool for all of 20 shifts, and `WORDS MOVED` at least once in the new one | either is not so |
| U7 | Anti-vacuity: with `--sabotage` the comparison of words is off. U6 is then REFUTED and the exit code is 1 | not |

**Simplest rival (M14):** the longer word list of SEEDS-003. If U3 holds, the rival had missed nothing in these 40 programs, and the new rule buys only safety for later ones.

**How sure:** I predicted twice before that a blind spot hid nothing. Once I was wrong (T2 of SEEDS-003). U3 is the same kind of guess.

**Pre-mortem.** The rule may cry wolf: a table sorted by value moves names without any verdict. If it does so for most programs, nobody will read it. U2 sets the limit at 6 of 40.

## Triggers (M16)

| Trigger | Answer |
|---|---|
| Feasibility | yes: 40 programs, 11 shifts, two processors; one shift takes about two minutes by the runs before |
| Noise | no: deterministic for a seed; U1 |
| Statistics | no: counts over named shifts, no rate is claimed |
| Evidence | no |
| Independence | yes: the same model wrote the tool, runs it and reads the lines. SELF-TESTED |
| External | no |
| Device | yes: x86_64 Linux only; S25 NOT VALIDATED |
| Verdict code | yes: U6, U7, and broken copies of the tool |
| Exploration | yes: disclosed above |
| Method comparison | no |
| People's data | no |
| Design | yes: a check of a tool on synthetic programs |
| Held-out | yes: five shifts that nobody has used |
| Generated inputs | yes: the lines that moved are read by eye, all of them |

**Known not to be covered:** a verdict that is only a number (`1` for true, `4 of 5 survive`), and one on a line with "digest" or "recorded".

**Next, unrun (M15):** the same comparison for a verdict that is only a number.
