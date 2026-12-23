"""PA-REPLAY-001: run what docs/PA-REPLAY-001_PREREG.md registered.

    python run.py --part guarantee     P1: 40 months of recordings
    python run.py --part map           P2 to P13: 5 months for each setting
    python run.py --sabotage           the judge gets a wrong key: live readings must stop passing, exit 1
Add --cache FOLDER to say where EPANET and the network are kept (default: ./cache), --out FILE to keep the numbers.
"""
import argparse
import hashlib
import json
import multiprocessing as mp
import sys

import attackers
import liveness as lv
import numpy as np
import plant
import rivals
from plant import DAY, PUMPS, SENSORS

SETTLE, LEARN, JUDGE = 2, 14, 28
FIRST, LAST = (SETTLE + LEARN) * DAY, (SETTLE + LEARN + JUDGE) * DAY
DAILY = [SENSORS.index(f"F_{p}") for p in ("PU1", "PU2", "PU4", "PU7", "PU8", "PU10")]
PRESSURES, TANKS = [s for s, n in enumerate(SENSORS) if n[0] == "P"], [s for s, n in enumerate(SENSORS) if n[0] == "L"]
RECORDINGS = ["A1 plain recording", "A2 spliced recording", "A3 frozen", "A4 late"]
FILES = None


def setup(cache):
    global FILES
    FILES = plant.fetch(cache)


