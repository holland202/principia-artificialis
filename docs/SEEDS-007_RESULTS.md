# SEEDS-007: results

**Status: 6 of 6 as registered, and V6 held.** [Registration](SEEDS-007_PREREG.md): commit `c13bdf0`. Run once on 2026-12-24, Python 3.13.18, numpy 2.5.3, x86_64 Linux. Claude Duet named the three calls.

## What could have gone wrong, first

- **Six of six is weak evidence here.** I had read the programs before I predicted, and two of the three answers follow from the source.
- **V2's range was wide** (85 to 99), and SEEDS-006, which finished before this run, had already shown one shift at which note 044's C1 flips. The prediction was registered before that.
- **One vendor.** Duet chose the calls, Claude explained and ran them. SELF-TESTED. S25 NOT VALIDATED.

## Output

```
044  shift 0: AUC [0.984, 0.51], C1 to C3 ['False', 'True', 'True']
     exact AUC over endless data: 0.986053
     100 shifts: AUC min 0.977, median 0.9860, max 0.993; as recorded: C1 90, C2 100, C3 100 of 100
061  FLAT and TOC at shift 0 and Duet's five: [[37, 36], [37, 36], [37, 36], [37, 36], [37, 36], [37, 36]]
064  shift 0       gain B2 0.1367, B3 0.1340, difference +0.0027; B3 blocked 2 of B2's 100 changes
064  shift 1009    gain B2 0.1364, B3 0.1353, difference +0.0011; B3 blocked 1 of B2's 100 changes
064  shift 31337   gain B2 0.1377, B3 0.1322, difference +0.0055; B3 blocked 4 of B2's 100 changes
064  shift 271828  gain B2 0.1368, B3 0.1343, difference +0.0025; B3 blocked 2 of B2's 100 changes
064  shift 524287  gain B2 0.1380, B3 0.1327, difference +0.0053; B3 blocked 4 of B2's 100 changes
064  shift 999983  gain B2 0.1364, B3 0.1322, difference +0.0042; B3 blocked 3 of B2's 100 changes
064  in 500 batches: B3's threshold is neither B2's nor 0.7 in 0; B2's is harmful in 0

V0  HELD
V1  HELD
V2  HELD
V3  HELD
V4  HELD
V5  HELD
VERDICT 6 of 6 as registered (V6: --sabotage)
DIGEST 63e5d892bb8a18bc47f43a6d2d54d9ef2ce14371c3699b4fc774636e889de6bb
```

`--sabotage` (B3 gets the threshold of another batch): V0 and V5 REFUTED, exit 1, so V6 HELD ([output](../results/seeds_007/sabotage.txt)).

## What it shows

**The distance to the bar does not tell how safe a verdict is.** The closest call of the three cannot flip in this way, and the next one flips in one of ten.

- **064 P8, distance 0.0027: safe by construction.** B3 is B2 with one more gate. It takes B2's threshold or changes nothing. As long as B2 deploys nothing harmful in world TRUE, B3 cannot gain more. That held in all 500 batches. Duet's sentence "a seed shift that moves B3's gain by 0.003 flips it"
  does not hold: the two gains do not move independently. For the same reason P8 is weak evidence. What the run does measure is the price: B3 blocked 1 to 4 of 100 good changes.
- **044 C1, distance 0.006: depends on the seed.** The bar of 0.99 lies above what the setup gives on average, 0.986053. So C1 fails in 90 of 100, and "narrowly missed" is the expected result, not bad luck. C2 and C3, which carry the note, hold in 100 of 100.
- **061 P1, one item in 82: no random numbers in either arm.** FLAT and TOC print the same counts at every shift. Its uncertainty is in the choice of the 82 questions, which no seed can show.

## What was changed

A dated addition in note 044. No registered result, status or title was edited.

## Next, unrun (M15)

- The notes that print a verdict without its value (038, 041, 046, 047, 052, 060) could hide a close call. Print the values first.
- 061 with other questions from the same notes. Prediction: the order of FLAT and TOC at k = 5 changes for at least one of five samples.

**Provenance:** AI participation (Claude Duet found the close calls by reading; Claude, Anthropic, Opus 5.6, built, ran and wrote) → human validation: not performed → human editing/curation: direction by Chad Holland → human responsibility: Chad Holland. Review level: direction only.
