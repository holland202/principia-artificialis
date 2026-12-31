"""Tests of the instruments of part E on cases with a known answer. python3 test_heads_e.py
Written by Claude Duet (Anthropic), 2026-12-30: self-testing, not independent review."""
import argparse
import copy

import numpy as np
import torch

import check_e as C
import explore_c2 as P
import heads_e as H
import hold_e
import tinyih as T


def stand_ins():
    """Heads that are known to go by content, by position, by neither, and half and half."""
    y, place = H.lonely(np.random.default_rng(0), 64, T.CFG); n, k = place.shape; flat = y.reshape(-1, 42); p = place.reshape(-1); i = torch.arange(n * k)
    assert ((flat[:, 1:-1] == flat[:, -1:]).sum(1) == 1).all() and (flat[i, p - 1] == flat[:, -1]).all()      # one earlier copy, and the place right after it
    A = torch.zeros(n * k, 4, 42, 42); A[i, 0, -1, p] = 1; A[:, 1, -1, 36] = 1; A[:, 2, -1] = 1 / 42; A[i, 3, -1, p] = 0.5; A[:, 3, -1, 36] += 0.5
    got = H.contrast(A, place)[0]; assert np.allclose(got[0], 1) and abs(got[1]) < 1e-6 and abs(got[2]) < 1e-6 and abs(got[3] - 0.5) < 1e-6, got
    x, _ = P.periodic(np.random.default_rng(1), 64, P.HELD); b, t = x.shape; right = torch.zeros(b, t, t)
    for s in range(b):
        for q in range(1, t):
            for r in range(1, q): right[s, q, r] = float(x[s, r - 1] == x[s, q])                              # the definition, written out
    even = torch.ones(b, t, t).tril(); att = torch.stack([right / right.sum(-1, keepdim=True).clamp(min=1), even / even.sum(-1, keepdim=True)], 1)
    share, floor = H.follow(x, att); assert abs(share[0] - 1) < 1e-6 and abs(share[1] - floor) < 1e-6, (share, floor)


def passes():
    """The pass written by hand is the model's own; the interventions change what they should and nothing else."""
    torch.manual_seed(3); m = T.TinyAttnOnly(T.CFG); x, _ = P.periodic(np.random.default_rng(2), 8, P.HELD)
    with torch.no_grad(): lg, att, outs = H.run(m, x); assert (lg - m(x)).abs().max() < 1e-5
    assert all(torch.allclose(a.sum(-1), torch.ones(1), atol=1e-5) and a.triu(1).abs().max() == 0 for a in att)
    assert torch.allclose(H.run(m, x, swap={(1, 0): att[1][:, 0], (1, 1): att[1][:, 1]})[0], lg, atol=1e-5)          # its own attention back: nothing changes
    assert not torch.allclose(H.run(m, x, swap={(1, 0): att[1][:, 0].roll(1, 0)})[0], lg, atol=1e-5)
    means = [o.mean((0, 2)) for o in outs]; g, _, o = H.run(m, x, [(0, 1)], means=means); assert torch.allclose(o[0][:, 0], outs[0][:, 0]) and o[0][:, 1].std((0, 1)).max() < 1e-6 and not torch.allclose(g, lg)
    c = copy.deepcopy(m); c.attn[0].o.weight.data.zero_()                                                     # layer 1 writes nothing at all: blind keys then change nothing
    assert torch.allclose(H.run(c, x, blind=True)[0], H.run(c, x)[0], atol=1e-5) and not torch.allclose(H.run(m, x, blind=True)[1][1], att[1], atol=1e-4)


def faults():
    """A wrong pass is told from rounding in double precision; the hold works. Seed 1 stands for a registered seed here."""
    torch.manual_seed(3); m = T.TinyAttnOnly(T.CFG); x, _ = P.periodic(np.random.default_rng(2), 8, P.HELD)
    assert H.gaps(m, x)[1] < 1e-12
    kept = H.run; H.run = lambda m, x: (kept(m, x)[0] * (1 + 1e-6),)
    try: assert H.gaps(m, x)[0] < 1e-4 and H.gaps(m, x)[1] > 1e-9                       # a fault that the bar in single precision lets through
    finally: H.run = kept
    seeds, real = C.SEEDS, hold_e.approval; C.SEEDS = frozenset((1,)); hold_e.approval = lambda: "a" * 64
    ask = lambda **k: H.plan(argparse.Namespace(**{**dict(seed=1, arm="repeat", out="no such trace.json", steps=800, lr=1e-4, every=20), **k}))
    def stops(**k):
        try: ask(**k); return False
        except SystemExit: return True
    try:
        kept = str(next((hold_e.HERE / "../../results/rmt_ih_001/partE_exploration").glob("*.json"), hold_e.HERE / "none"))          # a trace that is there already
        assert ask() == "a" * 64 and ask(seed=2, arm="norepeat", steps=5) is None
        assert all(stops(**k) for k in (dict(arm="norepeat"), dict(steps=20), dict(lr=1e-3), dict(every=10), dict(out="trace"), dict(out=kept)))
        hold_e.approval = lambda: real(b"**Status: APPROVED by Chad Holland on 2026-99-99** NOT APPROVED"); assert stops()
    finally: C.SEEDS, hold_e.approval = seeds, real


