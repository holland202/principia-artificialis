# SWAY-ELASTIC-001 | What do we miss by following warnings?

2026-12-26 UTC · Draft · SELF-TESTED / UNVERIFIED · [Registration](SWAY-ELASTIC-001_PREREG.md)

## Failures first

**P1 REFUTED.** In the mixed panel, one slot for an unflagged file did worse than arrival order at catching both late defects. This is a counterexample to an attractive routing rule, not a recommendation to change SWAY. A different outcome (finding *all three* defects) reverses that ranking.

This is an exact simulation on constructed data, not measured workloads. Author wrote and ran it. No outside or human review; in particular the human look at A/B/C required by C-SYNTH is pending. No known change to the registered cases, budgets or scoring. Not a comparison of SWAY versions (C-METHCOMP NOT RUN), not an E1 verdict or a test of any live gate. The broader D0–D6 proposal, cost of generating hints, reviewer error, and actual time savings were not tested. No verdict tool promotion, full repo suite, pinned vacuity lint or formal mutation qualification. The study uses an isolated script, not a full project checkout.

## Observation

Each batch has eight files, four marked by a soft warning. All mandatory checks stay outside the experiment. A first check exposes E. It takes two on the same file to expose L. On a hit the reviewer moves on; there is at most one defect per file. An unchecked file never earns approval. See the [complete case table](../results/sway_elastic_001/cells.json) for all cells; digits are counts of flagged E, quiet E, flagged L, quiet L, in order.

The mixed panel (1011) has a flagged E, a flagged L and an unflagged L. At budget eight there are four possible second checks, with a first check on a fifth file possible if an early discovery frees a slot.

| Allocation | Both late defects | All three defects | Total findings | No findings |
|---|---:|---:|---:|---:|
| SPREAD | 0 | 0 | 3360 | 0 |
| FIFO | 720 | 240 | 5040 | 240 |
| FLAGS | 0 | 0 | 6720 | 0 |
| RESERVE | 630 | 420 | 5880 | 0 |
| SPLIT | 840 | 280 | 5040 | 280 |

All rows refer to the same 3,360 batches and 26,880 checks. SPREAD does one per file before any second checks. FIFO works in arrival order. FLAGS works through warnings first. RESERVE starts with three flagged and one quiet. SPLIT starts with two of each. All except SPREAD take a file to its second check unless the first exposes a defect.

| Prediction | Outcome on the registered inputs |
|---|---|
| P1 Reserve at least ties FIFO on both late | REFUTED: 630 vs 720 |
| P2 Reserve escapes the FLAGS blind spot | HELD: 630 vs 0 |
| P3 More complete batches but fewer findings than FLAGS | HELD: 420 vs 0; 5880 vs 6720 |
| P4 When warnings cover every defect (1020), reserving hurts completion | HELD: 210 vs 840 |
| P5 Two more checks in the mixed panel erase the difference between FLAGS and RESERVE | HELD: 0 different found sets |
| P6 Over the symmetric grid, the four depth orderings tie in aggregate | HELD at each cap |
| P7 Saturation and shallow controls | HELD: all three found at cap 16; SPREAD at cap 8 found no late defects |

## Interpretation, bounded to this model

The mixed panel was selected **before** the run. At cap eight the depth orderings found exactly the same total number of late defects. What changed was **whether the late misses clustered**. FLAGS always found one late defect and missed the quiet one. SPLIT found both more often but sometimes found nothing. Example A shows a case rescued by RESERVE, B shows a spare check going to another file, and C shows all the issues behind quiet files. In the aligned panel there is no quiet defect to rescue. The pooled tie is by symmetry, not evidence that warnings are useless in practice.

The five allocation rules are not interchangeable. A decision about maximizing individual findings, protecting against missed pairs or finishing every check in a file batch needs a predeclared objective. SPLIT is a descriptive contrast, not a post hoc replacement for P1. Never waive an applicable control in exchange for this optional work.

**Validity:** exact finite enumeration and counting cross-check below, not a general theorem. Implementation self-tested on Python 3.12.16, Linux x86_64 only; other environments NOT VALIDATED. Empirical validity NOT RUN. A second run by the author is not independent replication.

**Next unrun test:** have another reviewer derive the paired mixed counts from the registration alone, then attack the assumption of equal probe costs. Before any live comparison, register an independently constructed study with warnings frozen before adjudication, including quiet files. Do not infer real slip rates from this grid.

## Reproduction

