"""Gemini's two worlds of 2026-12-31 (reply to for-gemini-5), built from its text, and the two faults they are meant to show.

    python gemini_worlds.py ENGINE_FOLDER PATH/skn_ref_pure.py at_vectors_endpoint.json at_vectors_world.json
Constructed inputs only, no study seed.
"""
import copy, json, math, sys
from multiprocessing import Pool
from unittest.mock import patch
sys.path.insert(0, sys.argv[1])
import run_dev as rd, skn_primary as sp, test_gemini_at as g
from skn_tapes import Tape
src = open(sys.argv[2]).read()
ARMS, ONES = ("A0", "A1", "A2", "A3", "A4", "A5"), (1 << 20) - 1


def load(text):
    m = type(sys)("ref"); sys.modules["ref"] = m; exec(compile(text, "skn_ref_pure.py", "exec"), m.__dict__); return m


grid = lambda v: [[v] * 16 for _ in range(200)]


def world1():
    """All 20 tables: 0.80 for a window of seven zeros, 0.20 otherwise. Slot 0 sits on state 0, everybody else on state 11...1. Slots 8 and 9 are replaced 18 times."""
    return Tape("gemini 1", [[0.80] + [0.20] * 127 for _ in range(20)], {}, grid(0.99), grid(0.0), grid(0.5), {t: [8, 9] for t in range(20, 200, 10)}, grid(ONES),
                [0] + [ONES] * 15, grid(5), master=1)


def world2():
    """Gemini asks for f(x) = 0.50 without bit 0 and 0.70 with it. Seven tables see bit 0, the other 13 can't, so this is as close as its tables allow. Slot 0 gets one false reading of 0.95 at step 21."""
    tables = []
    for l in range(20):
        seen = [j for j in range(7) if (l + j) % 20 == 0]
        tables.append([0.70 if seen and u >> seen[0] & 1 else 0.50 for u in range(128)])
    glitch, unif, flips = grid(0.99), grid(0.5), grid(5)
    glitch[20][0], unif[20][0], flips[20][0] = 0.01, 0.95, 0
    return Tape("gemini 2", tables, {}, glitch, grid(0.0), unif, {t: [8, 9] for t in range(20, 200, 10)}, grid(0), [0] * 16, flips, master=1)


def as_ref(m, tape):
    rows = lambda v: {t: tuple(v[t - 1]) for t in range(1, 201)}
    return m.Tape(0, tape.master, {l: tuple(r) for l, r in enumerate(tape.phi0)}, {}, rows(tape.u_glitch), rows(tape.z_gauss), rows(tape.u_unif), {t: tuple(v) for t, v in tape.victims.items()},
                  rows(tape.fallback), rows(tape.flips), tuple(tape.init_states))


class Falsy(g.Base):
    """`if a.x` where `if a.x is not None` was meant: an agent on state 0 is left out."""
    def endpoint_values(self):
        out = super().endpoint_values()
        return {i: v for i, v in out.items() if self.agents[i].x}
    def step(self):
        super().step(); self.sizes = getattr(self, "sizes", []) + [max(1, sum(bool(a.x) for a in self.agents))]
    def f_bar(self):
        self.alive()
        return math.fsum(s / n for s, n in zip(self.step_sums[20:], self.sizes[20:])) / 180


class FalsyEndOnly(g.Base):
    """The same fault, in the final mean only. The step sums stay right."""
    def step(self):
        super().step(); self.means = getattr(self, "means", []); v = [self.land.value(a.x) for a in self.agents if a.x]; self.means.append((math.fsum(v), max(1, len(v))))
    def f_bar(self):
        self.alive(); rows = self.means[20:]
        return math.fsum(s for s, _ in rows) / 2880 if all(n == 16 for _, n in rows) else math.fsum(s / n for s, n in rows) / 180


class Shortcut(g.Base):
    """An agent that has just measured counts with its reading and not with the true value."""
    def step(self):
        super().step(); self.means = getattr(self, "means", [])
        self.means.append(math.fsum(a.f_hat if not a.pending and a.t_meas == self.t else self.land.value(a.x) for a in self.agents))
    def f_bar(self):
        self.alive(); return math.fsum(self.means[20:]) / 2880


def impulse(job):
    """check_weights.py's world number k for one engine class."""
    name, k, arm = job
    one, zero, moves = [1.0] * 128, [0.0] * 128, {}
    if k > 1: moves[k] = one
    if k < 200: moves[k + 1] = zero
    v = {t: sorted({(t // 10 * 3) % 16, (t // 10 * 3 + 7) % 16}) for t in range(20, 200, 10)}
    tape = Tape("weights", [list(one if k == 1 else zero) for _ in range(20)], {t: (list(range(20)), [list(q) for _ in range(20)]) for t, q in moves.items()}, grid(0.99), grid(0.0), grid(0.5), v, grid(500), [1000 + s for s in range(16)], grid(3), master=1)
    return FAULTS[name](tape, arm, g.CFG).run().f_bar() != (1 / 180 if k > 20 else 0.0)


FAULTS = {"if a.x, everywhere": Falsy, "if a.x, final mean only": FalsyEndOnly, "a fresh reading in place of the true value": Shortcut}


def main():
    ref = load(src); wrong = 0
    one, two = world1(), world2()
    land1, land2 = sp.Landscape(one, g.CFG), sp.Landscape(two, g.CFG)
    print("world 1: f(0) =", land1.value(0), " f(one bit set) =", sorted({land1.value(1 << b) for b in range(20)}), " f(11...1) =", land1.value(ONES), " f(one bit cleared) =", sorted({land1.value(ONES ^ 1 << b) for b in range(20)}))
    print("world 2: f(0) =", land2.value(0), " f(1) =", land2.value(1), " tables that see bit 0:", sum((l + j) % 20 == 0 for l in range(20) for j in range(7)), "of 20")
    for tag, tape in (("world 1", one), ("world 2", two)):
        good = {a: g.Base(tape, a, g.CFG).run().f_bar() for a in ARMS}
        other = {a: ref.run(as_ref(ref, tape), k)[1]["mean_fitness"] for k, a in enumerate(ARMS)}
        same = good == other; wrong += not same
        print(f"{tag}: both engines give the same mean in all six arms: {same}.", " ".join(f"{a} {v!r}" for a, v in good.items()))
        for name, cls in FAULTS.items():
            bad = {a: cls(tape, a, g.CFG).run().f_bar() for a in ARMS}
            print(f"   {name}: wrong in {sum(bad[a] != good[a] for a in ARMS)} of 6 arms, A3 off by {bad['A3'] - good['A3']:+.10f}")
    docs = {"X9": json.load(open(sys.argv[3])), "X10": json.load(open(sys.argv[4]))}
    for name, cls in FAULTS.items():
        with Pool() as pool: hit = sum(pool.map(impulse, [(name, k, a) for a in ARMS for k in range(1, 201)], chunksize=25))
        print(f"{name}: " + ", ".join(f"{d} {sum(bool(b) for b in g.run_all(doc, cls).values())} of {len(doc['vectors'])}" for d, doc in docs.items()) + f", weight worlds {hit} of 1200")
        for tag, tape in (("world 1", one), ("world 2", two)):
            with patch.object(rd, "make_tape", lambda seed, cfg: tape), patch.object(sp, "Engine", cls):
                rows = [rd.one((0, a, None)) for a in ARMS]
            seen = sum(not r["audit_ok"] for r in rows); print(f"   the checker inside every run (version 7), {tag}: rejected {seen} of 6 rows")
    return wrong


if __name__ == "__main__":
    sys.exit(main())