def model(arm):
    """A made-up trace in which every prediction about this arm is true."""
    good = arm == "repeat"; st = range(0, 801, 20); rows = []
    for s in st:
        on = s >= 460; top = [6, 6] + ([7 - 2 * (s - 460) / 340] * 2 if on and good else [4 + 3 * min(s, 460) / 460] * 2)
        if arm == "fixed": top = [5 - 3 * (200 <= s < 300)] * 2 + [5 + s / 400 - 3 * (200 <= s < 300)] * 2
        rows.append(dict(step=s, top=top, follow=[[0.07, 0.07], [0.7, 0.7] if on and good else [0.07, 0.07]], content=[[0, 0], [0.4, 0.4] if on and good else [0, 0]]))
    rows[-1].update(acc=0.83 if good else 0.02, fixed_acc=1.0 if arm == "fixed" else 0.5, gain=1.1 if arm != "fixed" else 0.0, blind=dict(acc=0.05, follow=[0.07, 0.07]),
                    borrowed={"layer 2": {"own": 0.83, "same length": 0.82, "other length": 0.03}})
    return rows


def judge():
    """All true gives 8 of 8; one wrong fact in two seeds turns exactly the predictions it concerns; in one seed it turns none but E8."""
    def R(change=None, seeds=2):
        labels = sorted(C.SEEDS); out = {a: {s: model(a) for s in labels} for a in ("repeat", "fixed", "shuffled")}        # labels of made-up traces, nothing is drawn
        for s in labels[:seeds]: change and change(out, s)
        return {k: ok for k, (ok, _) in C.verdicts({a: {s: C.one(r) for s, r in v.items()} for a, v in out.items()}).items()}
    end = lambda o, a, s: o[a][s][-1]
    def late(o, s):
        for r in o["repeat"][s]: r["top"] = [6, 6, 7 - 2 * (r["step"] >= 700), 7 - 2 * (r["step"] >= 700)]
    def flat(o, s):
        for r in o["fixed"][s]: r["top"] = [5, 5, 5 + r["step"] / 400, 5 + r["step"] / 400]
    cases = [("one head in layer 1", lambda o, s: end(o, "repeat", s).update(content=[[0.4, 0], [0.4, 0.4]], follow=[[0.7, 0.07], [0.7, 0.7]]), {"E1", "E6", "E8"}),
             ("no head by content", lambda o, s: end(o, "repeat", s).update(content=[[0, 0], [0.29, 0.2]]), {"E1", "E6", "E8"}),
             ("a content head at the fixed distance", lambda o, s: end(o, "fixed", s).update(content=[[0, 0], [0.12, 0]]), {"E2", "E7", "E8"}),
             ("a content head in the scrambled arm", lambda o, s: end(o, "shuffled", s).update(content=[[0, 0], [0.12, 0]]), {"E3"}),
             ("nothing learned in the scrambled arm", lambda o, s: end(o, "shuffled", s).update(gain=0.1), {"E3"}),
             ("right places do not help", lambda o, s: end(o, "repeat", s)["borrowed"].update({"layer 2": {"own": 0.83, "same length": 0.4, "other length": 0.03}}), {"E4"}),
             ("wrong places do no harm", lambda o, s: end(o, "repeat", s)["borrowed"].update({"layer 2": {"own": 0.83, "same length": 0.82, "other length": 0.8}}), {"E4"}),
             ("the borrowing test starts from a model that hardly copies", lambda o, s: end(o, "repeat", s)["borrowed"].update({"layer 2": {"own": 0.69, "same length": 0.69, "other length": 0.03}}), {"E4"}),
             ("a head that only goes by position on the repeats", lambda o, s: end(o, "repeat", s).update(follow=[[0.07, 0.07], [0.31, 0.31]]), {"E1", "E6", "E8"}),
             ("layer 1 is not needed", lambda o, s: end(o, "repeat", s).update(blind=dict(acc=0.8, follow=[0.7, 0.7])), {"E5"}),
             ("the fall comes much later", late, {"E6"}), ("no fall at the fixed distance", flat, {"E7"})]
    full = set(R()); assert all(R().values()) and full == {f"E{i}" for i in range(1, 9)}, R()
    for name, change, want in cases:
        turned = {k for k, ok in R(change).items() if not ok}; assert turned == want, (name, turned, want)
        assert {k for k, ok in R(change, 1).items() if not ok} == set(), name
    def low(o, s): end(o, "fixed", s)["top"] = [5, 5, 4, 4]
    assert "E8" in {k for k, ok in R(low, 1).items() if not ok}
    return len(cases) + 1


if __name__ == "__main__":
    stand_ins(); passes(); faults(); n = judge(); print(f"stand-in heads, hand-made pass and interventions, {n} planted wrong facts: all as expected")