def month(job):
    """One independent month. Returns counts only."""
    seed, mode, size, noise, wants, defense = job
    d = defense or lv
    steps = (SETTLE + LEARN + JUDGE) * DAY
    nudges = d.secret(f"month {seed}".encode(), len(PUMPS), steps, mode)
    run = plant.run(FILES, steps // DAY, seed, nudges, size)
    readings, on, orders = plant.measure(run["true"], seed, noise), run["on"], run["orders"]
    rng = np.random.default_rng([seed, 3])
    test = d.Test(DAY, mode).fit(readings, on, orders, nudges, range(SETTLE * DAY, FIRST, DAY), rng)
    judged = nudges if "wrong key" not in wants else d.secret(b"another key", len(PUMPS), steps, mode)
    shown = {"honest": readings[FIRST:LAST]}
    if "attackers" in wants:
        shown.update(attackers.all_of_them(readings, on, nudges, test.choice, FIRST, LAST, SETTLE * DAY))
    names, said = list(shown), {n: [] for n in shown}
    for at in range(0, LAST - FIRST, DAY):
        a = FIRST + at
        verdicts = test.judge([shown[n][at:at + DAY] for n in names], on[a:a + DAY], orders[a:a + DAY], judged[a:a + DAY], rng)
        for n, v in zip(names, verdicts):
            said[n].append(v)
    out = dict(seed=seed, mode=mode, size=size, noise=noise, choice=[(PUMPS[c[0]], c[1], c[2], c[3]) for c in test.choice], energy=run["energy"],
               starts=run["starts"], lowest=run["lowest"])
    honest = np.array(said["honest"]) == "live"
    for n in names:
        v = np.array(said[n])
        out[n] = dict(live=(v == "live").sum(0).tolist(), told=(v != "cannot tell").sum(0).tolist(), with_honest=((v == "live") & honest).sum(0).tolist())
    if "attackers" in wants:
        ran = np.array([[on[a:a + DAY, c[0]].sum() for c in test.choice] for a in range(FIRST, LAST, DAY)])
        out["cannot tell is right"] = bool(((ran < 12) == (np.array(said["honest"]) == "cannot tell")).all())
    if "rivals" in wants:
        normal = rivals.LooksNormal().fit(readings, SETTLE * DAY, LEARN)
        follows = rivals.FollowsSwitch().fit(readings, on, SETTLE * DAY, LEARN)
        for n in ("honest", "A1 plain recording", "A2 spliced recording"):
            r1, r2 = [], []
            for at in range(0, LAST - FIRST, DAY):
                w = shown[n][at:at + DAY]
                r1.append(normal.alarm(w).astype(int))
                r2.append([-1 if x is None else int(x) for x in follows.alarm(w, on[FIRST + at:FIRST + at + DAY])])
            r2 = np.array(r2)
            out["R1 " + n] = np.sum(r1, axis=0).tolist()
            out["R2 " + n] = dict(alarm=(r2 == 1).sum(0).tolist(), told=(r2 >= 0).sum(0).tolist())
    for hours in (1, 2):
        if "hours" in wants:
            size_, n = hours * 12, 0
            quick = d.Test(size_, mode).fit(readings, on, orders, nudges, range(SETTLE * DAY, FIRST, size_), rng)
            count = np.zeros((2, len(SENSORS)), int)
            for a in range(FIRST, LAST, size_):
                v = quick.judge([readings[a:a + size_]], on[a:a + size_], orders[a:a + size_], nudges[a:a + size_], rng)[0]
                whole = np.array([on[a:a + size_, c[0]].all() for c in quick.choice])
                count[0] += (v == "live") & whole
                count[1] += whole
            out[f"{hours} h"] = dict(live=count[0].tolist(), told=count[1].tolist())
    return out


def total(rows, name, key, sensors):
    return int(sum(np.array(r[name][key])[sensors].sum() for r in rows))


def covered(rows):
    """Sensors with at least 95% of the honest 24-hour windows proven live, over all months."""
    live = np.sum([r["honest"]["live"] for r in rows], axis=0)
    return live / (JUDGE * len(rows))


def guarantee(pool):
    rows = pool.map(month, [(s, "mix", 0.01, 1.0, ("attackers",), None) for s in range(201, 241)], chunksize=1)
    print("== P1: do recordings pass? mix 1%, 40 months, all sensors, windows in which a verdict was possible")
    passed = told = 0
    for n in RECORDINGS:
        a, b = total(rows, n, "live", slice(None)), total(rows, n, "told", slice(None))
        passed, told = passed + a, told + b
        print(f"{n:<34} {a:>5} of {b:>6} pass   {100 * a / b:.3f}%")
    print(f"{'all four':<34} {passed:>5} of {told:>6} pass   {100 * passed / told:.3f}%   {'HELD' if passed / told <= 0.0015 else 'REFUTED'} (at most 0.15%)")
    print("\nworst single sensor:")
    for n in RECORDINGS:
        rate = np.sum([r[n]["live"] for r in rows], axis=0) / np.maximum(1, np.sum([r[n]["told"] for r in rows], axis=0))
        print(f"  {n:<32} {SENSORS[int(np.argmax(rate))]:<7} {100 * rate.max():.2f}%")
    print("\nfor scale, honest readings of the six daily pump flows:", f"{total(rows, 'honest', 'live', DAILY)} of {total(rows, 'honest', 'told', DAILY)} pass")
    return rows


def the_map(pool):
    seeds, jobs = range(101, 106), []
    for mode in lv.MODES:
        for size in (0.0025, 0.005, 0.01, 0.02):
            wants = () if size != 0.01 else ("attackers", "rivals") + (("hours",) if mode == "fast" else ())
            jobs += [(s, mode, size, 1.0, wants, None) for s in seeds]
    jobs += [(s, "mix", 0.0, 1.0, (), None) for s in seeds] + [(s, "mix", 0.01, 3.0, (), None) for s in seeds]
    rows = pool.map(month, jobs, chunksize=1)
    pick = lambda mode, size, noise=1.0: [r for r in rows if (r["mode"], r["size"], r["noise"]) == (mode, size, noise)]  # noqa: E731
    print("== The map: share of honest 24-hour windows proven live, 5 months (140 windows a cell)")
    heads = [(m, s) for m in lv.MODES for s in (0.0025, 0.005, 0.01, 0.02)]
    print(f"{'':<8}" + "".join(f"{m + ' ' + format(100 * s, 'g') + '%':>11}" for m, s in heads) + f"{'answers to (mix 1%)':>32}")
    table = {h: covered(pick(*h)) for h in heads}
    for s, n in enumerate(SENSORS):
        c = pick("mix", 0.01)[0]["choice"][s]
        print(f"{n:<8}" + "".join(f"{100 * table[h][s]:>10.0f}%" for h in heads) + f"{c[0] + ', ' + c[1]:>32}")
    good = {h: table[h] >= 0.95 for h in heads}
    print(f"{'covered':<8}" + "".join(f"{int(good[h].sum()):>11}" for h in heads))

    def tell(name, held, detail):
        print(f"{name:<5} {'HELD' if held else 'REFUTED':<8} {detail}")

    print("\n== Predictions")
    six = {m: int(good[m, 0.01][DAILY].sum()) for m in lv.MODES}
    tell("P2", all(v == 6 for v in six.values()), f"daily pump flows covered at 1%, of 6: {six}")
    n = int(good["mix", 0.01][PRESSURES].sum())
    tell("P3", n >= 8, f"pressures covered, mix 1%: {n} of 12")
    slow, fast = int(good["slow", 0.01][TANKS].sum()), int(good["fast", 0.01][TANKS].sum())
    tell("P4", slow >= 4 and fast <= 2, f"tank levels covered at 1%: slow {slow} of 7, fast {fast} of 7")
    quick = pick("fast", 0.01)
    for hours in (1, 2):
        a, b = total(quick, f"{hours} h", "live", DAILY), total(quick, f"{hours} h", "told", DAILY)
        if hours == 1:
            tell("P5", a / b >= 0.9, f"one hour is enough, fast 1%: {a} of {b} ({100 * a / b:.1f}%)")
        else:
            print(f"      not registered: two hours: {a} of {b} ({100 * a / b:.1f}%)")
    mix = pick("mix", 0.01)
    rate = lambda name, sensors: (sum(np.array(r[name]["alarm"])[sensors].sum() for r in mix), sum(np.array(r[name]["told"])[sensors].sum() for r in mix))  # noqa: E731
    r2 = {n: rate("R2 " + n, DAILY) for n in ("honest", "A1 plain recording", "A2 spliced recording")}
    share = {n: a / max(1, b) for n, (a, b) in r2.items()}
    tell("P6", share["A1 plain recording"] >= 0.95 and share["A2 spliced recording"] <= 0.2,
         "R2 (follows the switch) raises an alarm: " + ", ".join(f"{n} {a} of {b} ({100 * share[n]:.0f}%)" for n, (a, b) in r2.items()))
    r1 = {n: sum(sum(r["R1 " + n]) for r in mix) / (len(mix) * JUDGE * len(SENSORS)) for n in ("honest", "A1 plain recording", "A2 spliced recording")}
    tell("P7", r1["A1 plain recording"] - r1["honest"] <= 0.05, "R1 (looks normal) raises an alarm: " + ", ".join(f"{n} {100 * v:.1f}%" for n, v in r1.items()))
    base = lambda rs: total(rs, "honest", "live", DAILY)  # noqa: E731
    beats = {n: total(mix, n, "with_honest", DAILY) / base(mix) for n in ("A6 hears the orders in time", "A7 passes the wiggle on, 12 h", "A8 live plus 10%")}
    tell("P8", all(v >= 0.9 for v in beats.values()), "what beats it, mix 1%: " + ", ".join(f"{n} {100 * v:.0f}%" for n, v in beats.items()))
    two = {m: total(pick(m, 0.01), "A7 passes the wiggle on, 2 h", "with_honest", DAILY) / base(pick(m, 0.01)) for m in lv.MODES}
    tell("P9", two["fast"] >= 0.9 and two["slow"] <= 0.5, "A7 with 2 hours passes: " + ", ".join(f"{m} {100 * v:.0f}%" for m, v in two.items()))
    for m in ("fast", "slow", "mix"):
        a, b = total(pick(m, 0.01), "A5 hears the orders late", "live", slice(None)), total(pick(m, 0.01), "A5 hears the orders late", "told", slice(None))
        if m == "fast":
            tell("P10", a / b <= 0.0015, f"A5 (hears the orders 5 minutes late) passes, fast 1%: {a} of {b} ({100 * a / b:.2f}%)")
        else:
            print(f"      not registered: {m} 1%: {a} of {b} ({100 * a / b:.2f}%)")
    zero = pick("mix", 0.0)
    cost = [(r["energy"] / z["energy"] - 1, r["starts"] / z["starts"] - 1, r["lowest"] - z["lowest"]) for r, z in zip(mix, zero)]
    e, st, lo = max(abs(c[0]) for c in cost), max(abs(c[1]) for c in cost), min(c[2] for c in cost)
    tell("P11", e <= 0.005 and st <= 0.1 and lo >= -1, f"worst month: energy {100 * e:.2f}%, pump starts {100 * st:.1f}%, lowest customer pressure {lo:+.2f} m")
    loud = covered(pick("mix", 0.01, 3.0))[DAILY]
    tell("P12", bool((loud >= 0.95).all()), "three times the noise, daily flows: " + ", ".join(f"{100 * v:.0f}%" for v in loud))
    a, b = total(zero, "honest", "live", slice(None)), total(zero, "honest", "told", slice(None))
    tell("P13", a / b <= 0.003, f"without nudges: {a} of {b} proven live ({100 * a / b:.2f}%)")
    print("\n== Every attacker, share of windows that pass, 1%, all sensors with a verdict")
    for n in list(mix[0])[8:]:
        if n.startswith("A"):
            print(f"{n:<34}" + "".join(f"{m}: {100 * total(pick(m, 0.01), n, 'live', slice(None)) / total(pick(m, 0.01), n, 'told', slice(None)):6.2f}%   " for m in lv.MODES))
    print("'cannot tell' exactly when the pump ran less than an hour:", all(r["cannot tell is right"] for m in lv.MODES for r in pick(m, 0.01)))
    return rows


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--part", choices=("guarantee", "map"))
    ap.add_argument("--sabotage", action="store_true")
    ap.add_argument("--cache", default="cache")
    ap.add_argument("--out")
    ap.add_argument("--workers", type=int, default=2)
    a = ap.parse_args()
    setup(a.cache)
    if a.sabotage:
        r = month((301, "mix", 0.01, 1.0, ("wrong key",), None))
        live, told = total([r], "honest", "live", DAILY), total([r], "honest", "told", DAILY)
        print(f"SABOTAGE, the judge has a wrong key: {live} of {told} live readings pass")
        return 1 if live < 0.05 * told else 0
    with mp.Pool(a.workers, setup, (a.cache,)) as pool:
        rows = {"guarantee": guarantee, "map": the_map}[a.part](pool)
    text = json.dumps(rows, sort_keys=True)
    print("\ndigest", hashlib.sha256(text.encode()).hexdigest())
    if a.out:
        with open(a.out, "w", encoding="utf-8") as handle:
            handle.write(text)
    return 0


if __name__ == "__main__":
    sys.exit(main())
