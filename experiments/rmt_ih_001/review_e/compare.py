"""Made-up panels, no training, no random data of the study. Compares the scorer of #347, the scorer of #349 and a third one."""
import collections
import importlib.util
import random
import sys

import third_scorer


def load(path, name):
    spec = importlib.util.spec_from_file_location(name, path); m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m); return m


old, new = load(sys.argv[1] + "/check_e.py", "old"), load(sys.argv[2] + "/check_e.py", "new")
r = random.Random("part E review, made-up panels")
near = lambda t, w: t + r.choice((-1, 0, 0, 1)) * w * r.random()               # often close to a threshold, sometimes exactly on it


def trace(arm):
    good = r.random() < 0.93; turn = r.randrange(2, 38); rows = []; drop = near(0.5, 0.25) if r.random() < 0.4 else r.uniform(0.6, 2)
    lag = r.choice((-4, -3, -2, 0, 1, 3, 4)) if r.random() < 0.3 else r.choice((-1, 0, 1, 2)); level = 5 if arm == "repeat" else (4.995 if r.random() < 0.05 else 8)
    start = level + drop - r.random()
    for i in range(41):
        on = i >= turn; pk = min(max(turn + lag, 0), 39)
        t = [level + r.random() * 0.02 + (drop if i == pk else (0 if i > pk else min(drop, 0.9 * drop * i / max(pk, 1)))) for _ in range(4)]
        f = lambda: min(max(near(0.15, 0.1) if on and r.random() < 0.1 else 0.6 if on and arm == "repeat" else 0.05, 0), 1)
        rows.append(dict(step=20 * i, acc=r.random(), top=[max(v, 1.0) for v in t], follow=[[0.05, 0.05], [f(), f()]], content=[[0.0, 0.0], [0.0, 0.0]]))
    end = rows[-1]; c = lambda: (near(0.3, 0.1) if r.random() < 0.3 else 0.4) if arm == "repeat" else (near(0.1, 0.05) if r.random() < 0.05 else 0.0)
    end["content"] = [[0.35 if r.random() < 0.02 else 0.0, 0.0], [c(), c()]]; end["follow"] = [[0.4 if r.random() < 0.02 else 0.05, 0.05], [0.7, near(0.3, 0.1)] if arm == "repeat" else [0.03, 0.03]]
    end.update(acc=near(0.7, 0.05) if r.random() < 0.3 else 0.83, fixed_acc=(near(0.95, 0.04) if r.random() < 0.1 else 1.0) if arm == "fixed" else 0.55, gain=near(0.8, 0.2) if r.random() < 0.1 else 1.1,
               blind=dict(acc=near(0.15, 0.1) if r.random() < 0.1 else 0.05, follow=[near(0.15, 0.1) if r.random() < 0.05 else 0.06, 0.06]))
    own = near(0.7, 0.1) if r.random() < 0.3 else 0.83
    end["borrowed"] = {"layer 2": {"own": min(own, 1), "same length": min(0.9 * own if r.random() < 0.1 else near(0.9 * own, 0.02) if r.random() < 0.1 else own, 1), "other length": near(0.15, 0.1) if r.random() < 0.1 else 0.03}}
    return rows


n, differ, third, seen, floor = 2000, collections.Counter(), collections.Counter(), {k: collections.Counter() for k in (f"E{i}" for i in range(1, 9))}, 0
for _ in range(n):
    panel = {a: {s: trace(a) for s in sorted(new.SEEDS)} for a in new.ARMS}
    docs = [dict(arm=a, seed=s, rows=rows, gap=0.0) for a in panel for s, rows in panel[a].items()]
    N = {k: bool(v) for k, (v, _) in new.verdicts(new.collect(docs)).items()}
    O = {k: bool(v) for k, (v, _) in old.verdicts({a: {s: old.one(rows) for s, rows in g.items()} for a, g in panel.items()}).items()}
    T, T7 = third_scorer.score(panel), third_scorer.score(panel, donor_floor=0.7)
    for k in N:
        seen[k][N[k]] += 1; differ[k] += N[k] != O[k]; third[k] += (T[k] != O[k]) + (T7[k] != N[k])
    floor += O["E4"] and not N["E4"]
print("panels:", n); print("held / failed in the new scorer:", {k: (v[True], v[False]) for k, v in seen.items()})
print("new differs from old:", dict(differ), "| of these E4 held before and fails now:", floor)
print("third scorer differs (against old without the floor, against new with it):", dict(third))
