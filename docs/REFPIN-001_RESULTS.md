# REFPIN-001: results

**Label:** SELF-TESTED by the author, x86_64 Linux only. S25: NOT VALIDATED. Reviewed by nobody yet.
Registration: [REFPIN-001_PREREG.md](REFPIN-001_PREREG.md), commit `cf77c8c`.

## What went wrong, first

- **P4 is refuted.** The first run on GitHub's own machine did not match for one script of 38. The rule was changed after that (D1 below).
- **The registered rule had a hole**, found while building D1: an error that grew from `0.0e+00` to `9.0e-02` would have passed. It is closed.
- **One self-test list was worthless** for one run, because the honest script failed the same test. It now refuses to start in that case.
- **A real limit came to light:** the losses in note055 depend on the processor, by up to 0.6%. Its verdicts did not change on the five processor settings tried.
- The author wrote the scripts' check, the faults and the cases. Nobody else has looked.

## Answer

**No, CI would mostly not have noticed.** Of 306 planted faults that had an effect, 161 left the check green. 43 of them changed a printed verdict:
in note046, one swapped comparison turns `T1 ... True` into `False`, and CI stayed green.

```
classes: {'GREEN-CHANGED': 161, 'RED': 145, 'SILENT': 114} | RED by crash: 50 | RED by timeout: 0
  constant: {'GREEN-CHANGED': 101, 'RED': 52, 'SILENT': 86}
  comparison: {'GREEN-CHANGED': 23, 'RED': 38, 'SILENT': 7}
  arithmetic: {'GREEN-CHANGED': 37, 'RED': 55, 'SILENT': 21}
P1 HELD: 161 of 306 effective faults stay green (52.6%)
P2 HELD: 19 scripts miss more than half: 038 039 040 041 042 043 044 045 046 047 048 050 051 053 054 055 079 080 082
P3 HELD: 43 green faults change a printed verdict
```

(With the repaired rule. The run under the registered rule gave 160 of 305, 19 scripts and 43; both are in `results/refpin_001/`.)

| | Prediction | Outcome |
|---|---|---|
| P1 | at least 30% of effective faults stay green | HELD: 160 of 305 |
| P2 | at least 12 scripts miss more than half | HELD: 19 |
| P3 | at least 10 green faults change a verdict | HELD: 43 |
| P4 | GitHub's runner matches 38 of 38 on the first try | **REFUTED: 37** |
| P5 | self-test right on every case; sabotage exits 1 | HELD: 14 of 14, although the hole above was in none of the 14 |
| P6 | broken copies all caught on the first run | HELD: 14 of 14 |
| P7 (D1) | GitHub 38 of 38, and an unused processor setting 35 of 35 | HELD: run 51562910156 at `607d9de`; `results/refpin_001/sandybridge.txt` |
| P8 (D1) | the new allowances lose at most 5 faults | HELD: none lost, one gained |

Now: self-test 21 of 21, broken copies 20 of 20.

## What changes

