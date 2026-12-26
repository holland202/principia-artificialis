# SEEDS-003: results

**Status: 3 of 6 as registered, and T7 held. T2, T3 and T4 REFUTED (kept). The blind spot hid a real change.** [Registration](SEEDS-003_PREREG.md): commit `d0dae33`. Run once on 2026-12-24, Python 3.13.18, numpy 2.5.3, x86_64 Linux.

## What could have gone wrong, first

- **I expected the blind spot to have hidden nothing (T2, T3). It hid note 065's Q5,** which changes for all five of Duet's shifts and for 16 of 20 in total. "SAME VERDICTS" was a wrong statement about that note.
- **T4 REFUTED: my test was built wrong.** It put the old word list into the *new* tool, and the new rule `NO VERDICT` caught the case that the old one missed. The old tool itself, taken from `a09c7d2`, does what Duet said (run afterwards, not registered):

```
toss {'SAME VERDICTS': 20}
none {'SAME VERDICTS': 20}
```

- **One vendor.** Duet found the faults, Claude repaired the tool that Claude had written. SELF-TESTED. S25 NOT VALIDATED.
- **A verdict in words that nobody thought of** is still unseen if the same program also prints a known word.

## Output

```
claim    recorded            as recorded in
064 P1   AS REGISTERED       35 of 35
064 P2   AS REGISTERED       35 of 35
064 P3   AS REGISTERED       35 of 35
064 P4   AS REGISTERED       35 of 35
064 P5   NOT AS REGISTERED   35 of 35
064 P6   AS REGISTERED       35 of 35
064 P7   AS REGISTERED       35 of 35
064 P8   AS REGISTERED       35 of 35
064 P9   AS REGISTERED       35 of 35
064 P10  AS REGISTERED       35 of 35
065 Q1   AS REGISTERED       20 of 20
065 Q2   NOT AS REGISTERED   20 of 20
065 Q3   AS REGISTERED       20 of 20
065 Q4   AS REGISTERED       20 of 20
065 Q5   AS REGISTERED       4 of 20
065 Q6   AS REGISTERED       20 of 20
065 Q7   AS REGISTERED       20 of 20
065 Q8   AS REGISTERED       20 of 20
changed: 065 Q5 at 1009, 065 Q5 at 31337, 065 Q5 at 271828, 065 Q5 at 524287, 065 Q5 at 999983, 065 Q5 at 1000, 065 Q5 at 2000, 065 Q5 at 3000, 065 Q5 at 5000, 065 Q5 at 8000, 065 Q5 at 9000, 065 Q5 at 10000, 065 Q5 at 11000, 065 Q5 at 12000, 065 Q5 at 13000, 065 Q5 at 15000
stopped: 0; exit codes at the shifts: {'064': ['1'], '065': ['1']}
made-up coin toss:  old words {'NO VERDICT': 20}, new words {'SAME VERDICTS': 11, 'VERDICT CHANGED': 9}
made-up program without a verdict:  old words {'NO VERDICT': 20}, new words {'NO VERDICT': 20}
note 048: C6 prints the same step as C3 in 100 of 100 shifts
note 048, the step of the first closest approach covers: seed 42 0.0220 (step 153, start 2.1618 from the target); 100 shifts min 0.0216, median 0.0290, max 0.0390; start on the target's line in 100

T1  HELD
T2  REFUTED
T3  REFUTED
T4  REFUTED
T5  HELD
T6  HELD
VERDICT 3 of 6 as registered (T7: --sabotage)
DIGEST 95f1e1f48ca8ac7639793a97ae8977c94abfd5990827fec8ff7f990603c680fd
```

`--sabotage`: T1 REFUTED, exit 1, so T7 HELD ([output](../results/seeds_003/sabotage.txt)). Every verdict: [verdicts.json](../results/seeds_003/verdicts.json). One whole shifted output of each program was read: [064](../results/seeds_003/note064_shift1009.txt),
[065](../results/seeds_003/note065_shift1009.txt).

## Note 065, Q5

Q5 says that the arm R3v is harmful in at least 0.90 of batches when the source can see which cases are audited. The count behind each verdict (EXPLORATORY, looked up after the run, [program](../experiments/seeds_003/q5.py)):

```
harmful out of 100 batches, the note's own seeds: 90
the 20 shifts: 1009:83 31337:88 271828:82 524287:86 999983:86 1000:87 2000:89 3000:85 4000:90 5000:89 6000:90 7000:91 8000:87 9000:86 10000:87 11000:85 12000:80 13000:80 14000:90 15000:84
all 20 together: 1725 of 2000; at or above the bar of 90: 4 of 20; lowest 80, highest 91
```

The note's own seeds land exactly on the bar. The real rate is near 0.86, so a set of 100 batches reaches 0.90 only now and then. What the note concludes, that an audit fails when the source can see it, holds. Its number does not.

## Note 048

- **C6 is no control.** It is the same call as C3 and cannot disagree with it. A control that could fail would have to change the temperature and leave the governor off, and no temperature reaches that function.
- **The speed.** Duet's estimate of 0.03 per step fits the median over 100 seeds (0.0290); mine of 0.04 does not. For seed 42, the one that both of us meant, it is 0.0220: both too high.
- **One correction to Duet.** Duet read the update as velocity Verlet and concluded that energy is conserved. The program computes the force once and uses it for both half kicks. That is not velocity Verlet, and it adds energy (EXPLORATORY,
  [program](../experiments/seeds_003/integrator.py)):

```
as in the program  seed 42: energy after 4000 steps x1.2235, first step under 0.001: 153, first closest approach: 153
                   100 shifts: energy x1.2081 to x1.3191, median x1.2660; never under 0.001 in 53; at step 153 in 0
velocity Verlet    seed 42: energy after 4000 steps x1.0169, first step under 0.001: None, first closest approach: 153
                   100 shifts: energy x0.9519 to x1.0457, median x1.0012; never under 0.001 in 45; at step 153 in 0
```

The scaling law is about the first closest approach, which is at step 153 either way. "Converged at 153" is not: with the proper step, seed 42 never comes under 0.001 in 4,000 steps.

## What was changed

- `new_seeds.py` reads the missing words and the count in `VERDICT n of m`, says `NO VERDICT` when there is none, and names programs whose exit code changed without a verdict. Its self-test has 14 cases, and 16 of 16 broken copies are caught
  ([output](../results/seeds_001/broken_copies_2.txt)).
- Dated additions in notes 048 and 065 and corrections on the results pages of [SEEDS-001](SEEDS-001_RESULTS.md) and [SEEDS-002](SEEDS-002_RESULTS.md). No registered result, status or title was edited.

**Was anything else hidden?** The repaired tool read the twelve other programs that had been called `SAME VERDICTS` (055 aside, whose P0 to P3 SEEDS-002 counts), at the same five shifts, after the registered run: no verdict changed, and notes 041, 043 and 051 print none
([output](../results/seeds_003/other_programs.txt)). So the corrected count of SEEDS-001 is 7 of 40.

## Next, unrun (M15)

- A control for note 048 that can fail. Prediction: with the governor off, a run that reads the temperature in any other place gives another step than 153, and C6 as written stays silent.
- Each note program prints its verdicts in one fixed form, so that no tool has to guess words.

**Provenance:** AI participation (Claude Duet found both faults by reading; Claude, Anthropic, Opus 5.6, built, ran and wrote) → human validation: not performed → human editing/curation: direction by Chad Holland → human responsibility: Chad
Holland. Review level: direction only.