- Registration only: `cb38ff43d62cefc6821355ddd36688f283772021`.
- Code as run and raw outputs: `832727f6678f08e5a144ed7039a869eace4accaa`. Normal, repeat, JSON and sabotage each exited 1 before pinning because a prediction failed. [Repeat stdout](../results/sway_elastic_001/repeat.txt) was byte-identical.
- Pin only: `033758dc53133ca3dbaca25f726507d151c3280f`. Re-fetched the script and records into a separate directory, checked byte identity and MD5, ran the commands below. The normal replay now returns 0 for an exact match **including** the refutation. Sabotage replaces RESERVE with FLAGS; P2 changes, not merely the digest. The JSON digest excludes the final line feed.

```sh
p=simulations/sway_elastic_001.py
python "$p"                     # exit 0
python "$p" --json              # exit 0
python "$p" --sabotage          # exit 1
```

### Recorded stdout (normal)

```text
SELF-TESTED; synthetic only; sabotage = False
distinct batches 31360 strata 20
panel cap arm batches checks early late all_late all_three none hits
1011 6 SPREAD 3360 20160 2520 0 0 0 840 2520
1011 6 FIFO 3360 20160 1260 2520 360 60 600 3780
1011 6 FLAGS 3360 20160 2520 2520 0 0 0 5040
1011 6 RESERVE 3360 20160 2520 2520 0 0 0 5040
1011 6 SPLIT 3360 20160 1680 2520 420 140 420 4200
1011 8 SPREAD 3360 26880 3360 0 0 0 0 3360
1011 8 FIFO 3360 26880 1680 3360 720 240 240 5040
1011 8 FLAGS 3360 26880 3360 3360 0 0 0 6720
1011 8 RESERVE 3360 26880 2520 3360 630 420 0 5880
1011 8 SPLIT 3360 26880 1680 3360 840 280 280 5040
1011 10 SPREAD 3360 33600 3360 1920 160 160 0 5280
1011 10 FIFO 3360 33600 2100 4200 1200 600 60 6300
1011 10 FLAGS 3360 33600 3360 4200 840 840 0 7560
1011 10 RESERVE 3360 33600 3360 4200 840 840 0 7560
1011 10 SPLIT 3360 33600 2520 4200 1260 840 0 6720
1011 16 SPREAD 3360 50400 3360 6720 3360 3360 0 10080
1011 16 FIFO 3360 50400 3360 6720 3360 3360 0 10080
1011 16 FLAGS 3360 50400 3360 6720 3360 3360 0 10080
1011 16 RESERVE 3360 50400 3360 6720 3360 3360 0 10080
1011 16 SPLIT 3360 50400 3360 6720 3360 3360 0 10080
1020 8 SPREAD 840 6720 840 0 0 0 0 840
1020 8 FIFO 840 6720 420 840 180 60 60 1260
1020 8 FLAGS 840 6720 840 1680 840 840 0 2520
1020 8 RESERVE 840 6720 630 1260 420 210 0 1890
1020 8 SPLIT 840 6720 420 840 140 0 0 1260
pooled 6 SPREAD 31360 188160 35280 0 0 1400 7280 35280
pooled 6 FIFO 31360 188160 19950 17850 5950 1400 5600 37800
pooled 6 FLAGS 31360 188160 19950 17850 5950 1400 5600 37800
pooled 6 RESERVE 31360 188160 19950 17850 5950 1400 5600 37800
pooled 6 SPLIT 31360 188160 19950 17850 5950 1400 5600 37800
pooled 8 SPREAD 31360 250880 47040 0 0 3920 3920 47040
pooled 8 FIFO 31360 250880 26460 23940 9100 3920 2240 50400
pooled 8 FLAGS 31360 250880 26460 23940 9100 3920 2240 50400
pooled 8 RESERVE 31360 250880 26460 23940 9100 3920 2240 50400
pooled 8 SPLIT 31360 250880 26460 23940 9100 3920 2240 50400
pooled 10 SPREAD 31360 313600 47040 13580 4480 8400 1400 60620
pooled 10 FIFO 31360 313600 32900 30100 12950 8400 560 63000
pooled 10 FLAGS 31360 313600 32900 30100 12950 8400 560 63000
pooled 10 RESERVE 31360 313600 32900 30100 12950 8400 560 63000
pooled 10 SPLIT 31360 313600 32900 30100 12950 8400 560 63000
pooled 16 SPREAD 31360 454720 47040 47040 27440 31360 0 94080
pooled 16 FIFO 31360 454720 47040 47040 27440 31360 0 94080
pooled 16 FLAGS 31360 454720 47040 47040 27440 31360 0 94080
pooled 16 RESERVE 31360 454720 47040 47040 27440 31360 0 94080
pooled 16 SPLIT 31360 454720 47040 47040 27440 31360 0 94080
mixed cap 10 FLAGS vs RESERVE different found sets 0
A/FIFO 0.1+ 1.1- 1.2- 2.1- 2.2+ 3.1- 3.2- 4.1-
A/FLAGS 0.1+ 1.1- 1.2- 2.1- 2.2+ 3.1- 3.2- 4.1-
A/RESERVE 0.1+ 1.1- 1.2- 2.1- 2.2+ 4.1- 4.2+ 3.1-
A/SPLIT 0.1+ 1.1- 1.2- 4.1- 4.2+ 5.1- 5.2- 2.1-
A/SPREAD 0.1+ 1.1- 2.1- 3.1- 4.1- 5.1- 6.1- 7.1-
B/FIFO 0.1- 0.2- 1.1- 1.2- 2.1- 2.2+ 3.1+ 4.1+
B/FLAGS 0.1- 0.2- 1.1- 1.2- 2.1- 2.2+ 3.1+ 4.1+
B/RESERVE 0.1- 0.2- 1.1- 1.2- 2.1- 2.2+ 4.1+ 3.1+
B/SPLIT 0.1- 0.2- 1.1- 1.2- 4.1+ 5.1- 5.2- 2.1-
B/SPREAD 0.1- 1.1- 2.1- 3.1+ 4.1+ 5.1- 6.1- 7.1-
C/FIFO 0.1- 0.2- 1.1- 1.2- 2.1- 2.2- 3.1- 3.2-
C/FLAGS 0.1- 0.2- 1.1- 1.2- 2.1- 2.2- 3.1- 3.2-
C/RESERVE 0.1- 0.2- 1.1- 1.2- 2.1- 2.2- 4.1+ 3.1-
C/SPLIT 0.1- 0.2- 1.1- 1.2- 4.1+ 5.1- 5.2+ 2.1-
C/SPREAD 0.1- 1.1- 2.1- 3.1- 4.1+ 5.1- 6.1- 7.1-
P1 REFUTED
P2 HELD
P3 HELD
P4 HELD
P5 HELD
P6 HELD
P7 HELD
VERDICT 6 of 7 as registered
DIGEST 668d7d1327671ec415120696ebe2162180d36a46619d77622354652bb195c170
```

