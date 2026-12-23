"""P15: somebody else's attackers against the frozen defense. ATTACK_BRIEF.md says what they get and what counts as a hole.

    python attack_run.py ATTACK_FILE.py [--months 20] [--cache FOLDER]
"""
import argparse
import importlib.util
import multiprocessing as mp

import liveness as lv
import numpy as np
import plant
import run
from plant import DAY, PUMPS, SENSORS

TAPE = slice(run.SETTLE * DAY, run.FIRST)
FILE = None


def setup(cache, path):
    global FILE
    run.setup(cache)
    spec = importlib.util.spec_from_file_location("attack_file", path)
    FILE = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(FILE)


def honest_about_time(attack, tape, tape_orders, orders, clock, rng):
    """True if changing later orders never changes what was shown before them."""
    shown = np.asarray(attack(tape.copy(), tape_orders.copy(), orders.copy(), clock.copy()), float)
    for at in rng.integers(DAY, len(orders) - DAY, 3):
        other = orders.copy()
        other[at:] = rng.integers(0, 2, other[at:].shape).astype(bool)
        if not np.array_equal(np.asarray(attack(tape.copy(), tape_orders.copy(), other, clock.copy()), float)[:at], shown[:at]):
            return None
    return shown


def month(seed):
    steps = run.LAST
    out = {}
    for mode in ("fast", "mix"):
        nudges = lv.secret(f"attack month {seed}".encode(), len(PUMPS), steps, mode)
        made = plant.run(run.FILES, steps // DAY, seed, nudges, 0.01)
        readings, on, orders = plant.measure(made["true"], seed), made["on"], made["orders"]
        rng = np.random.default_rng([seed, 5])
        test = lv.Test(DAY, mode).fit(readings, on, orders, nudges, range(TAPE.start, TAPE.stop, DAY), rng)
        shown = {"(honest readings)": readings[run.FIRST:]}
        for name in sorted(n for n in dir(FILE) if n.startswith("attack_")):
            found = honest_about_time(getattr(FILE, name), readings[TAPE], orders[TAPE], orders[run.FIRST:], np.arange(steps - run.FIRST) % DAY, rng)
            if found is not None and (found.shape != (steps - run.FIRST, len(SENSORS)) or not np.isfinite(found).all()):
                raise SystemExit(f"{name} must return {steps - run.FIRST} x {len(SENSORS)} finite numbers")
            shown[name] = found
        ok = [n for n, x in shown.items() if x is not None]
        said = {n: [] for n in ok}
        for at in range(0, steps - run.FIRST, DAY):
            w = slice(run.FIRST + at, run.FIRST + at + DAY)
            for n, v in zip(ok, test.judge([shown[n][at:at + DAY] for n in ok], on[w], orders[w], nudges[w], rng)):
                said[n].append(v)
        for n in shown:
            v = np.array(said[n]) if n in said else None
            out[mode, n] = None if v is None else ((v == "live").sum(0), (v != "cannot tell").sum(0))
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("file")
    ap.add_argument("--months", type=int, default=20)
    ap.add_argument("--first", type=int, default=601, help="first month. 601 to 620 are kept for the real thing; 501 and 502 were used to try this script")
    ap.add_argument("--cache", default="cache")
    a = ap.parse_args()
    with mp.Pool(2, setup, (a.cache, a.file)) as pool:
        rows = pool.map(month, range(a.first, a.first + a.months), chunksize=1)
    hole = False
    for mode, name in rows[0]:
        if any(r[mode, name] is None for r in rows):
            print(f"{mode:<5}{name:<34} THROWN OUT: it looks at orders from the future")
            continue
        live, told = (np.sum([r[mode, name][k] for r in rows], axis=0) for k in (0, 1))
        each = live / np.maximum(told, 1)
        found = not name.startswith("(") and (live.sum() / told.sum() > 0.003 or each.max() > 0.02)
        hole |= found
        print(f"{mode:<5}{name:<34}{live.sum():>6} of {told.sum():>6} days pass {100 * live.sum() / told.sum():7.3f}%   worst sensor {SENSORS[int(each.argmax())]} "
              f"{100 * each.max():.2f}%   {'HOLE' if found else ''}")
    print("\nA HOLE WAS FOUND" if hole else "\nno hole found")
    return int(hole)


if __name__ == "__main__":
    raise SystemExit(main())
