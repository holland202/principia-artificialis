"""Exploratory, after the registered run: how big is a nudge in a tank's level, next to what else moves that reading?   python why_tanks.py --cache FOLDER"""
import argparse

import liveness as lv
import numpy as np
import plant
from plant import DAY, PUMPS, TANKS

PAIRS = {"T1": "PU1", "T3": "PU4", "T4": "PU7", "T5": "PU8", "T7": "PU10"}  # each tank and the pump that fills it most


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--cache", default="cache")
    files = plant.fetch(ap.parse_args().cache)
    nudges = lv.secret(b"tanks", len(PUMPS), 30 * DAY, "fast")
    made = plant.run(files, 30, 1, nudges, 0.01)
    level, on, orders = made["true"][:, :7], made["on"], made["orders"]
    print("millimetres in 5 minutes, fast 1%, seed 1, 28 days\n")
    print(f"{'tank':<6}{'filled by':<11}{'one nudge':>10}{'water use':>11}{'sensor noise':>14}")
    for tank, pump in PAIRS.items():
        k, p = TANKS.index(tank), PUMPS.index(pump)
        still = np.flatnonzero((orders[1:-1] == orders[:-2]).all(1) & (orders[2:] == orders[1:-1]).all(1) & on[1:-1, p]) + 1
        still = still[still > 2 * DAY]
        rise = (level[still + 1, k] - level[still, k]) * 1000
        change = rise - (level[still, k] - level[still - 1, k]) * 1000  # against the 5 minutes before: takes the slow part out
        w = nudges[still, p] - nudges[still - 1, p]
        size = (w @ change) / (w @ w)
        rest = (change - size * w).std() / 2 ** 0.5
        print(f"{tank:<6}{pump:<11}{size:>10.2f}{rest:>11.2f}{10 * 2 ** 0.5:>14.2f}")
    sensors(files)


def with_climb_removed(orders, plain=lv.weights):
    """The registered filters, and one more kind made for tanks: the 5-minute rise, less the mean rise around it. A tank that fills climbs steadily, and
    the registered filters left that climb in."""
    out, steps = plain(orders), len(orders)
    stretch = np.concatenate([[0], np.cumsum((orders[1:] != orders[:-1]).any(1))])
    rises = np.zeros(steps, bool)
    rises[1:] = stretch[1:] == stretch[:-1]
    f = (np.eye(steps) - np.eye(steps, k=-1)) * rises[:, None]
    apart = np.abs(np.arange(steps)[:, None] - np.arange(steps)[None, :])
    for name, half in (("rise, 1h", 6), ("rise, 3h", 18)):
        near = (stretch[:, None] == stretch[None, :]) & rises[:, None] & rises[None, :] & (apart <= half)
        g = f - (near / np.maximum(near.sum(1, keepdims=True), 1)) @ f
        out[name] = g.T @ g
    return out


def sensors(files):
    """The same test with better level sensors, and with a filter made for tanks. The registered run assumed 10 mm."""
    for name, weights in (("registered filters", lv.weights), ("with the climb taken out", with_climb_removed)):
        lv.weights, kept = weights, lv.weights
        print(f"\n{name}")
        table(files)
        lv.weights = kept


def table(files):
    first, last = 16 * DAY, 44 * DAY
    print("share of 24-hour windows in which a tank level is proven live, fast 1%, seeds 101 to 103 (84 windows a cell)")
    print(f"{'sensor noise':<14}" + "".join(f"{t:>7}" for t in TANKS) + f"{'recordings pass':>18}")
    months = []
    for seed in (101, 102, 103):
        nudges = lv.secret(f"month {seed}".encode(), len(PUMPS), last, "fast")
        months.append((seed, nudges, plant.run(files, 44, seed, nudges, 0.01)))
    for noise in (0.010, 0.005, 0.002, 0.001):
        live, tape, told = np.zeros(7, int), 0, 0
        for seed, nudges, made in months:
            y = made["true"][:, :7] + np.random.default_rng([seed, 9]).normal(0, noise, (last, 7))
            rng = np.random.default_rng([seed, 10])
            test = lv.Test(DAY, "fast").fit(y, made["on"], made["orders"], nudges, range(2 * DAY, first, DAY), rng)
            for a in range(first, last, DAY):
                w = slice(a, a + DAY)
                now, old = test.judge([y[w], y[a - 7 * DAY:a - 6 * DAY]], made["on"][w], made["orders"][w], nudges[w], rng)
                live += now == "live"
                tape += int((old == "live").sum())
                told += int((old != "cannot tell").sum())
        print(f"{1000 * noise:>5.0f} mm{'':<6}" + "".join(f"{100 * v / 84:>6.0f}%" for v in live) + f"{tape:>8} of {told}")


if __name__ == "__main__":
    main()