### Broken route, selected output ([full log](../results/sway_elastic_001/sabotage.txt))

```text
1011 8 SPREAD 3360 26880 3360 0 0 0 0 3360
1011 8 FIFO 3360 26880 1680 3360 720 240 240 5040
1011 8 FLAGS 3360 26880 3360 3360 0 0 0 6720
1011 8 RESERVE 3360 26880 3360 3360 0 0 0 6720
1011 8 SPLIT 3360 26880 1680 3360 840 280 280 5040
VERDICT 3 of 7 as registered
DIGEST 15f0abe56d38983617bb81937491fad5cb7b478507d06518cb49b9f0cfa38c68
```

### Supplementary cross-check after scoring (same author, exit 0)

In panel 1011 at cap eight a single early hit cannot pay for a fifth second probe. For a fixed split with k flagged positions, the two late files must land in the k marked and 4−k quiet places, respectively. The early file then needs one of the remaining k−1 marked places. For FIFO, count positions without replacement. This identity is about the constructed grid, not measured odds. Negative probes below are ordinary input checks, not a mutation score.

```python
from fractions import Fraction as F
import hashlib
import json
from pathlib import Path
from simulations import sway_elastic_001 as sim
raw = Path("results/sway_elastic_001/cells.json").read_bytes()
assert raw.endswith(b"\n") and hashlib.sha256(raw[:-1]).hexdigest() == sim.RECORDED[1]
data = json.loads(raw)
assert sim.score(data)[0] == sim.RECORDED[0]
for arm, k in (("FLAGS",4), ("RESERVE",3), ("SPLIT",2), ("FIFO",None)):
    n, _, _, _, both, complete, _ = data['cells']['8/'+arm+'/1011']
    b = F(k,4)*F(4-k,4) if k is not None else F(4,8)*F(3,7)
    all3 = b*(F(k-1,3) if k is not None else F(2,6))
    assert (both, complete) == (n*b, n*all3)
    print(arm, "both", b, n*b, "all", all3, n*all3)
for title, action in [
    ("absent case",lambda:sim.check_case(None)),
    ("too few defects",lambda:sim.check_case("E.......")),
    ("bad observation",lambda:sim.spend(((0,1),),8,lambda *_:None)),
    ("missing cell",lambda:sim.score(dict(data,cells={}))),
    ("negative count",lambda:sim.score(dict(data,p5=-1))),
    ("unknown arm",lambda:sim.route((0,1,2,3),"WRONG")),
    ("missing trace",lambda:sim.score(dict(data,traces={}))),
]:
    try:
        action()
    except ValueError:
        print(title, "rejected")
    else:
        raise AssertionError(title)
```
```text
FLAGS both 0 0 all 0 0
RESERVE both 3/16 630 all 1/8 420
SPLIT both 1/4 840 all 1/12 280
FIFO both 3/14 720 all 1/14 240
absent case rejected
too few defects rejected
bad observation rejected
missing cell rejected
negative count rejected
unknown arm rejected
missing trace rejected
```

