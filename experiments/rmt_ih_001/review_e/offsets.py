"""What does a head that goes by position alone score on the held-out repeats? Stand-in heads, no model."""
import sys
sys.path.insert(0, sys.argv[1])
import numpy as np, torch
import explore_c2 as P, heads_e as H
x, _ = P.periodic(np.random.default_rng(1), 256, P.HELD); b, t = x.shape; best = []
for d in range(1, 40):
    a = torch.zeros(1, 1, t, t); q = torch.arange(t); a[0, 0, q, (q - d).clamp(min=0)] = 1
    best.append((H.follow(x, a.expand(b, 1, t, t))[0][0], d))
print("training lengths", P.SEEN, "held out", P.HELD); print("best heads that always look d places back (share, d):", [(round(s, 3), d) for s, d in sorted(best, reverse=True)[:6]], "| bar 0.30")
