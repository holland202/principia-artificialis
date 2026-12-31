"""Part E candidate scorer. Rules: REGISTRATION_E.md with AMENDMENT_E1.md (proposed, not approved). Modes: REVIEW_E.md."""
import argparse
import hashlib
import json
import math
import sys
from pathlib import Path

import numpy as np

CONTENT, FOLLOW = 0.3, 0.5        # what a head needs to count as an induction head (REGISTRATION_E.md, amendment item 2)
RECORDED = {}                      # empty until the registered run has been made


def fall(x):
    """Largest fall below the running maximum, and the index of the maximum it fell from."""
    x = np.asarray(x, float); f = np.maximum.accumulate(x) - x; j = int(f.argmax())
    return float(f[j]), int(x[: j + 1].argmax())


def one(rows):
    """What the predictions need of one model. Heads are numbered 0, 1 (layer 1) and 2, 3 (layer 2)."""
    end = rows[-1]; st = [r["step"] for r in rows]; flat = lambda r, k: list(r[k][0]) + list(r[k][1])
    content, follow = flat(end, "content"), flat(end, "follow"); top = np.array([r["top"] for r in rows]); F = np.array([flat(r, "follow") for r in rows])
    heads = [k for k in range(4) if content[k] >= CONTENT and follow[k] >= FOLLOW]; near = []
    for k in heads:
        size, i = fall(top[:, k]); on = next(j for j in range(len(st)) if F[j, k] >= 0.15)
        near.append(size >= 0.5 and abs(st[i] - st[on]) <= 60)
    return dict(content=content, follow=follow, heads=heads, near=near, acc=end["acc"], fixed=end["fixed_acc"], gain=end["gain"], blind=end["blind"], borrowed=end["borrowed"]["layer 2"],
                fall=fall(top.mean(1))[0], last=float(top[-1, 2:].mean()))


ARMS = ("repeat", "fixed", "shuffled")
SEEDS = frozenset(range(27, 33))
DEV = frozenset((901, 902))
SETTINGS = dict(steps=800, lr=1e-4, every=20)
SOURCES = ("heads_e.py", "dip_d.py", "explore_c2.py", "tinyih.py", "../rmt_037/rmt037.py")
TINY = 1e-6                        # a share worked out in single precision may come out a hair above 1


def sources():
    """SHA-256 of every program that makes or measures a model of part E."""
    here = Path(__file__).resolve().parent
    return {name: hashlib.sha256((here / name).read_bytes()).hexdigest() for name in SOURCES}


def require(condition, message):
    if not condition:
        raise ValueError(message)


def number(x, low=-math.inf, high=math.inf):
    require(type(x) in (float, int) and math.isfinite(x) and low <= x <= high,
            "out-of-range or nonnumeric measurement")


def vector(x, size, low=0, high=1 + TINY):
    require(type(x) is list and len(x) == size, "wrong vector shape")
    for v in x:
        number(v, low, high)


def validate(d, exploration):
    number(d["gap"], 0, 1e-4)
    if not exploration:
        number(d["gap64"], 0, 1e-9)
        made = d["made"]
        require({k: made[k] for k in SETTINGS} == SETTINGS, "trained with other settings than the registered ones")
        require(made["sources"] == sources(), "made with other programs than the ones in this folder")
    rows = d["rows"]
    require(type(rows) is list and len(rows) == 41, "expected 41 checkpoints")
    for i, r in enumerate(rows):
        require(type(r["step"]) is int and r["step"] == 20*i, "checkpoint order")
        number(r["acc"], 0, 1)
        vector(r["top"], 4, 1, 128)
        for field in ("follow", "content"):
            # Earlier exploration logs have only the final content probe.
            if exploration and field == "content" and i < 40 and field not in r:
                continue
            m = r[field]
            require(type(m) is list and len(m) == 2, "expected two layers")
            for layer in m:
                vector(layer, 2, -1 - TINY if field == "content" else 0)
    end = rows[-1]
    number(end["gain"])
    number(end["fixed_acc"], 0, 1)
    number(end["blind"]["acc"], 0, 1)
    vector(end["blind"]["follow"], 2)
    for key in ("own", "same length", "other length"):
        number(end["borrowed"]["layer 2"][key], 0, 1)


