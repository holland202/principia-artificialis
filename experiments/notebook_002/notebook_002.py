"""NOTEBOOK-002: what happens to an evolved group when its world changes? Registration: docs/NOTEBOOK-002_PREREG.md, commit 96171be.

python notebook_002.py               the registered run, writes results/notebook_002/, exit 0 only for the recorded outcome
python notebook_002.py --selftest    checks of the parts on other worlds. It prints no result of any group
python notebook_002.py --sabotage    the lottery is taken away. P2 must be REFUTED, exit 1, nothing is written
"""
import hashlib, json, sys
from concurrent.futures import ProcessPoolExecutor
from fractions import Fraction
from pathlib import Path
import numpy as np
from changing import *
from notebook_001 import CROWD, EXAM, PASS, blind, clerk, diary, exam, parents, sign_test, weights      # the real parts of NOTEBOOK-001

REG = "96171be"; B = int(REG, 16); WORLDS, DAYS, AFTER, BEST = 200, 100, 30, 10
RECORDED = ({"P1": "REFUTED", "P2": "HELD", "P3": "HELD", "P4": "HELD", "P5": "REFUTED", "P6": "HELD"}, "c7eb9ee8838938512c559916e5d94ed7b6433c863645c39c62dcc9db051d7f5a")      # the run of 2027-01-02, pinned afterwards
OUT = Path(__file__).resolve().parents[2] / "results" / "notebook_002"
OLD, ALL = ("A", "L", "C"), ("A", "L", "C", "N")

def half(r, score):
    """The 10 best of the day, ties by lot, and 10 drawn by lot from the other 90."""
    order = np.argsort(-(score + r.random(len(score))), kind="stable"); rest = order[BEST:]
    return np.concatenate([order[:BEST], rest[np.argsort(r.random(len(rest)), kind="stable")[:PASS - BEST]]])
def choose(g, r, score, sabotage): return half(r, score) if g == "L" and not sabotage else parents(r, "score", score)
def young(r):
    """100 notebooks of three random lines."""
    x = np.zeros((CROWD, 2 * SIGNS), np.int64)
    for c in r.integers(0, 2 * SIGNS, (3, CROWD)): x[np.arange(CROWD), c] += 1
    return x
def day(notes, maps):
    kind, hit, lot = maps; at = look(weights(notes), kind, lot); seen, found = np.take_along_axis(kind, at, 1), np.take_along_axis(hit, at, 1); return seen, found, found.sum(1)
