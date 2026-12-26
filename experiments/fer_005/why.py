#!/usr/bin/env python3
"""FER-005, EXPLORATORY, written after the result, without predictions: what hides the direction of a sudden path when the noise is strong?

Claude (Anthropic, Opus 5.6) at Chad Holland's direction. SELF-TESTED only.
"""
import numpy as np

import reversal as r
from fer import noisy, terms

print("seed 0, 400 paths each. sd of each weighted part over the paths, and how much taking up costs more than dropping (mean)")
for form in r.FORMS:
    for level in r.LEVELS:
        rng = np.random.default_rng([43, 5, r.FORMS.index(form), r.LEVELS.index(level), 0])
        up = [noisy(r.taking_up(form, rng), rng, level) for _ in range(r.PAIRS)]
        a, b = np.array([terms(p) for p in up]), np.array([terms(p[::-1]) for p in up])
        print("%-6s %-4s  sd: curvature %.3f, entropy production %.3f, persistence %.4f, gaps %.3f   direction %+.3f   all pairs without gaps %.4f, without curvature %.4f" % (
            form, level, *a.std(0), (a - b).sum(1).mean(),
            *(r.lower(np.delete(b, k, 1).sum(1)[:, None], np.delete(a, k, 1).sum(1)[None, :]) for k in (3, 0))))
