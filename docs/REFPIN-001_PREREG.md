# REFPIN-001: would CI notice if a note's results changed? Registration

**Status:** REGISTERED 2026-12-24, alone in its commit. No fault has been planted and no checker written.
Follows METHOD.md as of `ef6059f`. This file is not edited afterwards; deviations are dated and go into the results.

**Provenance:** AI participation (Claude, Anthropic, Opus 5.6, a scheduled run) → human validation: not performed →
human editing/curation: direction by Chad Holland → human responsibility: Chad Holland. Review level: direction only.

## Question

`verify-notes.yml` runs the 39 `scripts/noteNNN_reference.py` and looks at their exit codes only. If a fault changes what one of
them prints, does that step go red? And does comparing the output with a recorded copy close the gap without false alarms?

## Seen before this registration (C-EXPLORE)

All 39 scripts were run twice with Python 3.13.18 / numpy 2.5.3 and once with Python 3.11.18 / numpy 1.26.4 / scipy 1.13.1,
at `ef6059f`, on one x86_64 Linux container. All 117 runs exit 0.

- Same environment, twice: 39 of 39 byte-identical.
- Between the two environments: 34 of 39 byte-identical. note067, note081 and note082 differ only in the printed Python version.
  note055 differs in one last digit (`9.944986e-04` and `9.944985e-04`). note058 differs because it scans live
  repositories with the installed Python, so its output is not a fixed result.
- note053 prints `P1 -> False` and exits 0. That refutation is recorded and right; the point is that nothing compares it.
- `results/expected_synthetic_output.json` holds expected values for notes 041 to 043, and no code reads it.

## Comparison rule (fixed here)

A script's output matches its record if the exit code is 0 and, after `python X.Y.Z` is replaced by `python <version>`:
both have the same number of lines, each line has the same text around its numbers, and each number equals the recorded one or differs by at
most one unit in the last printed place. An integer has no such allowance: it must be equal. note058 is excluded by name, with the reason
above, and the checker prints that every time. A reference script without a record, or a record without a script, is a failure.

## Planted faults (fixed here)

Population: the 38 scripts other than note058, with the arguments CI uses. In each script, every site of three kinds is listed in
source order: a number constant (integer `n` becomes `n + 1`; float `x` becomes `1.1 x`, and `0.0` becomes `0.1`; booleans and
docstrings excluded), a comparison (`<` and `>=` swap, `>` and `<=` swap, `==` and `!=` swap; the first operator of a chain), and an
arithmetic operator (`+` and `-` swap, `*` and `/` swap). Per script, 12 sites are drawn without replacement with
`random.Random("REFPIN-001/" + number)`; all sites if there are fewer. note064, note065 and note066 take 18 to 56 seconds a run,
so 3 each. One fault at a time, in a scratch copy of the repository. Time limit: 5 times the honest run plus 20 seconds.
Only the script itself is changed, never a module it imports.

Each fault gets one class: **RED** (exit not 0, or timeout), **GREEN-CHANGED** (exit 0, output does not match by the rule),
**TOLERATED** (exit 0, bytes differ, the rule says match), **SILENT** (exit 0, same bytes). An *effective* fault is RED or GREEN-CHANGED.
That the comparison catches every GREEN-CHANGED fault is true by definition and is not a finding.

## Predictions

| ID | Prediction | Precisely wrong if |
|---|---|---|
| P1 | At least 30% of effective faults are GREEN-CHANGED: today's step misses them | below 30% |
| P2 | At least 12 of the 38 scripts miss more than half of their own effective faults | fewer than 12 |
| P3 | At least 10 GREEN-CHANGED faults change a printed verdict: the ordered list of the words True, False, HELD, REFUTED, PASS, FAIL differs from the honest one | fewer than 10 |
| P4 | On GitHub's own runner (a machine not used so far) 38 of 38 scripts match the records made here, on the first try | any mismatch |
| P5 | The checker's self-test catches every planted case: a changed number, a changed verdict word, a changed integer, a missing line, an added line, a missing record, an orphan record, a crashed script, an empty output; and passes three benign ones: identical, other Python version, one unit in the last place. `--sabotage` (comparison off) exits 1 | any case wrong |
| P6 | At least 8 hand-written broken copies of the checker, covering each comparison and each fail-closed branch, are all caught by the self-test on the first run | any survives |

**Simplest rivals (M14).** (a) Exit codes only: today's step, measured by P1. (b) Compare bytes: already seen to raise 4 false alarms
in 38 between the two environments above, so it is not proposed; its count on GitHub's runner is reported beside P4.

**Pre-mortem.** The faults could be mostly SILENT, which leaves little to count: the class counts are printed. A script could be RED only because it
crashes: crashes (a traceback on stderr) are counted apart. The scratch copy could differ from the repository: the honest run
in it must match the record first, or that script is not counted and is named.

## Triggers (M16)

| Trigger | Answer |
|---|---|
| Feasibility | yes: 38 scripts; the counts above |
| Noise | yes: measured first, two runs in one environment and one in another. CONTROLS.md asks for three in one environment; a third is run before any fault is planted, and a difference stops the study |
| Statistics | no: shares of the drawn faults are reported as counts, with no claim about faults in general |
| Evidence | no: not about freshness or source of evidence |
| Independence | no: everything is self-tested, by one author |
| External | no |
| Device | yes: x86_64 Linux only. The S25 is NOT VALIDATED |
| Verdict code | yes: the checker. P5 and P6, missing means failure |
| Exploration | yes: listed above; logged in FORKS.md with the build |
| Method comparison | no |
| People's data | no |
| Design | yes: a fault-planting experiment on fixed code. It supports counts for these scripts and faults, not a rate for real mistakes |
| Held-out | yes: the comparison rule was set after seeing the two environments; P4 judges it on a third |
| Generated inputs | yes: the planted faults. Counts by class and by kind are printed, and ten GREEN-CHANGED faults are read by the author |

## Limits and next test

A record shows that an output has not changed. It does not show that the output, or the note, is right.
**Unrun (M15):** the same faults planted in the modules that reference scripts import.