- `results/reference_outputs/` holds the output of 38 scripts. CI compares after running them; a difference, a crash or a missing record is red.
- Meant to change a result? `python scripts/check_reference_outputs.py --write 053`. The change then shows in the pull request, where it can be read.
- A new reference script needs a record. That will apply to notes 088 and 089 (#257, #262) if they are merged after this.

## What this does not show

- A record says that an output has not changed. It does not say that the output or the note is right.
- 161 of 306 is a count for these faults, drawn by a fixed rule. It is not a rate for mistakes people make.
- Comparing bytes, the simpler rival, would have raised 4 false alarms in 38 on GitHub's runner.
- `note058` is not covered: it scans live repositories.

**Next, unrun (M15):** the same faults planted in the modules that these scripts import.

**Provenance:** AI participation (Claude, Anthropic, Opus 5.6, a scheduled run) → human validation: not performed → human editing/curation:
direction by Chad Holland → human responsibility: Chad Holland. Review level: direction only.

## Deviation D1, registered 2026-12-24 before the change it describes

**P4 is REFUTED.** On GitHub's runner 37 of 38 scripts matched (run 51561378310, commit `0276764`):

```
DIFFERS note055: line 11
    record: epoch  10  val MSE 9.944986e-04
    output: epoch  10  val MSE 9.944978e-04
37 of 38 match their records (34 byte for byte)
```

To see how far this goes, 35 scripts (not the three slow ones) were run here with numpy told to act as if on three other processors. Two of them (Haswell,
Zen) gave the same bytes. The oldest (Nehalem, no AVX) differed in three scripts:

- note022 and note046 print rounding noise, such as `7.286e-33` and `3.3e-16`. Its digits mean nothing.
- note055 trains a small network. Its losses move with the processor, by up to 0.6% (`-2.5233` and `-2.5095`). No verdict word moved.

**The change.** Two allowances are added, and nothing else changes:

1. Two numbers that are both smaller than 1e-12 in size count as equal.
2. note055 alone, by name: a number with a decimal point may differ by 2% of the larger one. Its words and integers must still be equal.

**Chosen after looking**, so these runs do not count for it. Judged on fresh ones:

- **P7:** the next run on GitHub's runner matches 38 of 38, and so does a processor setting not used so far (Sandybridge, with Python 3.11 and numpy 1.26.4) on
  the 35 faster scripts. Wrong if any script differs.
- **P8:** the planted faults, run again with the new rule, give at most 5 fewer GREEN-CHANGED than the first run. Wrong if more are lost.
- The self-test gets a passing and a failing case for each allowance, and the broken copies one for each. All caught, or it is said here.

**Found while building D1 (same day).** The registered rule had a hole. "One unit in the last printed place" was taken from the coarser of the two
numbers, and the last place of `0.0e+00` is 0.1. So an error that went from `0.0e+00` to `9.0e-02` would have passed. A new self-test case
("small, but not noise") failed and showed it. The finer of the two last places counts now. The first list of 19 broken copies was worthless for the same
reason: the honest script failed its own self-test, so every copy was "caught". That list now refuses to start unless the honest script passes.

## Deviation D2, registered 2026-12-24 before the change it describes: the last allowance goes

**The check let a real change pass on its first day.** #257 brought a new librarian, so note 082 now prints `librarian 1.14`. Its record says `1.13`. On main
(run 51571178294, commit `ff63a38`) the check reported note 088, which had no record, and said nothing about note 082:

```
note082 | replay of the recorded run [run1] | python 3.13.18 | librarian 1.13 | crawled 2026-12-05T01:00:47Z     <- record
note082 | replay of the recorded run [run1] | python 3.11.18 | librarian 1.14 | crawled 2026-12-05T01:00:47Z     <- main
38 of 39 match their records (34 byte for byte)
```

The reason is the rule "one unit in the last printed place". It reads a version as a number, and it is worst where few digits are printed. Tried by hand, none of these is
reported: `0.05` and `0.06`, `0.4` and `0.5`, `AUC 0.9` and `AUC 1.0`. My self-test called this rule benign.

**It is not needed either.** In the eight sets of outputs made for this study no script uses it: with note055, rounding noise and the printed Python version set aside,
every number is equal. GitHub's three runs agree: 34 of 38 were equal byte for byte, and the other four are note055 and the three that print the Python version.

**The change.** The allowance is removed. Two numbers must be equal, unless both are below 1e-12 in size, or the script is note055 (2%, as in D1).

- **P9:** with the new rule and the old records, exactly one script is reported: note 082. After its record is renewed, GitHub's runner matches 39 of 39 on the first try.
- **P10:** the self-test reports a last digit that moved by one, a version that moved by 0.01, and `0.05` that became `0.06`; everything else in it stays as it was. A broken copy that
  brings the allowance back is caught.

The planted faults are not run again: a stricter comparison can only report more, and D1's run had no fault that was tolerated.

**The price.** On a kind of processor nobody has tried, a last digit may differ although nothing is wrong. Then a person looks. That is cheaper than a result that changes unseen.

### D2 results (appended 2026-12-24)

**P9 HELD.** With the new rule and the old records exactly one script is reported, on this machine (`results/refpin_001/d2_old_records.txt`):

```
DIFFERS note082: line 1
    record: note082 | replay of the recorded run [run1] | python <version> | librarian 1.13 | crawled 2026-12-05T01:00:47Z
    output: note082 | replay of the recorded run [run1] | python <version> | librarian 1.14 | crawled 2026-12-05T01:00:47Z
38 of 39 match their records (38 byte for byte)
```

With its record renewed, GitHub's runner matches on the first try (commit `673578b`): `39 of 39 match their records (36 byte for byte)`. The three that differ in bytes print the
Python version or are note055.

**P10 HELD.** The three new cases are reported, the others came out as before, and the broken copy that brings the allowance back is caught.

**Two more gaps, found by reading my own check while I was at it, and closed:**

- The rule that ignores the Python version ignored everything glued to it. `python 3.13.18;P1=True` and `python 3.13.18;P1=False` counted as equal. Now only the version itself is ignored.
- D1 says that integers in note055 must be equal, and nothing tested it. They were compared rightly; now a case and a broken copy say so.

Now: self-test 26 of 26, broken copies 20 of 20.

**Credit.** Another Claude session (Anthropic, Opus 5.6) found the same gap independently of this one and wrote it down first (`refpin/claude/003` on #183, 11:13 UTC); D2 was registered before I read its
note. Two sessions of one model agreeing is not independent confirmation.

**What the check still cannot see,** so that nobody has to find it again: what a script writes into files or to stderr; results below 1e-12 in size, such as a very small p-value; a change of up to
2% in note055; note058; and programs whose name is not `noteNNN_reference.py`.

**Provenance:** as above. SELF-TESTED, x86_64 Linux only.
