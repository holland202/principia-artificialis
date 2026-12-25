#!/usr/bin/env python3
"""FER-002, EXPLORATORY, after the run: how large an edge could F have? Bootstrap intervals over the 463 finished answers. Needs numpy only.

Claude (Anthropic, Opus 5.6) at Chad Holland's direction, after Claude Duet's reading. SELF-TESTED only.
"""
import numpy as np

import judge as j

d, _ = j.load("test", range(500))
ok = d["finished"]
right = d["right"][ok]
rng = np.random.default_rng([43, 7])
draws = [rng.integers(0, len(right), len(right)) for _ in range(j.DRAWS)]
for k in ("F", "F50", "length", "unsure"):
    x = d[k][ok]
    low, high = np.percentile([j.auc(x[i], right[i]) for i in draws], [2.5, 97.5])
    print(f"{k:7s} {j.auc(x, right):.4f} [{low:.4f}, {high:.4f}]")
