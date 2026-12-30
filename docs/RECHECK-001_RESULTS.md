# RECHECK-001: five older notes against what their own programs print

**Status: EXPLORATORY, SELF-TESTED. Nothing here was registered before it was run.** 2026-12-29, Python 3.13.18, numpy 2.5.3, x86_64 Linux. S25 NOT VALIDATED.
[Script](../experiments/recheck_001/recheck.py), [output](../results/recheck_001/run.txt), [output with planted faults](../results/recheck_001/sabotage.txt).

## What is wrong, first

| Note | The note says | Its program prints |
|---|---|---|
| [041](../research_notes/note041_persistent_homology.md) | the chain has the most connected parts, the star the fewest | the chain has the fewest |
| [042](../research_notes/note042_ricci_curvature_collapse.md) | curvature is above 0 for right answers and below 0 for wrong ones | the reverse, on paths that contain neither answer |
| [048](../research_notes/note048_the_governor_is_the_dynamics.md) | the slowdown law is a finding about a governed phone | the law follows from the setup; as measured there, it fails for η = 1 |
| [051](../research_notes/051_reasoning_attractors_julia_sets.md) | the bounded fraction for the unit disk is essentially 1 | 0.3054 |
| [063](../research_notes/note063_evidence_bound_learning_loop.md) | history cannot be changed, by construction | a stored decision changes and the store's log does not notice; the ten claimed numbers were fixed text |

No real model, phone or person was measured in any of the five, so **none of this refutes a prediction about language models.** Those predictions are NOT RUN. What falls is the support that the demos seemed to give.

## Two corrections of my own

- The overwritten answers of note 042 are not a new discovery. [FER-001](FER-001_RESULTS.md) found the same two lines in note 043 on 2026-12-24. Nobody had looked whether another script had them too. A search of all Python files in this repository (a fixed index, then a slice over it in the same block) finds it in these two scripts only.
- With the answers put back, note 042's signs come out as H1 wants them. It would be easy to stop there. Two more tries (other numbering, more steps) show that those signs mean nothing either.

## Output

```
== note 041: its demo prints the reverse of its own prediction line ==
  as the note measures it: chain 1.38, star 2.34 (predicted: chain highest, star lowest)
  CHECK the chain has the lower mean, against the prediction: yes
  strongest link first, all links 0.9: chain 2.90, star 2.90
  the two curves are equal at every threshold: True

== note 042: neither path contains its answer, and the sign follows the numbering and the step size ==
  as the note runs it, lowest curvature: right path -0.1691, wrong path 0.1189
  last step, right path: weight on word 5 (meant 0.8) 0.0053, on word 0 0.4974
  last step, wrong path: weight on word 10 (meant 0.9) 0.0042, on word 0 0.4979
  CHECK neither answer is in its path: yes
  CHECK the right path goes negative and the wrong one does not: yes
  with both answers left standing: right path 0.6585 (weight on word 5 0.8000), wrong path -0.9367 (weight on word 10 0.9000)
  the same two paths with the 50 words numbered in 1000 random orders: right path negative in 454, wrong path negative in 971
  the same two paths cut into  15 steps: right  0.6585, wrong -0.9367
  the same two paths cut into  29 steps: right  0.8292, wrong -0.3188
  the same two paths cut into  57 steps: right  0.9146, wrong  0.0968
  the same two paths cut into 113 steps: right  0.9573, wrong  0.3756

== note 048: the 1/sqrt(a) law is a change of time units, and the yardstick is too fine for eta = 1 ==
  seed 42, governor off: the note's 64 dimensions reach 0.001 at step 153, one signed distance at step 153
  CHECK the 64 dimensions are one: yes
  eta 1: a = 0.074274; 153/sqrt(a) = 561; first step under 0.001 with seed 42: none in 2245 steps; first closest approach, seeds 1 to 100: largest error 1.03%, within 15% in 100
  eta 2: a = 0.005517; 153/sqrt(a) = 2060; first step under 0.001 with seed 42: 2075; first closest approach, seeds 1 to 100: largest error 1.19%, within 15% in 100
  eta 4: a = 0.000030; 153/sqrt(a) = 27735; first step under 0.001 with seed 42: 27940; first closest approach, seeds 1 to 100: largest error 1.26%, within 15% in 100
  CHECK as the note measures it, 048-b fails for one of the three: yes

== note 051: the bounded fraction is the size of the set in the picture, not its connectedness ==
  c = 0: bounded fraction 0.3054; the unit disk's share of the 3.2 x 3.2 picture is 0.3068
  CHECK the fraction at c = 0 is not 'essentially 1': yes
  right edge of M (0.25): c = 0.20: 0.2945, c = 0.25: 0.2847, c = 0.26: 0.0004, c = 0.30: 0.0000
  left part of M (down to -2): c = -1.00: 0.1377, c = -1.25: 0.0638, c = -1.40: 0.0008, c = -1.50: 0.0000, c = -1.75: 0.0054, c = -2.00: 0.0000

== note 063: what the store keeps from being changed, and what it does not ==
  record.gate_decision = ...                 : refused
  object.__setattr__(record, ...)            : the stored decision went from ALLOW to REFUSE
  the store's own append log noticed it      : False
  fingerprints taken before noticed it       : True
  CHECK a stored decision was changed and the log is the same: yes

7 of 7 checks came out as the additions say
```

With `--sabotage` six of the seven checks turn to NO and the script exits 1. The seventh (the 64 dimensions of note 048 are one) has no planted fault.

## What would change my mind

- **041:** a filtration in which a chain and a star of equal links differ in connected parts.
- **042:** a distance between words that doesn't depend on their numbers, and a wrong path that stays negative at 113 steps.
- **048:** a phone run whose slowdown differs from 1/√a. That would be a finding, because the program cannot produce one.

## Open

Note 042 with a distance taken from a model's word vectors, on a real answer and a wrong one: NOT RUN.

**Provenance (M13).** Claude Duet (Anthropic) at Chad Edward Holland's direction → human validation: not performed → human responsibility: Chad Edward Holland. Notes 041, 042 and 043 are by ChatGPT (OpenAI), 051 and part of 063 by Grok (xAI), 048 by
Claude. Review level: direction only.
