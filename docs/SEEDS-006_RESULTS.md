# SEEDS-006: results

**Status: 5 of 6 as registered, and U7 held. U6 REFUTED (kept): the test was worded wrongly. The gap in the tool was real, and in these 40 programs it had hidden no verdict.** [Registration](SEEDS-006_PREREG.md): commit `d9e6137`. Run on 2026-12-24, Python 3.13.18,
numpy 2.5.3, x86_64 Linux.

> **Correction, 2026-12-26, after ChatGPT's review:** this page says that a later program cannot hide a verdict behind an unusual word. That was false. Two claims that swap their answers (`P2 yes, P3 no` and `P3 yes, P2 no`) still came out as the same. Repaired in
> [SEEDS-008](SEEDS-008_RESULTS.md), with the limits named there. The numbers on this page stand: the repaired tool gives the same class in 400 of 400 cases.

> **2026-12-27:** the tool says `NO CHANGE SEEN` instead of `SAME VERDICTS` now. It is a filter for a reader and no guarantee; what it misses stands in [SEEDS-011](SEEDS-011_RESULTS.md). With the later tool, `--sabotage` prints another line for the made-up program ([output](../results/seeds_006/sabotage_2026-12-27.txt)); it still exits 1.

## What could have gone wrong, first

- **U6 REFUTED: I asked for something that cannot happen.** The old tool was to say `SAME VERDICTS` for all of 20 shifts. When the coin falls as in the record, the whole output is the record, and both tools say `NOT RANDOM`. That is so in 11 of 20. In the other 9 the old
  tool says `SAME VERDICTS` and the new one `WORDS MOVED`, which is what U6 was meant to test. I first wrote a softer condition into the program and changed it back to the registered one before the run was scored.
- **The first run was stopped after about 28 minutes,** because jobs here may take 30. None of its output was read. The program now saves after each shift, and the eleven shifts ran in three parts.
- **A guard in my own edit skipped three new test cases without a word.** The broken copies noticed: five of 22 survived. With the cases in place all are caught ([output](../results/seeds_006/broken_copies.txt)).
- **U3 rests on my own reading.** I wrote the tool and I read the lines. All of them are stored in [moved.json](../results/seeds_006/moved.json), the reasons in [reading.json](../results/seeds_006/reading.json). SELF-TESTED. S25 NOT VALIDATED.
- **One added line makes every later line count as moved.** In note 088 one longer example log gives up to 52 "moved" lines. The first line shown is the right one; the count is not a measure of anything.

## Output

```
programs: 40; NOT RANDOM at shift 0: 40
WORDS MOVED, shifts of 10: {'note043': 10, 'note088': 10}
VERDICT CHANGED at Duet's five: {'note039': 4, 'note040': 3, 'note045': 4, 'note048': 5, 'note055': 2, 'note065': 5, 'note067': 4}
VERDICT CHANGED at the five new: {'note039': 5, 'note040': 5, 'note044': 1, 'note045': 2, 'note048': 5, 'note053': 1, 'note055': 3, 'note065': 5, 'note067': 3}
STOPPED: none
note043, hidden verdict: False
note088, hidden verdict: False
made-up program: old tool {'NOT RANDOM': 11, 'SAME VERDICTS': 9}, new tool {'NOT RANDOM': 11, 'WORDS MOVED': 9}
what U6 was meant to say (deviation, 2026-12-24): each time the old tool said SAME VERDICTS the new one says WORDS MOVED: yes

U1  HELD
U2  HELD
U3  HELD
U4  HELD
U5  HELD
U6  REFUTED
VERDICT 5 of 6 as registered (U7: --sabotage)
DIGEST 20269038b6ad7fad84f66e6aa4555f28a9e18fd334409847b0660be6cfd9fadf
```

`--sabotage` (the comparison of words is off): the line "what U6 was meant to say" becomes NO, exit 1, so U7 HELD ([output](../results/seeds_006/sabotage.txt)).

## The two programs whose words move

- **Note 043** draws at random which kind of example it prints next, "Correct" or "Hallucinated". The word is the draw, not a judgement.
- **Note 088** prints one random example log for a person to look at.

Neither is a verdict, so the longer word list of SEEDS-003 had missed nothing here. **The simplest rival wins for these 40 programs.** What the new rule adds is that a later program cannot hide a verdict behind an unusual word.

## Two more verdicts that depend on the seed

The five new shifts changed a verdict in two programs that had passed Duet's five: note 044 (C1) and note 053 (P1), each at one shift. Over all ten shifts it is **9 of 40** programs, against 7 at Duet's five. Five shifts were too few to call a verdict stable.
Note 044 is followed up in [SEEDS-007](SEEDS-007_RESULTS.md). Note 053, looked up after the run (EXPLORATORY, [program](../experiments/seeds_006/after.py)):

```
note 088: 127 lines outside the example log; the same words in the same order at 10 of 10 shifts
note 053, 100 shifts: P1 False (as recorded) in 89; |soft(0.01) - hard| min 0.0008, median 0.0802, max 0.1724; bar 0.05
```

So note 053's refuted P1 is the usual outcome, not a lucky one. The gap between the soft and the hard score is anything from almost nothing to 0.17, so the note's 0.0617 says little about its size.

## What was changed

- `new_seeds.py`: `judge()` blanks out every number and compares the remaining words with the record. If words moved and no known verdict changed, it says `WORDS MOVED` and shows the first line. `classify()`, which SEEDS-003 uses, is unchanged.
- Four new made-up programs and six new broken copies.
- A dated addition in note 053. No registered result, status or title was edited.

## Still not covered

- A verdict that is only a number, such as `1` for true or `4 of 5 survive`.
- A verdict on a line that also holds "digest" or "recorded".

## Next, unrun (M15)

The same comparison for a verdict that is only a number. Prediction: at least one of the 40 programs states a result that way and changes it.

**Provenance:** AI participation (Claude, Anthropic, Opus 5.6, built, ran, read and wrote) → human validation: not performed → human editing/curation: direction by Chad Holland → human responsibility: Chad Holland. Review level: direction only.
