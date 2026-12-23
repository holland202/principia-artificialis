"""P14: each broken copy of liveness.py must change a registered outcome in one month (seed 301); an unchanged copy must not."""
import argparse
import multiprocessing as mp
import os
import types

import numpy as np
import run

HERE = os.path.dirname(os.path.abspath(__file__))
BREAKS = [
    ("only 9 other draws, not 999", "OTHERS, LEAST = 12, 999, 12", "OTHERS, LEAST = 12, 9, 12"),
    ("better than half of the others is enough", "best = fits[1:].max(0)", "best = np.median(fits[1:], axis=0)"),
    ("the sign of the answer is ignored", "sign = np.array([self.choice[s][3] for s in mine])", "sign = np.ones(len(mine))"),
    ("the other draws are empty", "draws = np.vstack([nudges[:, pump], lottery(rng, others, self.steps, self.mode)]) * run",
     "draws = np.vstack([nudges[:, pump], 0 * lottery(rng, others, self.steps, self.mode)]) * run"),
    ("the judge looks at the nudge of 5 minutes ago", "draws = np.vstack([nudges[:, pump], lottery(rng, others",
     "draws = np.vstack([np.roll(nudges[:, pump], 1), lottery(rng, others"),
    ("switches are not taken out", "same = stretch[:, None] == stretch[None, :]", "same = np.ones((steps, steps), bool); stretch = 0 * stretch"),
    ("the secret repeats every week", 'return 1 if hmac.new(key, repr(what).encode()', 'what = (*what[:2], what[2] % (2016 if what[0] == "fast" else 168))\n    return 1 if hmac.new(key, repr(what).encode()'),
    ("a tie counts as live", "fits[0] > best + 1e-9 * np.abs(best)", "fits[0] >= best"),
    ("a pump that hardly ran is judged anyway", "            if run.sum() < LEAST:\n                continue\n            draws", "            draws"),
    ("every sensor is tied to the first pump", "best = max(table, key=lambda k: abs(table[k][0][s]))", "best = max((k for k in table if k[0] == 0), key=lambda k: abs(table[k][0][s]))"),
    ("a flow is taken to add up like a tank", '    if kind == "at once":\n        return nudges\n', ""),
    ("the slow coin is always heads", 'coin(key, "slow", p, h)', "1"),
    ("a frozen reading may win by rounding", "moves & (fits[0]", "(fits[0]"),
]
# Said openly rather than dropped. Before the repair this one let readings pass that never move.
SURVIVES = {"a tie counts as live": "over 24 hours two different secrets never tie, and a reading that does not move can no longer win"}


def load(source):
    module = types.ModuleType("broken")
    exec(compile(source, "liveness", "exec"), module.__dict__)
    return module


def frozen_wins(module):
    """How often a reading that never moves is called live when it has one rival draw instead of 999. If rounding can win at all, it wins about half of these
    868 on any machine. In a normal month it wins once or not at all, so whether that showed depended on the processor.
    """
    rng, steps, test = np.random.default_rng(302), run.DAY, module.Test(run.DAY, "mix")
    test.choice = [(s % 11, module.KINDS[s % 2], list(module.FILTERS)[s % 4], 1.0 if s % 3 else -1.0, 1.0) for s in range(len(run.SENSORS))]
    on, orders, wins = np.ones((steps, 11), bool), np.ones((steps, 12), bool), 0
    for day in range(28):
        frozen = np.tile(rng.uniform(1, 100, len(run.SENSORS)), (steps, 1))
        nudges = module.secret(f"frozen {day}".encode(), 11, steps, "mix")
        wins += int((test.judge([frozen], on, orders, nudges, rng, others=1)[0] == "live").sum())
    return wins


def outcomes(source):
    """What is wrong in one month with nudges and one without, as a list of reasons."""
    module, wrong = load(source), []
    try:
        a = run.month((301, "mix", 0.01, 1.0, ("attackers",), module))
        z = run.month((301, "mix", 0.0, 1.0, (), module))
        frozen = frozen_wins(module)
    except Exception as problem:  # noqa: BLE001  a crash is named as one
        return ["crash: " + repr(problem)[:70]]
    share = lambda r, n, key="live", of="told", sensors=slice(None): np.array(r[n][key])[sensors].sum() / max(1, np.array(r[n][of])[sensors].sum())  # noqa: E731
    if share(a, "honest", sensors=run.DAILY) < 0.95:
        wrong.append(f"live flows pass only {100 * share(a, 'honest', sensors=run.DAILY):.0f}%")
    suction = [run.SENSORS.index(n) for n in ("P_J302", "P_J307")]  # these answer with a minus: more speed, less pressure before the pump
    if share(a, "honest", sensors=suction) < 0.9:
        wrong.append(f"live suction pressures pass only {100 * share(a, 'honest', sensors=suction):.0f}%")
    if frozen or share(a, "A3 frozen") > 0:
        wrong.append(f"a frozen reading passes ({frozen} of 868 against one other draw)")
    for n in run.RECORDINGS + ["A5 hears the orders late"]:
        if share(a, n) > 0.01:
            wrong.append(f"{n} passes {100 * share(a, n):.1f}%")
    if share(a, "A6 hears the orders in time", "with_honest", sensors=run.DAILY) < 0.8:
        wrong.append("A6 loses")
    if share(z, "honest") > 0.01:
        wrong.append(f"without nudges {100 * share(z, 'honest'):.1f}% pass")
    if not a["cannot tell is right"]:
        wrong.append("cannot tell is wrong")
    return wrong


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--cache", default="cache")
    a = ap.parse_args()
    run.setup(a.cache)
    with open(os.path.join(HERE, "liveness.py"), encoding="utf-8") as handle:
        source = handle.read()
    copies = [source]
    for name, old, new in BREAKS:
        if source.count(old) != 1:
            raise SystemExit(f"{name}: its text stands {source.count(old)} times, not once")
        copies.append(source.replace(old, new))
    with mp.Pool(2, run.setup, (a.cache,)) as pool:
        found = pool.map(outcomes, copies, chunksize=1)
    print(f"{'unchanged copy':<46} {'left alone' if not found[0] else 'WRONGLY CAUGHT: ' + '; '.join(found[0])}")
    for (name, _, _), wrong in zip(BREAKS, found[1:]):
        print(f"{name:<46} {'caught: ' + '; '.join(wrong)[:120] if wrong else 'SURVIVED' + (', as expected: ' + SURVIVES[name] if name in SURVIVES else '')}")
    survived = {name for (name, _, _), w in zip(BREAKS, found[1:]) if not w}
    print(f"\n{len(BREAKS) - len(survived)} of {len(BREAKS)} broken copies caught, {len(survived & set(SURVIVES))} survive for a known reason")
    return int(survived != set(SURVIVES) or bool(found[0]))


if __name__ == "__main__":
    raise SystemExit(main())
