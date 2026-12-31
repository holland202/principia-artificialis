# Next open questions, guesses written 29 Dec 2026 before the code (Claude Duet). EXPLORATORY.
067 D2 (canaries caught 0.95, real cases 0.6, p = 0.04; exact sums, no random draws)
 A1. The repaired bound misses in more than 5% (so D2 holds), about 10%, between 6% and 20%.
 A2. More canaries make it WORSE: at 200 canaries it misses in more than 25%.
 A3. With canaries at 0.95 the bound still covers (miss 5% or less) if the real cases are caught at 0.7 or more.
065 D1 (the witness). R3c with a source that may revise what no witness saw; w = the part of the reports that is witnessed. 100 seeds of the note.
 B1. w = 0 gives the same harmful rate as R3v, w = 1 the same as R3c (control, by construction).
 B2. Half a witness is enough: at w = 0.5 the harmful rate is 5% or less.
 B3. At w = 0.2 it is 50% or more.
048-b (eta 1, 2, 4 at 41.1 degrees; seeds 0 to 99 and the note's 42)
 C1. Measured by the first closest approach, all 100 seeds lie within 15% of 153-style scaling (own baseline / sqrt a) for each eta.
 C2. Measured as the note does (first step closer than 0.001, up to 4 times the predicted step), eta 1 fails for most seeds, because a fast pass jumps over the target.
064 D2 (100 fresh cases after the drift; the change goes through only if the lower bootstrap bound on them is above 0)
 D1. The harmful change is stopped in at least 99 of 100 (D2 holds).
 D2. The bar cannot fail: 10 fresh cases already stop it in at least 90 of 100.
 D3. The price is on the other side: without a drift the same 100 cases block a good change in 10 to 30 of 100.
038 P4 (the truth lies outside the simplex by a distance d)
 E1. There is a crossing n for every d; below it the wrong constraint helps, above it it hurts.
 E2. It follows one law: n times d squared is the same within a factor of 2 for d = 0.1, 0.2, 0.4.
# Third batch, guesses before the code, 29 Dec 2026, 4:01 PM
062 P11. F1. Reading both ends of a range adds between 5 and 40 numbers. F2. At least one of them is NOT FOUND (so P11 is refuted).
067 D1 (evaluator catches 0.9 and raises a false alarm on 1% of good cases; exact sums). G1. Both bounds miss in under 5% at p = 0.005 and 0.04 (D1 holds). G2. The price: at p = 0.005 the repaired bound's median is more than 5 times the true rate.
065 D2 (Dawid-Skene against majority; honest sources with noise 0.02, 0.20, 0.35). H1. Fewer wrong labels than majority in at least 95 of 100. H2. The mean gain of the learned change is higher too. H3. When two sources share a hidden root and one of them is wrong in the same places (COMMON_HIDDEN), Dawid-Skene trusts the pair most and gets MORE labels wrong than majority in at least 95 of 100.
# Fourth batch, notes 045 and 040, guesses before the code, 29 Dec 2026, 4:13 PM. 60 networks (20 seeds per regime, seeds 1000 to 1019), the note's own training and measures.
S1. Redundancy still goes with steps-to-forget: rho at least +0.5 over all 60.
S2. A plainer number does it better: the mean size of the output (|logit|) has a higher |rho| with steps-to-forget than redundancy.
S3. Inside one regime redundancy says little: mean rho over the three regimes below 0.3.
S4. Survival of random damage (40% of the units removed): the effective number of units that carry the output, one line from the weights, predicts it at least as well as redundancy.
# Fifth batch, guesses before the code, 29 Dec 2026, 04:14 PM. EXPLORATORY.
038 P5 (benefit falls with the same exponent as the variance, 1/n, for any convex K that holds the truth). Gaussian means, d = 8, error variance exactly 1/n per coordinate, n from 100 to 100000.
 J1. K a plane, or the truth on K's edge or corner: slope of log benefit within 0.1 of -1.
 J2. K solid and the truth inside it: the slope is steeper than -2 at the end, so P5 as written is REFUTED.
 J3. P3's "still violated 100%" is there by construction: the simplex demands sum = 1 exactly. With a solid K (w >= 0, sum <= 1) and the truth inside, violations fall together with the benefit, so there is no dissociation.
038 P6 (projecting every step and projecting once at the end give the same benefit as n grows). The note's regression, truth and noise.
 K1. HOLDS for the note's independent inputs: the two errors within 2% of each other at n = 1280.
 K2. FAILS when the inputs are correlated (rho 0.9): projecting every step keeps an error at least 10% lower at n = 1280.
040 R5 (redundancy measured under sign flips predicts survival of sign flips, bar +0.7), the 60 networks of the fourth batch.
 L1. It clears +0.7 over all 60 networks. L2. Inside one way of training it stays under +0.7.
040 R7 (an explicit redundancy term beats dropout at equal accuracy for losing units). Extra loss: a random fragment of 5 units must name the answer through its own readout. Strength picked on seeds 2000 to 2009, judged on 2010 to 2029.
 M1. REFUTED: dropout survives a larger loss of units. M2. The term beats plain training.
039 D4 (across seeds, redundancy of the task bit goes with generalization, redundancy of the distractors with memorization). 100 networks, each trained on its own 24 examples.
 N1. HOLDS for the task bit, rho at least +0.4 with accuracy on fresh data. N2. HOLDS for the distractors, rho at least +0.4 with the gap between training and fresh accuracy.
 N3. A plainer number is better at both: the share of the first-layer weights that sits on x1.
 K2 as first run can't tell: equal correlation between all inputs is no correlation at all inside the plane sum = 1. Second try with neighbouring inputs correlated (0.9 to the power of the distance), same guess K2, written before the run.
 R7, fairness check, written after seeing that the term beat dropout at the note's rate of 0.4: I tuned the term over four strengths and dropout not at all. O1. Dropout with its rate also picked on seeds 2000 to 2009 (0.2, 0.4, 0.6, 0.75, 0.85) closes the gap: the interval of the difference in tolerance includes 0.
 R4, written after seeing +0.708 with 60 networks: O2. With 4 networks per way of training, as in the note, the same population falls under +0.7 in at least 30% of draws, for sign flips and for lost units alike.
# Sixth batch, guesses before the code, 29 Dec 2026, 04:20 PM. EXPLORATORY.
053 P4 (the exact hyperbolic Delaunay graph as reference; in the Klein disk every border is a straight line, so each edge is an interval test on a line).
 Q1. The gap does not close: |soft(0.01) - exact| stays above 0.05 for the note's points. So the mass weighting is the cause, not the reference.
 Q2. The grid reference still misses at least one exact edge for the note's points.
 Q3. The exact score also drops at least once while the clusters are pulled apart (the note's observation is not the grid's fault).
 Q4. Over 100 other point sets the gap to the exact score is above 0.05 in at least half.
 Q5. What soft goes to is the share of border length: with a finer grid and tau to 0 it lies within 0.02 of the length-weighted ratio, with each border weighted by how slowly the distances change across it.
054 P4 (Ollivier-Ricci in place of Forman; exact transport, walk without idleness).
 R1. Ollivier also loses to uniform as an allocation rule (P2 fails again).
 R2. It loses because the rule is a ruler: more curvature, more hops. The needed radius is 1, 3, 2 in the order cliques, grid, tree, for Forman, and Ollivier's order is no better.
 R3. A table (needed radius per curvature value, learned on half of the nodes) beats uniform by more than 50% with either curvature. So the information is there and the rule wastes it.
 R4. The control: in the decoupled condition the same table does not beat uniform.