def collect(docs, exploration=False):
    seeds = DEV if exploration else SEEDS
    R = {arm: {} for arm in ARMS}
    traces, plans = set(), set()
    for d in docs:
        a, s = d["arm"], d["seed"]
        require(a in R and type(s) is int and s in seeds, "unexpected arm or seed")
        require(s not in R[a], "duplicate arm and seed")
        validate(d, exploration)
        trace = json.dumps(d["rows"], sort_keys=True)
        require(trace not in traces, "the same trace under two labels")
        traces.add(trace)
        if not exploration:
            plans.add(d["made"]["plan"])
        R[a][s] = one(d["rows"])
    require(len(plans) <= 1, "traces made under different versions of the plan")
    require(all(set(group) == seeds for group in R.values()), "incomplete panel")
    return R


def verdicts(R):
    require(set(R) == set(ARMS) and all(set(g) == SEEDS and
            all(type(s) is int for s in g) for g in R.values()), "invalid verdict panel")
    need = 5
    rep, fix, shu = (list(R[a].values()) for a in ("repeat", "fixed", "shuffled")); n = lambda xs: sum(bool(x) for x in xs)
    c = dict(
        E1=n(r["acc"] >= 0.7 and r["heads"] and min(r["heads"]) >= 2 for r in rep),
        E2=n(r["fixed"] >= 0.95 and max(r["content"]) < 0.1 for r in fix),
        E3=n(r["gain"] >= 0.8 and max(r["content"]) < 0.1 for r in shu),
        E4=n(r["acc"] >= 0.7 and r["borrowed"]["own"] >= 0.7 and r["borrowed"]["same length"] >= 0.9 * r["borrowed"]["own"] and r["borrowed"]["other length"] <= 0.15 for r in rep),
        E5=n(r["acc"] >= 0.7 and r["blind"]["acc"] <= 0.15 and max(r["blind"]["follow"]) <= 0.15 for r in rep),
        E6=n(r["heads"] and all(r["near"]) for r in rep),
        E7=n(r["fall"] >= 0.5 and max(r["content"]) < 0.1 and r["fixed"] >= 0.95 for r in fix))
    out = {k: (v >= need, f"{v} of 6") for k, v in c.items()}
    a, b = max(r["last"] for r in rep), min(r["last"] for r in fix)
    out["E8"] = (a < b, f"largest with copying by content {a:.2f}, smallest with a fixed distance {b:.2f}")
    return out


def unique(pairs):
    obj = dict(pairs)
    require(len(obj) == len(pairs), "duplicate JSON key")
    return obj


def read(path):
    with open(path, encoding="utf8") as stream:
        return json.load(stream, object_pairs_hook=unique)


def main(argv=None):
    parser = argparse.ArgumentParser()
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--exploration", action="store_true")
    mode.add_argument("--sabotage", action="store_true")
    mode.add_argument("--first", action="store_true", help="the one first score, while no outcome is recorded")
    parser.add_argument("files", nargs="+")
    args = parser.parse_args(argv)
    try:
        R = collect(map(read, args.files), args.exploration)
    except (ValueError, KeyError, IndexError, TypeError, OSError, OverflowError, RecursionError) as exc:
        print("INVALID", exc, file=sys.stderr)
        return 2
    if args.exploration:
        print("EXPLORATION ONLY — no registered verdicts")
        for a in ARMS:
            for seed, row in sorted(R[a].items()):
                print(a, seed, json.dumps(row, default=bool, sort_keys=True))
        return 0
    if args.sabotage:
        R["repeat"], R["fixed"], R["shuffled"] = R["fixed"], R["repeat"], R["repeat"]
        survivors = [k for k, (ok, _) in verdicts(R).items() if ok]
        if survivors:
            print("CONTROL FAILED", survivors, file=sys.stderr)
            return 3
        print("SABOTAGE DETECTED — all eight failed", file=sys.stderr)
        return 1
    if bool(RECORDED) == args.first:
        print("NOTHING RECORDED: use --first once, then write the verdicts into RECORDED" if args.first is False else "ALREADY RECORDED: score again without --first", file=sys.stderr)
        return 4
    V = verdicts(R)
    print("REPLAY" if RECORDED else "FIRST SCORE — unpinned")
    for k, (ok, why) in V.items():
        print(f"{k}: {'HELD' if ok else 'FAILED'} ({why})")
    actual = {k: bool(ok) for k, (ok, _) in V.items()}
    return int(bool(RECORDED) and actual != RECORDED)


if __name__ == "__main__":
    sys.exit(main())