def night(g, r, notes, seen, found, score, sabotage):
    p = np.repeat(choose(g, r, score, sabotage), CROWD // PASS); return (diary if g == "C" else blind)(r, notes[p], seen[p], found[p])

def one(key, sabotage=False, days=DAYS, after=AFTER):
    ws = worlds_of(rng(*key, 0), bool(key[1])); v, chance, pair = ws["old"]; notes = {g: young(rng(*key, 1)) for g in OLD}; own = {g: rng(*key, 10 + i) for i, g in enumerate(OLD)}; maps = rng(*key, 2)
    first, curve = {}, {g: [] for g in OLD}; none = np.zeros(SIGNS, np.int16)
    for d in range(days):
        m = draw(maps, CROWD, chance, pair)
        for g in OLD:
            seen, found, score = day(notes[g], m); curve[g].append(int(score.sum())); first.setdefault(g, score.tolist()); notes[g] = night(g, own[g], notes[g], seen, found, score, sabotage)
    test = draw(rng(*key, 3), EXAM, chance, pair); res = {"law": v.tolist(), "pair": list(pair), "same_start": all(first[g] == first["A"] for g in OLD), "curve": curve, "lines": {g: int(notes[g].sum()) for g in OLD},
           "old": {**{g: exam(weights(notes[g]), *test) for g in OLD}, "law": exam(v, *test), "none": exam(none, *test)}, "sample": {g: weights(notes[g])[0].tolist() for g in OLD}}
    for i, f in enumerate(FUTURES):
        s = 100 * (i + 1); w, ch, pr = ws[f]; maps, test = rng(*key, s), draw(rng(*key, s + 1), EXAM, ch, pr); now = {**notes, "N": young(rng(*key, s + 2))}; own = {g: rng(*key, s + 10 + j) for j, g in enumerate(ALL)}
        out = {"law": w.tolist(), "morning": {g: exam(weights(now[g]), *test) for g in ALL}, "curve": {g: [] for g in ALL}}
        for d in range(after):
            m = draw(maps, CROWD, ch, pr)
            for g in ALL:
                seen, found, score = day(now[g], m); out["curve"][g].append(int(score.sum()))
                if g == "N" and d == 0: f_notes = clerk(seen, found)
                if d < after - 1: now[g] = night(g, own[g], now[g], seen, found, score, sabotage)
        out["end"] = {**{g: exam(weights(now[g]), *test) for g in ALL}, "F": exam(f_notes, *test), "law": exam(w, *test), "old_law": exam(v, *test), "none": exam(none, *test)}
        out["lines"] = {g: int(now[g].sum()) for g in ALL}; out["sample"] = {g: weights(now[g])[0].tolist() for g in ALL}; res[f] = out
    return res

def sums(ws, flat):
    t = lambda f, x=ws: sum(f(w) for w in x); n = lambda f: sum(bool(f(w)) for w in ws); s = {"worlds": len(ws), "flat_worlds": len(flat), "same_start": all(w["same_start"] for w in ws + flat)}
    for g in OLD + ("law", "none"): s["old_" + g] = t(lambda w: w["old"][g])
    for f in FUTURES:
        for g in ALL: s[f"{f}_morning_{g}"] = t(lambda w: w[f]["morning"][g])
        for g in ALL + ("F", "law", "old_law", "none"): s[f"{f}_{g}"] = t(lambda w: w[f]["end"][g])
    for g in ALL: s["flat_" + g] = t(lambda w: w["turn"]["end"][g], flat)
    for name, f in (("old", lambda w: w["old"]), ("turn", lambda w: w["turn"]["end"])):
        for g in ("L",) if name == "old" else ("L", "N", "C"): s[f"{name}_A>{g}"], s[f"{name}_A<{g}"] = n(lambda w: f(w)["A"] > f(w)[g]), n(lambda w: f(w)["A"] < f(w)[g])
    return s
def judge(s):
    """Whole numbers only. Gates first: if one fails, nothing is judged."""
    a = s["flat_A"]; gates = {"G1": s["same_start"] is True and s["worlds"] == s["flat_worlds"] == WORLDS, "G2": a > 0 and all(100 * abs(s["flat_" + g] - a) <= 4 * a for g in "LCN"), "G3": s["turn_law"] >= 3 * s["turn_none"] > 0, "G4": 0 < 2 * s["turn_old_law"] <= s["turn_law"]}
    p = {"P1": 95 * s["split_morning_A"] < 100 * s["split_morning_L"] < 105 * s["split_morning_A"], "P2": s["old_A>L"] >= 150, "P3": s["turn_A"] > s["turn_L"], "P4": s["turn_A>N"] >= 120, "P5": s["turn_A>C"] >= 150, "P6": 100 * s["turn_F"] >= max(s["turn_" + g] for g in ALL)}
    ok = all(gates.values()); return gates, {k: ("HELD" if x else "REFUTED") if ok else "NOT JUDGED" for k, x in p.items()}

def report(s, gates, out):
    per = lambda k, n=1: s[k] * n / (s["worlds"] * EXAM * CROWD); c = lambda k, n=1: f"{per(k, n):9.3f}" if k in s else f"{'-':>9}"
    L = ["Targets found per exam map, over all worlds with a law", "                          old maps   split: morning  day 130   turn: morning  day 130"]
    for g, name in (("A", "A  chosen"), ("L", "L  half by lot"), ("C", "C  chosen, diary"), ("N", "N  newcomers")): L.append(f"  {name:22}{c('old_' + g)}{c('split_morning_' + g):>17}{c('split_' + g)}{c('turn_morning_' + g):>16}{c('turn_' + g)}")
    for g, name in (("F", "F  the clerk, one day"), ("law", "the law of that world"), ("old_law", "the old law"), ("none", "no notebook")): L.append(f"  {name:22}{c('old_' + g, CROWD)}{'-':>17}{c('split_' + g, CROWD)}{'-':>16}{c('turn_' + g, CROWD)}")
    L += ["Worlds without a law, day 130: " + ", ".join(f"{g} {s['flat_' + g]}" for g in ALL), f"P1: L/A on the first morning of the split {s['split_morning_L'] / s['split_morning_A']:.4f}", f"P3: L/A on day 130 of the turn {s['turn_L'] / s['turn_A']:.4f}"]
    for p, k, g in (("P2", "old", "L"), ("P4", "turn", "N"), ("P5", "turn", "C")): x, y = s[f"{k}_A>{g}"], s[f"{k}_A<{g}"]; L.append(f"{p}: {k}, A > {g} in {x} and A < {g} in {y} of {s['worlds']} worlds, sign test p = {float(sign_test(x, y)):.3g}")
    L += ["P6: 100F against the best group on day 130 of the turn {:.4f}".format(100 * s["turn_F"] / max(s["turn_" + g] for g in ALL)), "Gates: " + ", ".join(f"{k} {'PASS' if x else 'FAIL'}" for k, x in gates.items())]
    return L + [f"{k} {x}" for k, x in out.items()] + [f"VERDICT {sum(x == 'HELD' for x in out.values())} of {len(out)} as registered"]

def selftest():
    bad = []; ck = lambda name, ok: (print(("ok   " if ok else "FAIL ") + name), None if ok else bad.append(name)); K = (9006, 1, 5)
    for w in range(40):
        ws = worlds_of(rng(9006, w)); v, t, pr = ws["old"][0], ws["turn"][0], ws["old"][2]; d = np.flatnonzero(v != t)
        if not (sorted(v[d].tolist()) == [-1, 1] and (t[d] == -v[d]).all() and v[list(pr)].tolist() == [1, 1] == t[list(pr)].tolist() and pr[0] != pr[1] and (v == ws["split"][0]).all() and ws["split"][2] is None and ws["turn"][2] == pr): break
    else: w = None
    ck("the turn swaps one good and one bad sign and leaves the pair, the split only parts the pair", w is None)
    v, chance, pr = worlds_of(rng(9006, 1))["old"]; kind, hit, _ = draw(rng(9006, 2), 400, chance, pr); b = BITS[kind]; others = [s for s in range(SIGNS) if s != pr[1]]
    ck("the pair always comes together, every other sign by itself", (b[..., pr[0]] == b[..., pr[1]]).all() and max(abs((b[..., i] == b[..., j]).mean() - 0.5) for i in others for j in others if i < j) < 0.01 and abs(b.mean() - 0.5) < 0.01)
    k2, _, _ = draw(rng(9006, 2), 400, chance, None); ck("without the pair the two come separately", abs((BITS[k2][..., pr[0]] == BITS[k2][..., pr[1]]).mean() - 0.5) < 0.01)
    for f in ("old",) + FUTURES: lw, ch, q = worlds_of(rng(9006, 1))[f]; kd, ht, _ = draw(rng(9006, 2), 400, ch, q); lev = BITS[kd] @ lw; ck(f"targets follow the law of the world: {f}", all(abs(ht[lev == x].mean() - BASE * 2.0 ** x) < 0.02 for x in range(-3, 4)))
    st = young(rng(9006, 6)); se, fo, so = day(st, draw(rng(9006, 7), CROWD, chance, pr))
    for g in ALL: r1, r2 = rng(9006, 8), rng(9006, 8); par = np.repeat(choose(g, r1, so, False), CROWD // PASS); ck(f"{g} changes its notebooks {'from the diary' if g == 'C' else 'blindly'}", (night(g, r2, st, se, fo, so, False) == (diary if g == "C" else blind)(r1, st[par], se[par], fo[par])).all())
    sc = np.arange(100); h = [half(rng(9006, 3, i), sc) for i in range(4000)]; cnt = np.bincount(np.concatenate(h), minlength=100) / 4000
    ck("half by lot: 20 different notebooks, the 10 best always, the other 90 equally often", all(len(set(x.tolist())) == PASS for x in h) and (cnt[90:] == 1).all() and abs(cnt[:90] - 1 / 9).max() < 0.03)
    ck("only L has the lottery, and sabotage takes it away", set(choose("L", rng(9006, 4), sc, True).tolist()) == set(choose("A", rng(9006, 4), sc, False).tolist()) == set(choose("C", rng(9006, 4), sc, False).tolist()) == set(choose("N", rng(9006, 4), sc, False).tolist()) == set(range(80, 100)) != set(choose("L", rng(9006, 4), sc, False).tolist()))
    y = young(rng(9006, 5)); ck("newcomers have three lines", (y.sum(1) == 3).all() and (y >= 0).all() and len({tuple(x) for x in y.tolist()}) > 90)
    x, z = one(K, days=4, after=3), one(K, days=4, after=3); ck("the same world twice gives the same numbers", x == z and x["same_start"]); ck("sabotage changes L and nobody else", (lambda q: q["curve"]["L"] != x["curve"]["L"] and q["curve"]["A"] == x["curve"]["A"] and q["turn"]["curve"]["N"] == x["turn"]["curve"]["N"])(one(K, True, 4, 3)))
    q = one(K, days=2, after=1); ck("no night after the last day", all(q[f]["morning"][g] == q[f]["end"][g] for f in FUTURES for g in ALL)); ck("there is a night after day 100", any(x["turn"]["sample"][g] != q["turn"]["sample"][g] for g in OLD) and q["lines"]["C"] > 300)
    ck("one day more, one night more", one(K, days=2, after=2)["turn"]["morning"] == q["turn"]["morning"] and one(K, days=2, after=2)["turn"]["end"]["C"] != q["turn"]["end"]["C"])
    ws = worlds_of(rng(*K, 0)); E = {"old": draw(rng(*K, 3), EXAM, *ws["old"][1:]), "split": draw(rng(*K, 101), EXAM, *ws["split"][1:]), "turn": draw(rng(*K, 201), EXAM, *ws["turn"][1:])}
    ck("every exam is held in its own world", x["old"]["law"] == exam(ws["old"][0], *E["old"]) and all(x[f]["end"]["law"] == exam(ws[f][0], *E[f]) and x[f]["end"]["old_law"] == exam(ws["old"][0], *E[f]) for f in FUTURES))
    D = {"old": draw(rng(*K, 2), CROWD, *ws["old"][1:]), "split": draw(rng(*K, 100), CROWD, *ws["split"][1:]), "turn": draw(rng(*K, 200), CROWD, *ws["turn"][1:])}
    ck("every day is lived in its own world", x["curve"]["A"][0] == int(day(young(rng(*K, 1)), D["old"])[2].sum()) and all(x[f]["curve"]["N"][0] == int(day(young(rng(*K, s)), D[f])[2].sum()) for f, s in (("split", 102), ("turn", 202))))
    ck("the clerk reads the newcomers' first day", all(x[f]["end"]["F"] == exam(clerk(*day(young(rng(*K, s)), D[f])[:2]), *E[f]) for f, s in (("split", 102), ("turn", 202)))); ck("exam maps are not maps of the days", not any((e == d).all() for e in E["turn"][0] for d in D["turn"][0]))
    e = 1000000; good = {"worlds": WORLDS, "flat_worlds": WORLDS, "same_start": True, "flat_A": 100 * e, "flat_L": 104 * e, "flat_C": 96 * e, "flat_N": 100 * e, "turn_law": 6 * e, "turn_none": 2 * e, "turn_old_law": 3 * e, "split_morning_A": 100 * e, "split_morning_L": 95 * e + 1, "old_A>L": 150, "turn_A": 2 * e, "turn_L": 2 * e - 1, "turn_C": e, "turn_N": e, "turn_A>N": 120, "turn_A>C": 150, "turn_F": e // 50}
    ck("on every bound all six hold", list(judge(good)[1].values()) == ["HELD"] * 6); ck("the far end of P1 still holds", judge({**good, "split_morning_L": 105 * e - 1})[1]["P1"] == "HELD")
    for p, ch in {"P1": [{"split_morning_L": 95 * e}, {"split_morning_L": 105 * e}], "P2": [{"old_A>L": 149}], "P3": [{"turn_L": 2 * e}], "P4": [{"turn_A>N": 119}], "P5": [{"turn_A>C": 149}], "P6": [{"turn_F": e // 50 - 1}, {"turn_C": 2 * e + 1}, {"turn_N": 2 * e + 1}]}.items():
        for c in ch: o = judge({**good, **c})[1]; ck(f"{p} falls one step outside: {c}", o[p] == "REFUTED" and all(v == "HELD" for k, v in o.items() if k != p))
    for c in ({"same_start": False}, {"worlds": 199}, {"flat_worlds": 199}, {"flat_L": 104 * e + 1}, {"flat_C": 96 * e - 1}, {"flat_N": 104 * e + 1}, {"flat_A": 0, "flat_L": 0, "flat_C": 0, "flat_N": 0}, {"turn_law": 6 * e - 1, "turn_old_law": 1}, {"turn_none": 0}, {"turn_old_law": 3 * e + 1}, {"turn_old_law": 0}): ck(f"a gate closes: {c}", set(judge({**good, **c})[1].values()) == {"NOT JUDGED"})
    m = lambda a, l, c, n: {"end": {"A": a, "L": l, "C": c, "N": n, "F": 7, "law": 9, "old_law": 8, "none": 1}, "morning": {"A": a + 20, "L": l + 20, "C": c + 20, "N": n + 20}}
    fake = [{"same_start": True, "old": {"A": 5, "L": o, "C": 6, "law": 9, "none": 1}, "split": m(1, 2, 3, 4), "turn": m(5, 6, c, n)} for o, c, n in ((4, 4, 6), (5, 5, 4), (6, 4, 4))]; g = sums(fake, fake[:1])
    ck("the sums count what they say", (g["worlds"], g["flat_worlds"], g["old_A>L"], g["old_A<L"], g["turn_A>C"], g["turn_A<C"], g["turn_A>N"], g["turn_A<N"], g["turn_A>L"], g["turn_A<L"]) == (3, 1, 1, 1, 2, 0, 2, 1, 0, 3) and (g["old_L"], g["split_morning_L"], g["split_C"], g["turn_L"], g["turn_F"], g["turn_old_law"], g["flat_N"]) == (15, 66, 9, 18, 21, 24, 6))
    print(f"{'FAIL' if bad else 'PASS'} selftest, {len(bad)} failed"); return bool(bad)

def main(a):
    if "--selftest" in a: return selftest()
    sab = "--sabotage" in a
    with ProcessPoolExecutor() as ex: ws, flat = (list(ex.map(one, [(B, real, w) for w in range(WORLDS)], [sab] * WORLDS, chunksize=5)) for real in (1, 0))
    s = sums(ws, flat); gates, out = judge(s); L = report(s, gates, out); digest = hashlib.sha256(json.dumps([s, gates, out], sort_keys=True).encode()).hexdigest(); print("\n".join(L + ["DIGEST " + digest]))
    if not sab: OUT.mkdir(parents=True, exist_ok=True); (OUT / "worlds.json").write_text(json.dumps({"registration": REG, "sums": s, "gates": gates, "outcomes": out, "digest": digest, "worlds": ws}, separators=(",", ":"))); (OUT / "run.txt").write_text("\n".join(L + ["DIGEST " + digest]) + "\n")
    return int(not all(gates.values()) or (out["P2"] == "REFUTED" if sab else (out, digest) != RECORDED))
if __name__ == "__main__": sys.exit(main(sys.argv[1:]))
