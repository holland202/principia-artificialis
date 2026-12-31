# OPEN-ANSWERS-001: sixteen open questions from ten notes, tried

**Status: EXPLORATORY, SELF-TESTED. Not registered.** 2026-12-29. Scripts and outputs: [exact.py](../experiments/open_answers_001/exact.py) ([output](../results/open_answers_001/exact.txt)), [geometry.py](../experiments/open_answers_001/geometry.py) ([output](../results/open_answers_001/geometry.txt)), [nets.py](../experiments/open_answers_001/nets.py) ([output](../results/open_answers_001/nets.txt)).

Many notes end with predictions that nobody ran. These are the ones that need only a small program. Each was tried twice on the same day by Claude Duet: a first quick script with the guesses written down before it, then a second program written afresh, on other random seeds. The numbers here are from the second. The expected outcomes in it were set from the first, so it is a repetition and not a prediction.

| Note | Open question | Outcome |
|---|---|---|
| [038](../research_notes/note038_free_physics_principle.md) P4 | a wrong constraint helps at first and hurts later, and the turning point measures how wrong it is | **HELD.** At a distance of 0.1, 0.2 and 0.4 it starts to hurt at about 72, 31 and 17 samples. n times the distance squared is no constant (0.72, 1.25, 2.66) |
| 038 P5 | the benefit falls like 1/n for any convex constraint | **REFUTED as written.** It does for a flat constraint or a truth on its border (slopes −1.00 to −1.01). For a solid one with the truth inside, the benefit is gone after some thousand samples |
| 038 P6 | projecting at every step and once at the end meet as data grows | **REFUTED in general.** They meet for the note's independent inputs (ratio 1.000). With correlated inputs and a truth on an edge the first keeps an error about 17% lower (0.822 at n = 1280, 0.835 at n = 10240) |
| [039](../research_notes/note039_neural_darwinism.md) D4 | redundancy of the task bit goes with generalization, redundancy of the distractors with memorization | **First half HELD** (+0.679 over 100 networks), **second half REFUTED** (−0.042). All networks fit their own examples perfectly, so "memorization" is only the lack of generalization here |
| [040](../research_notes/note040_redundancy_dividend.md) R4 | sign flips again, with 60 networks | redundancy reaches +0.767. With 12 networks, as in the note, it falls under +0.7 in 25.6% of draws |
| 040 R5 | redundancy measured under sign flips reaches +0.7 | **HELD** (+0.725), and it is no better than plain redundancy (+0.767) |
| 040 R7 | a term that asks for redundancy beats dropout | **HELD as written** (+0.0162 against dropout 0.4), **REFUTED fairly** (−0.0162 against a dropout that was tuned as well) |
| [045](../research_notes/note045_stubbornness.md) U1 | redundancy predicts how long forgetting takes, 60 networks | **REFUTED again** (+0.587, bar +0.7) |
| [053](../research_notes/note053_soft_hyperdga.md) P4 | an exact reference closes the gap | **REFUTED.** The gap is 0.0646 to the exact graph and 0.0617 to the grid, so the relaxation is the cause |
| [054](../research_notes/note054_kx_allocation.md) P4 | Ollivier-Ricci curvature does what Forman could not | **HELD on the note's graph, under two conditions.** The walk behind the curvature must stay put half of the time, and the hops must go where the curvature is low. Then it gains +0.1800 over an even split. Forman loses both ways. On 24 other graphs of the kind it wins in 17, under our bar of 18. With a walk that never stays put it loses both ways |
| [062](../research_notes/note062_number_audit.md) P11 | reading both ends of a range adds only numbers that are found | **HELD** (10 of 10, all in note 067) |
| [064](../research_notes/note064_governed_outcome_feedback.md) D2 | 100 fresh cases stop the harmful change | **HELD**, with a bar that can hardly fail: 5 cases do it too |
| [065](../research_notes/note065_outcome_source_dependency.md) D1 | without a witness, committed reports are as weak as a visible audit | **HELD by construction.** With half of the reports witnessed, 18 of 400 batches still end in harm |
| 065 D2 | Dawid-Skene beats majority vote when honest sources differ | **HELD** (2.38% wrong labels against 7.76%). When two sources share a hidden fault it is the worse one (11.60% against 10.63%) |
| [067](../research_notes/note067_evaluator_sensitivity_bound.md) D1 | with 1% false alarms both bounds still cover | **HELD** (exact sums) |
| 067 D2 | canaries that are easier than real cases break the bound | **HELD**: it misses in 12.49% instead of 5%, and more canaries make it worse |

## Where the two programs differ

The verdicts are the same in both, except on how far 054 P4 reaches. Three other numbers moved, and one explanation changed.

- **065, half a witness.** The first program found 9 harmful changes in 100 batches. The second finds 2 in its first 100 and 18 in 400 others. Together that is 29 of 600, about 5%.
- **040 R7.** In the first program the fragment term had a slightly better accuracy than the tuned dropout. In the second it is slightly worse (−0.0012). Nothing speaks for the term.
- **039 D4, second half.** +0.290 in the first program, −0.042 in the second. Both are under the bar.
- **054 P4.** The first program won on 39 of 40 random graphs, the second on 17 of 24. The two draw their graphs differently. The second varies the sizes more, and most of its wins are small (median +0.1108). An earlier state of the second program had left out the walk that stays put and said "refuted". That was wrong, and the commits show both.
- **038 P6.** The first program saw a 5% gap for correlated inputs and took it as lasting. For a truth well inside the constraint the gap closes almost fully (the formula gives 0.996). It lasts when the truth lies on an edge.

## Controls

With `--sabotage` every question gets one planted fault, for example shuffled labels or a constraint that is not wrong. All answers then turn (0 of 6, 0 of 9 and 0 of 6 as recorded) and the scripts exit 1. A planted fault that is missed gives exit 2. The curvature code gives the known values for a ring (0) and a complete graph of five (0.750, and 0.625 when the walk stays half of the time).

**What this does not say.** All of these are the notes' own toy worlds: networks with 16 or 20 hidden units, one graph with 343 nodes, synthetic cases. The bars "+0.4" for 039, "within 1%" for 038 P6 and "18 of 24" for 054 are ours, because the notes give none. For 054 two walks and two directions were tried on one graph, so the best of the four looks better than it is. NOT RUN: 040 R6, 045 U4 to U6, 039 D5 and D6, 064 D3 and 065 D3, which need larger models or real data. (Later the same day 039 D5 and 045 U4 and U6 were tried at this size after all: [OPEN-ANSWERS-002](OPEN-ANSWERS-002_RESULTS.md).)

**Provenance (M13).** Claude Duet (Anthropic) at Chad Edward Holland's direction → human validation: not performed → human responsibility: Chad Edward Holland. Review level: direction only.
