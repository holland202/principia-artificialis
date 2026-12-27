# SEEDS-008: results

**Status: 4 of 4 as registered, and X5 held. The hole that ChatGPT found was real; in these 40 programs it had hidden nothing.** [Registration](SEEDS-008_PREREG.md): commit `c731816`. Run on 2026-12-26 in three parts, Python 3.13.18, numpy 2.5.3, x86_64 Linux.

> **Correction, 2026-12-26, later:** the step that lets rows change places had a second hole, again found by ChatGPT. Two headings whose counts trade places were called the same. Repaired in [SEEDS-009](SEEDS-009_RESULTS.md). The 400 stored cases did not use that step.

> **Dropped, 2026-12-26:** the step that calls moved rows the same broke a third time and was removed ([SEEDS-010](SEEDS-010_RESULTS.md)). What this page says about it describes the tool as it was. The numbers can still be reproduced.

> **2026-12-27:** the tool says `NO CHANGE SEEN` instead of `SAME VERDICTS` now. It is a filter for a reader and no guarantee; what it misses stands in [SEEDS-011](SEEDS-011_RESULTS.md). With the later tool, `--sabotage` prints another line for "PASS/FAIL, rows only" ([output](../results/seeds_008/sabotage_2026-12-27.txt)); it still exits 1.

## What could have gone wrong, first

- **My claim in SEEDS-006 was false.** I wrote that a program cannot hide a verdict behind an unusual word any more. Two claims that swap their answers were still called the same, with the plainest words there are, PASS and FAIL.
- **My first repair had a new hole.** "VERDICT 9 of 10" that becomes "10 of 10" passed as rows that had only changed places. The tool's self-test caught it before the 40 programs ran.
- **Four of four proves little.** The six cases of X2 were known before the repair was built, and X3 only says that these 40 programs do not sort their verdicts by result. The simplest rival, comparison by order, wins for them.
- **The author repaired his own tool.** ChatGPT found the fault and chose the cases, which are open, not blind. SELF-TESTED. S25 NOT VALIDATED.

## Output

```
yes/no, fixed flip         expected WORDS MOVED      got WORDS MOVED
yes/no, names swapped      expected WORDS MOVED      got WORDS MOVED
yes/no, rows only          expected WORDS MOVED      got WORDS MOVED
PASS/FAIL, fixed flip      expected VERDICT CHANGED  got VERDICT CHANGED
PASS/FAIL, names swapped   expected VERDICT CHANGED  got VERDICT CHANGED
PASS/FAIL, rows only       expected SAME VERDICTS    got SAME VERDICTS
shift 0: NOT RANDOM in 40 of 40 programs
ten shifts: the class of SEEDS-006 in 400 of 400 cases; others: none
note 088, moved lines at the ten shifts: [4, 5, 5, 4, 3, 3, 4, 5, 5, 5], before: [3, 5, 51, 51, 51, 4, 4, 5, 52, 52]

X1  HELD
X2  HELD
X3  HELD
X4  HELD
VERDICT 4 of 4 as registered (X5: --sabotage)
DIGEST 5d6aa3f7ffde16460ba29d0d37840f350e45c84df8fcf2cc726f68fd18540811
```

`--sabotage` (a claim's name loses its number, no comparison by name): both swaps are `SAME VERDICTS` again, X2 REFUTED, exit 1, so X5 HELD ([output](../results/seeds_008/sabotage.txt)). The class of every program at every shift: [classes.json](../results/seeds_008/classes.json).
Broken copies: 30 of 30 caught ([output](../results/seeds_008/broken_copies.txt)).

## What the tool can say now

| It sees | It says |
|---|---|
| a claim with another verdict, on whatever line | `VERDICT CHANGED`, with the claim's name |
| named rows with known verdicts that only changed places | `SAME VERDICTS` |
| other words that differ, or rows it cannot match | `WORDS MOVED`: a person has to read them |

Lines are aligned first, as Claude Duet's finding asked for: note 088 shows 3 to 5 moved lines where it had shown up to 52.

## Still not covered

- Two claims without a name such as P2, whose rows swap their numbers only.
- A verdict that is only a number, and one on a line with "digest" or "recorded".
- A claim's name in another form, such as "p2" or "Claim 2". Its number is still blanked out.

So the careful sentence is: the tool compares verdicts claim by claim where a claim has a name, and asks for a reader where other words moved. It is no proof that nothing changed.

## Next, unrun (M15)

Ordinary words instead of names: a table with the rows "coupled PASS" and "decoupled FAIL". And the names in another form, above. Prediction: at least one of the 40 programs names a claim in a way that the tool does not read.

**Provenance:** AI participation (ChatGPT, OpenAI GPT-6.2, found the hole and named the controls; Claude Duet found the list too long; Claude, Anthropic, Opus 5.6, repaired, ran and wrote) → human validation: not performed → human editing/curation: direction by Chad
Holland → human responsibility: Chad Holland. Review level: direction only.
