"""Upper limit of the 'repeats' score for ANY head that never looks at the tokens: for every query position it may pick the best place. Stand-ins only."""
import sys
sys.path.insert(0, sys.argv[1])
import numpy as np, torch
import explore_c2 as P
for label in (1, 2, 3):
    x, _ = P.periodic(np.random.default_rng(label), 4096, P.HELD); b, t = x.shape
    same = x[:, :, None] == x[:, None, :]; after = torch.zeros(b, t, t, dtype=torch.bool); after[:, :, 1:] = same[:, :, :-1]
    i = torch.arange(t); after &= i[None, None, :] < i[None, :, None]; ask = after.any(-1); ask[:, 0] = False
    hits = (after & ask[:, :, None]).sum(0).max(-1).values
    print(f"sample {label}: at most {float(hits.sum() / ask.sum()):.3f}")
