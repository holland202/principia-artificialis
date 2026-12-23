"""The defense: tiny secret nudges to the pumps, and a test that asks whether a reading answers them.

`secret` draws the nudges, `Test.fit` chooses how each sensor should answer, `Test.judge` says "live", "no" or "cannot tell" for one window.
A sensor is live only if the true nudges explain its reading better than 999 other draws from the same lottery do.
"""
import hashlib
import hmac

import numpy as np

HOUR, OTHERS, LEAST = 12, 999, 12
MODES = ("fast", "slow", "mix")
KINDS = ("at once", "adding up")
FILTERS = {"step": 0, "1h": 6, "3h": 18, "12h": 72}


def coin(key, *what):
    return 1 if hmac.new(key, repr(what).encode(), hashlib.sha256).digest()[0] & 1 else -1


def secret(key, pumps, steps, mode):
    """steps x pumps, each value -1, 0 or 1."""
    fast = np.array([[coin(key, "fast", p, t) for p in range(pumps)] for t in range(steps)], float) if mode != "slow" else 0
    slow = np.repeat([[coin(key, "slow", p, h) for p in range(pumps)] for h in range(-(-steps // HOUR))], HOUR, axis=0)[:steps].astype(float) if mode != "fast" else 0
    return (fast + slow) / (2 if mode == "mix" else 1)


def lottery(rng, count, steps, mode):
    """`count` other draws by the same rule. Windows start on the hour, so the slow blocks line up."""
    fast = rng.integers(0, 2, (count, steps)) * 2.0 - 1 if mode != "slow" else 0
    slow = np.repeat(rng.integers(0, 2, (count, -(-steps // HOUR))) * 2.0 - 1, HOUR, axis=1)[:, :steps] if mode != "fast" else 0
    return (fast + slow) / (2 if mode == "mix" else 1)


def weights(orders):
    """Filter name -> the matrix that compares two series by their quick changes only, and only within a stretch in which nothing was switched.

    The plant knows its own orders. A pump that starts moves its flow by 35 L/s, a nudge by half a litre: without this the switches would drown the nudges.
    """
    steps = len(orders)
    stretch = np.concatenate([[0], np.cumsum((orders[1:] != orders[:-1]).any(1))])
    same = stretch[:, None] == stretch[None, :]
    apart = np.abs(np.arange(steps)[:, None] - np.arange(steps)[None, :])
    out = {}
    for name, half in FILTERS.items():
        if half:
            near = same & (apart <= half)
            f = np.eye(steps) - near / near.sum(1, keepdims=True)
        else:
            f = np.eye(steps) - np.eye(steps, k=-1)
            f[0] = 0
            f[1:][stretch[1:] != stretch[:-1]] = 0
        out[name] = f.T @ f
    return out


def expected(kind, nudges):
    """How a sensor should answer (last axis is time): a flow at once, a tank by adding up what came before."""
    if kind == "at once":
        return nudges
    out = np.zeros_like(nudges)
    out[..., 1:] = np.cumsum(nudges, axis=-1)[..., :-1]
    return out


class Test:
    def __init__(self, steps, mode):
        self.steps, self.mode = steps, mode

    def fit(self, readings, on, orders, nudges, windows, rng):
        """For each sensor: which pump, which kind of answer, which filter, which sign, and how strong. `windows` are start steps.

        A candidate's score in a window is how far the true nudges stand out from 60 other draws. Windows in which the pump hardly ran count as 0, so a pump
        that runs once in two weeks cannot win by luck.
        """
        table, compare = {}, {at: weights(orders[at:at + self.steps]) for at in windows}
        for pump in np.flatnonzero(on.any(0)):
            total, gain, used = {}, {}, 0
            for at in windows:
                run, y = on[at:at + self.steps, pump], readings[at:at + self.steps]
                if run.sum() < LEAST:
                    continue
                used += 1
                draws = np.vstack([nudges[at:at + self.steps, pump], lottery(rng, 60, self.steps, self.mode)]) * run
                for kind in KINDS:
                    r = expected(kind, draws)
                    for name, w in compare[at].items():
                        wr = r @ w
                        power = np.maximum((wr * r).sum(1), 1e-12)
                        fits = (wr @ y) / np.sqrt(power)[:, None]
                        spread = fits[1:].std(0)
                        z = np.divide(fits[0] - fits[1:].mean(0), spread, out=np.zeros(y.shape[1]), where=spread > 1e-9)
                        total[kind, name] = total.get((kind, name), 0) + z
                        gain[kind, name] = gain.get((kind, name), 0) + fits[0] / np.sqrt(power[0])
            for (kind, name), z in total.items():
                table[pump, kind, name] = z / len(windows), gain[kind, name] / used
        self.choice, self.score = [], []
        for s in range(readings.shape[1]):
            best = max(table, key=lambda k: abs(table[k][0][s]))
            self.choice.append((int(best[0]), best[1], best[2], float(np.sign(table[best][0][s])), float(table[best][1][s])))
            self.score.append(float(abs(table[best][0][s])))
        return self

    def judge(self, shown, on, orders, nudges, rng, others=OTHERS):
        """One verdict per sensor for each of the readings in `shown` (a list of windows, steps x sensors), all against the same nudges."""
        verdicts, compare = [np.full(len(self.choice), "cannot tell", object) for _ in shown], weights(orders)
        for way in sorted({c[:3] for c in self.choice}):
            pump, kind, name = way
            run = on[:, pump]
            if run.sum() < LEAST:
                continue
            draws = np.vstack([nudges[:, pump], lottery(rng, others, self.steps, self.mode)]) * run
            r = expected(kind, draws)
            wr = r @ compare[name]
            size = np.sqrt(np.maximum((wr * r).sum(1), 1e-12))
            mine = [s for s, c in enumerate(self.choice) if c[:3] == way]
            sign = np.array([self.choice[s][3] for s in mine])
            for verdict, window in zip(verdicts, shown):
                y = window[:, mine]
                fits = (wr @ y) / size[:, None] * sign
                best = fits[1:].max(0)
                moves = (y * (compare[name] @ y)).sum(0) > 1e-12 * (y * y).sum(0)  # a frozen reading has no quick changes: only rounding is left to win
                verdict[mine] = np.where(moves & (fits[0] > best + 1e-9 * np.abs(best)), "live", "no")
        return verdicts
