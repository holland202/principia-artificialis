"""NOTEBOOK-001, EXPLORATORY, after the registered run: the same four groups for 300 days, on 100 other worlds (key 9003). It judges nothing."""
from concurrent.futures import ProcessPoolExecutor
import numpy as np
from notebook_001 import *
def one(w): x = world((9003, 1, w), days=300); return x["curve"], x["exam"], x["lines"]
if __name__ == "__main__":
    with ProcessPoolExecutor() as ex: r = list(ex.map(one, range(100), chunksize=5))
    print("EXPLORATORY. Mean targets per searcher on its own map of the day, 100 worlds"); days = (1, 10, 30, 60, 100, 150, 200, 250, 300); print("day   " + "".join(f"{d:>8}" for d in days))
    for g in GROUPS: c = np.sum([x[0][g] for x in r], 0) / (100 * CROWD); print(f"{g}     " + "".join(f"{c[d - 1]:8.2f}" for d in days))
    e = lambda g: sum(x[1][g] for x in r); print("exam after 300 days, times the first day: " + ", ".join(f"{g} {e(g) / e('E'):.2f}" for g in "ABCD") + f", clerk {100 * e('F') / e('E'):.2f}, law {100 * e('law') / e('E'):.2f}")
    print("D > A in", sum(x[1]["D"] > x[1]["A"] for x in r), "of 100 worlds; lines per notebook on the last day", {g: round(sum(x[2][g] for x in r) / 1e4, 1) for g in GROUPS})
