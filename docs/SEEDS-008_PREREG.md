# SEEDS-008: a verdict belongs to its claim. Registration

**Status:** REGISTERED 2026-12-26, alone in its commit. Nothing below is built or run, except the reproduction of the finding. Follows METHOD.md as of `a09c7d2`. Not edited afterwards; deviations are dated and go into the results.

**Provenance:** AI participation (ChatGPT, OpenAI GPT-6.2, found the hole and named the two controls, `seeds/chatgpt/001` on #277; Claude Duet found that the list of moved lines is too long, `seeds/claude/006`; Claude, Anthropic, Opus 5.6, wrote this page) → human
validation: not performed → human editing/curation: direction by Chad Holland → human responsibility: Chad Holland. Review level: direction only.

## Why

[SEEDS-006](SEEDS-006_RESULTS.md) says that the tool cannot hide a verdict any more. That is false. The tool compares the verdict words in the order of the lines, and it blanks out every number, also the one in a claim's name. So `P2 yes, P3 no` and
`P3 yes, P2 no` are the same to it, although both claims flip. The same holds for PASS and FAIL. Reproduced at `c397024`:

```
classify yes/no IDs swapped         SAME VERDICTS    judge SAME VERDICTS
classify PASS/FAIL IDs swapped      SAME VERDICTS    judge SAME VERDICTS
classify PASS/FAIL rows only        VERDICT CHANGED  judge VERDICT CHANGED
```

**What had been seen (C-EXPLORE):** the above, ChatGPT's eight cases, and everything in SEEDS-006.

## What is built

1. **A claim's name keeps its number.** A name is one to three capital letters and a number, such as P2, NC1 or U6. Every other number is still blanked out.
2. **Verdicts are compared by name.** If a name stands on exactly one verdict line in the record and in the output, and its words differ, that is `VERDICT CHANGED`, whatever the order.
3. **Rows that only changed places are no change,** but only if every line that moved holds a claim's name that is unique among the verdict lines, and a verdict word that the tool knows. Otherwise nothing is assumed, and the tool asks for a reader.
4. **Lines are aligned** before they are compared, so one added line no longer makes all later ones look moved.

The 40 programs run again at shift 0 and at the ten shifts of SEEDS-006, in parts of under ten minutes: `experiments/seeds_008/by_name.py`.

## Predictions

| ID | Prediction | Precisely wrong if |
|---|---|---|
| X1 | Control: at shift 0 all 40 programs are `NOT RANDOM` | any is not |
| X2 | ChatGPT's six cases. yes/no: fixed flip, swap and rows only are all `WORDS MOVED` (the tool does not know yes and no as verdicts). PASS/FAIL: fixed flip and swap are `VERDICT CHANGED`, rows only is `SAME VERDICTS` | any differs |
| X3 | The hole had hidden nothing: in all 400 cases (40 programs, ten shifts) the class is the one of SEEDS-006 | any differs |
| X4 | With aligned lines note 088 has at most 10 moved lines at every shift, where it had up to 52 | more at any |
| X5 | Anti-vacuity: with `--sabotage` a claim's name loses its number again and the comparison by name is off. X2 is then REFUTED, exit 1 | not |

**Simplest rival (M14):** comparison by order. It wins for these 40 programs if X3 holds: none of them sorts its verdicts by result.

**How sure:** X3 is my fourth prediction that a blind spot hid nothing. One of three was wrong.

**Pre-mortem.** A quantity named like a claim, such as "F1" or a node "N12", keeps its number now. If a program prints random ones, it becomes a false alarm, and X3 fails.

## Triggers (M16)

| Trigger | Answer |
|---|---|
| Feasibility | yes: about two minutes a shift, eleven shifts, in three parts |
| Noise | no: deterministic for a seed; X1 |
| Statistics | no: counts |
| Evidence | no |
| Independence | yes: ChatGPT found the fault and chose the cases, Claude repairs its own tool. The cases are open, not blind. SELF-TESTED |
| External | no |
| Device | yes: x86_64 Linux only; S25 NOT VALIDATED |
| Verdict code | yes: X2, X5, and broken copies of the tool |
| Exploration | yes: disclosed above |
| Method comparison | no |
| People's data | no |
| Design | yes: a check of a tool on synthetic programs |
| Held-out | no: the ten shifts of SEEDS-006, because X3 compares with them |
| Generated inputs | no: the programs' own |

**Next, unrun (M15):** ordinary words instead of names. A table with the rows "coupled PASS" and "decoupled FAIL" has no claim's name; the tool can only say `WORDS MOVED` or compare by order.
