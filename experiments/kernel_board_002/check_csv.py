"""Post-run self-check from CSV. No import of pilot or compare.

Same author, no claim of independent review. See KERNEL-BOARD-002_RESULTS.
"""
import csv
import itertools
import random
import sys
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
BASE = ROOT / "experiments" / "kernel_board_001"
GRID = (4, 8, 12, 16, 24, 32, 48, 64)
TILES = list(itertools.product(GRID, GRID))
ORDER = {tile: i for i, tile in enumerate(TILES)}
ARMS = ("private", "coordinates", "shared")


def ensure(test, where):
    if not test:
        raise ValueError(where)


def medians(path):
    data = defaultdict(list)
    with path.open() as f:
        for r in csv.DictReader(f):
            key = r["split"], (int(r["rows"]), int(r["cols"]))
            data[key].append(int(r["ns"]))
    ensure(len(data) == 128 and all(len(v) == 9 for v in data.values()), path)
    return [{t: sorted(data[split, t])[4] for t in TILES}
            for split in ("search", "holdout")]


def distance(a, b):
    a1, a2 = divmod(ORDER[a], 8)
    b1, b2 = divmod(ORDER[b], 8)
    return abs(a1-b1) + abs(a2-b2)


def rebuild(trial, delay, arm, scores):
    history = []
    for step in range(6):
        for role in range(3):
            rand = random.Random(10000+100*trial+10*(step+1)+role)
            forbidden = history[role:3*step:3] if arm == "private" else history[:3*step]
            returned = history[:3*max(0, 1+step-delay)]
            if arm != "shared":
                returned = returned[role::3]
            options = [x for x in TILES if x not in forbidden]
            if returned and rand.random() < .8:
                best = min(returned, key=lambda x: (scores[x], x))
                near = min(distance(best, x) for x in options)
                options = [x for x in options if distance(best, x) == near]
            history.append(rand.choice(options))
    return history


def check(path):
    tables = [medians(BASE / folder / "timings.csv")
              for folder in (".", "repeat2", "repeat3", "repeat4")]
    sums = defaultdict(Counter)
    seen = set()
    with path.open(newline="") as f:
        for row in csv.DictReader(f):
            table, delay, trial = (int(row[k]) for k in ("table", "delay", "trial"))
            arm = row["arm"]
            key = table, delay, trial, arm
            ensure(key not in seen, key)
            seen.add(key)
            scores, times = tables[table-1]
            seq = rebuild(trial, delay, arm, scores)
            ensure(row["tiles_in_round_then_ABC_order"] ==
                   " ".join(f"{x}x{y}" for x, y in seq), key)
            previous = set()
            repeats = 0
            for j in range(0, 18, 3):
                batch = set(seq[j:j+3])
                repeats += len(previous & batch)
                previous.update(batch)
            u = len(previous)
            winner = min((scores[x], x) for x in previous)[1]
            cost = times[winner]
            hit = int(cost * 10 <= 11 * min(times.values()))
            names = ("U", "S", "R", "rows", "cols", "holdout_ns", "hit")
            ensure(tuple(int(row[k]) for k in names) ==
                   (u, 18-u-repeats, repeats, *winner, cost, hit), key)
            sums[table, delay, arm].update(U=u, hit=hit)
    cells = list(itertools.product(range(1, 5), (1, 3)))
    ensure(seen == set(itertools.product(range(1, 5), (1, 3), range(300, 500), ARMS)),
           "unexpected team keys")
    print("Recomputed", len(seen), "teams and", len(seen)*18, "decisions from timings and seeds")
    for col in ("U", "hit"):
        for ref in ("shared", "private"):
            diffs = [sums[t,d,"coordinates"][col] - sums[t,d,ref][col] for t,d in cells]
            print("coordinates minus", ref, col, *diffs, "higher/tied/lower",
                  sum(n>0 for n in diffs), diffs.count(0), sum(n<0 for n in diffs))


if __name__ == "__main__":
    check(Path(sys.argv[1]) if len(sys.argv) > 1 else
          ROOT / "results" / "KERNEL-BOARD-002" / "trials.csv")
