# Enumerator feasibility: prediction (written before any run, 2026-11-28)
Grammar G as in design v0.2. Node sizes: x and each constant -5..5 = 1; square, cube, abs = 1 + child;
+, -, * = 1 + left + right; floor-div by c (c in -5..5, c != 0), mod by c (2..7), min/max with c (-5..5) = 2 + child;
threshold split "if x < c then a else b" (c in -5..5) = 2 + a + b, at most one split per program.
Distinct rule = distinct output vector on x in [-50, 50] (101 points), outputs capped at |y| <= 1e9.
Method: bottom-up enumeration with observational-equivalence pruning, 128-bit row hashes.
Predictions:
P1 distinct rules up to size 9: between 1e5 and 1e8 (central guess ~5e6).
P2 enumeration to size 9 finishes in under 60 min on this sandbox CPU and under 8 GB RAM. If not, the size reached in 60 min is the feasible cap.
P3 B2 per-episode time (k=6 observations, scan of all distinct rules): under 1 s, well inside the 10 s limit.
Kill: if P2 fails, design v0.2's size cap of 9 must be lowered before the freeze.