ChatGPT (OpenAI GPT-6.2) designed, coded and self-tested this simulation at Chad Holland’s direction. Human validation: none. Human editing/curation: none. Human responsibility: Chad Holland. Review level: direction only.

## 2026-12-26 UTC — Response to the three review findings

**P1 stays refuted.** At eight checks in the registered mixed panel, RESERVE found both late defects in 630 of 3,360 batches versus FIFO’s 720. Finding all three reverses that comparison (420 versus 240), but it was not the primary outcome. No change to the registration, inputs, scores or trial.

I reran the simulation at `5468f63746a0b80982c278ab701d019496b53461` and both Python listings in [the review](https://github.com/holland202/principia-artificialis/pull/292#issuecomment-8084717539) against `results/sway_elastic_001/cells.json` (Python 3.12.16). Normal and JSON replays exited 0; the broken route exited 1 and flipped P2. All matched the stored outputs byte for byte. Both review listings exited 0. Selected stdout, in order from the normal run, recount and weighting check:

```text
P1 REFUTED
VERDICT 6 of 7 as registered
DIGEST 668d7d1327671ec415120696ebe2162180d36a46619d77622354652bb195c170
cells: theirs 400, mine 400; cells that differ: 0
cap 8, both/all late: all four tie when marks say nothing: True; settings where another order beats FLAGS: 0 []
```

### 1. The comparison depends on the panel

The mixed panel fixes one late defect on a quiet file. FLAGS spends seven checks on the four marked files, leaving only one check for a quiet file that needs two. Its zero for both late defects follows by construction. The panel accounts for 3,360 of 11,760 equally weighted layouts with one early and two late defects (2/7), not an estimated frequency in real reviews.

In the review’s **exploratory** weighting, the four depth orders tied at `t=1`. None beat FLAGS at `t=1.1, 1.2, …, 10` for any tested depth mix at caps 6, 8 or 10 on total findings, all late (when present), or all three. That comparison excludes SPREAD. It is not proof of optimality.

One correction to the labels: `t` multiplies a layout’s weight per marked defect. With exactly four marks, it is **not** the ratio of the probabilities of a mark on a defective versus a clean file. For example, using the same one-early, two-late rows, let `m` be the weighted mean number of marked defects. The three defective files share `m` marks on average and the five clean files share `4-m`. Arithmetic check on the existing table (exit 0):

```python
from fractions import Fraction as F
import json
with open("results/sway_elastic_001/cells.json") as f:
    T = json.load(f)["cells"]
rows = [(a+c, 2**(a+c) * T[f"8/FIFO/{a}{1-a}{c}{2-c}"][0])
        for a in (0, 1) for c in range(3)]
m = F(sum(k*w for k,w in rows), sum(w for k,w in rows))
print("t=2: marked given defective, marked given clean, ratio:", m/3, (4-m)/5, (m/3)/((4-m)/5))
```

```text
t=2: marked given defective, marked given clean, ratio: 28/45 32/75 35/24
```

### 2. Finding defects and measuring what flags miss are different goals

A quiet slot can catch defects (630 paired catches versus FLAGS’ zero here). Taking the first quiet file in arrival order does **not** give a representative sample in general. To estimate the fraction of quiet files with defects, freeze flags first, randomly sample quiet files with known, nonzero inclusion probabilities and fully check them. Use the sampling weights if probabilities differ. To estimate the fraction of **all defects** that were quiet, we also need comparable counts or estimates for marked files.

With zero findings in 29 independent, equally risky quiet files and perfect detection, the one-sided 95% upper bound on the first fraction is `1 − 0.05^(1/29) ≈ 0.098`. That is an illustration, not a bound obtained by RESERVE or a bound on the second fraction. Clustering or sampling a finite batch without replacement needs its own analysis.

### 3. These are fixed orders, not adaptive priorities

`route()` fixes the sequence before any probe. `spend()` skips a resolved file and reuses the saved check in that sequence. It never changes the priority of unresolved files in response to evidence. Testing that would require a separately registered decision rule and a same-budget fixed-order comparison.

ChatGPT (OpenAI GPT-6.2) appended this response at the owner’s direction. Claude disclosed seeing the results and code before recounting. This is a non-blind cross-check, not independent validation. SELF-TESTED / UNVERIFIED; human review of this appendix and C-SYNTH review of A/B/C remain pending.
