"""NOTEBOOK-001: is it evolution, or only collecting? Registration: docs/NOTEBOOK-001_PREREG.md, commit b69003f.

python notebook_001.py               the registered run, writes results/notebook_001/, exit 0 only for the recorded outcome
python notebook_001.py --selftest    checks of the parts on other worlds. It prints no result of any group
python notebook_001.py --sabotage    A and C draw by lot too. P1 and P5 must be REFUTED, exit 1, nothing is written
"""
import hashlib, json, sys
from concurrent.futures import ProcessPoolExecutor
from fractions import Fraction
from math import comb
from pathlib import Path
import numpy as np
from world import *

REG = "b69003f"; B = int(REG, 16); WORLDS, DAYS, CROWD, PASS, EXAM = 200, 100, 100, 20, 20
RECORDED = ({"P1": "HELD", "P2": "HELD", "P3": "REFUTED", "P4": "HELD", "P5": "HELD", "P6": "HELD", "P7": "HELD"}, "d6c42e1b194cc5c9089b7e698ff992220431a9183c66601d7c8262ef96e9e051")      # the run of 2027-01-01, pinned afterwards
OUT = Path(__file__).resolve().parents[2] / "results" / "notebook_001"
GROUPS = {"A": ("score", "blind"), "B": ("lot", "blind"), "C": ("score", "diary"), "D": ("lot", "diary")}

def weights(lines): return (lines[:, :SIGNS] - lines[:, SIGNS:]).astype(np.int16)      # columns 0-11 are plus lines, 12-23 minus lines
def strike(lines, which):
    """Takes line number which (counted over the whole notebook) out of each notebook. An empty notebook stays empty."""
    some = lines.sum(1) > 0; col = (np.cumsum(lines, 1) <= which[:, None]).sum(1); out = lines.copy(); out[np.flatnonzero(some), col[some]] -= 1; return out
def add(lines, col, where): out = lines.copy(); i = np.flatnonzero(where); out[i, col[i]] += 1; return out

def blind(r, lines, *_):
    what, col, u = r.integers(0, 3, len(lines)), r.integers(0, 2 * SIGNS, len(lines)), r.random(len(lines))     # 0 add, 1 strike, 2 replace
    gone = strike(lines, np.floor(u * lines.sum(1)).astype(np.int64)); return add(np.where((what > 0)[:, None], gone, lines), col, what != 1)
def diary(r, lines, seen, found):
    """seen: the kinds of the 40 places the last owner looked at, found: where the targets were."""
    sign = r.integers(0, SIGNS, len(lines)); has = ((seen >> sign[:, None]) & 1).astype(bool)
    n1, h1, h = has.sum(1), (has & found).sum(1), found.sum(1); n0, h0 = LOOKS - n1, h - h1; more = h1 * n0 - h0 * n1
    return add(lines, np.where(more > 0, sign, sign + SIGNS), (n1 > 0) & (n0 > 0) & (more != 0))

def parents(r, how, score):
    lots = r.random(len(score)); return np.argsort(-(score + lots) if how == "score" else lots, kind="stable")[:PASS]
def clerk(seen, found):
    has = BITS[seen.ravel()].astype(bool); f = found.ravel(); n1, h1 = has.sum(0), (has & f[:, None]).sum(0); n0, h0 = f.size - n1, f.sum() - h1
    if min(n1.min(), h1.min(), n0.min(), h0.min()) == 0: raise ValueError("the clerk has nothing to compare")
    return np.log2(h1 / n1) - np.log2(h0 / n0)
def exam(w, kind, hit, lot):
    """Targets that these notebooks find on all exam maps together."""
    w = np.atleast_2d(w); total = 0
    for k, h, l in zip(kind, hit, lot):
        s = w @ BITS[k].T + l * (1.0 if w.dtype.kind == "i" else 1e-9); total += int(h[np.argpartition(-s, LOOKS - 1, axis=1)[:, :LOOKS]].sum())
    return total

def world(key, sabotage=False, days=DAYS):
    real = key[1]; v, chance = law(rng(*key, 0), bool(real)); r = rng(*key, 1); start = np.zeros((CROWD, 2 * SIGNS), np.int64)
    for c in r.integers(0, 2 * SIGNS, (3, CROWD)): start[np.arange(CROWD), c] += 1
    notes = {g: start for g in GROUPS}; own = {g: rng(*key, 10 + i) for i, g in enumerate(GROUPS)}; day_maps = rng(*key, 2); curve = {g: [] for g in GROUPS}; first = {}
    for day in range(days):
        kind, hit, lot = maps(day_maps, CROWD, chance)
        for g, (how, change) in GROUPS.items():
            at = look(weights(notes[g]), kind, lot); seen, found = np.take_along_axis(kind, at, 1), np.take_along_axis(hit, at, 1); score = found.sum(1); curve[g].append(int(score.sum()))
            if day == 0: first[g] = score.tolist(); day_one = (seen, found)
            if day < days - 1:
                p = np.repeat(parents(own[g], "lot" if sabotage else how, score), CROWD // PASS); notes[g] = (blind if change == "blind" else diary)(own[g], notes[g][p], seen[p], found[p])
    test = maps(rng(*key, 3), EXAM, chance); right = np.concatenate([v > 0, v < 0])
    return {"law": v.tolist(), "same_start": all(first[g] == first["A"] for g in GROUPS), "exam": {**{g: exam(weights(n), *test) for g, n in notes.items()}, "E": exam(weights(start), *test),
            "F": exam(clerk(*day_one), *test), "law": exam(v, *test), "none": exam(np.zeros(SIGNS, np.int16), *test)},
            "right": {g: int(n[:, right].sum()) for g, n in notes.items()}, "lines": {g: int(n.sum()) for g, n in notes.items()}, "curve": curve, "sample": {g: n[0].tolist() for g, n in {"E": start, **notes}.items()}}

def sums(ws, flat):
    t = lambda g, x=ws: sum(w["exam"][g] for w in x); n = lambda f: sum(bool(f(w["exam"])) for w in ws)
    return {"worlds": len(ws), "flat_worlds": len(flat), "same_start": all(w["same_start"] for w in ws + flat), **{k: t(k) for k in ("A", "B", "C", "D", "E", "F", "law", "none")}, **{"flat_" + k: t(k, flat) for k in "ABCDE"},
            "A>B": n(lambda e: e["A"] > e["B"]), "A<B": n(lambda e: e["A"] < e["B"]), "A>=2B": n(lambda e: e["A"] >= 2 * e["B"]), "B>=2E": n(lambda e: e["B"] >= 2 * e["E"]), "D>=2E": n(lambda e: e["D"] >= 2 * e["E"]),
            "C>D": n(lambda e: e["C"] > e["D"]), "C<D": n(lambda e: e["C"] < e["D"]), "right_A": sum(w["right"]["A"] for w in ws)}
def judge(s):
    """Whole numbers only. Gates first: if one fails, nothing is judged."""
    gates = {"G1": s["same_start"] is True and s["worlds"] == s["flat_worlds"] == WORLDS, "G2": all(100 * abs(s["flat_" + x] - s["flat_" + y]) <= 4 * s["flat_" + y] and s["flat_" + y] > 0 for x, y in ("AB", "CD")), "G3": s["law"] >= 3 * s["none"] > 0}
    p = {"P1": s["A>B"] >= 190 and s["A>=2B"] >= 100, "P2": 85 * s["E"] <= 100 * s["B"] <= 115 * s["E"], "P3": 1 <= s["B>=2E"] <= 20, "P4": s["D>=2E"] >= 100,
         "P5": s["C>D"] >= 150 and 10 * s["C"] >= 11 * s["D"], "P6": 100 * s["F"] >= s["A"], "P7": 2 * s["right_A"] >= 3 * 6 * CROWD * s["worlds"]}
    ok = all(gates.values()); return gates, {k: ("HELD" if x else "REFUTED") if ok else "NOT JUDGED" for k, x in p.items()}
def sign_test(win, lose):
    n, k = win + lose, max(win, lose); return min(Fraction(1), 2 * Fraction(sum(comb(n, i) for i in range(k, n + 1)), 2 ** n)) if n else Fraction(1)

def report(s, gates, out):
    per = lambda g, n=1: s[g] * n / (s["worlds"] * EXAM * CROWD); L = ["Targets found per exam map, over all worlds with a law:"]
    for g, name in (("none", "no notebook"), ("E", "E  first day"), ("B", "B  lot, blind"), ("A", "A  chosen, blind"), ("D", "D  lot, diary"), ("C", "C  chosen, diary"), ("F", "F  the clerk, one day"), ("law", "the law itself")):
        x = per(g, CROWD if g in ("none", "F", "law") else 1); L.append(f"  {name:24}{x:7.3f}   {x / per('E'):5.2f} times the first day")
    L += [f"Worlds without a law: A {s['flat_A']}, B {s['flat_B']}, C {s['flat_C']}, D {s['flat_D']}, E {s['flat_E']}", f"A > B in {s['A>B']} of {s['worlds']} worlds, A >= 2B in {s['A>=2B']}, sign test p = {float(sign_test(s['A>B'], s['A<B'])):.3g}",
          f"C > D in {s['C>D']} of {s['worlds']} worlds, C/D over all {s['C'] / s['D']:.4f}, sign test p = {float(sign_test(s['C>D'], s['C<D'])):.3g}", f"B/E over all {s['B'] / s['E']:.4f}, B >= 2E in {s['B>=2E']} worlds", f"D/E over all {s['D'] / s['E']:.4f}, D >= 2E in {s['D>=2E']} worlds",
          f"100F/A over all {100 * s['F'] / s['A']:.4f}", f"right lines per working sign in A on the last day {s['right_A'] / (6 * CROWD * s['worlds']):.3f}", "Gates: " + ", ".join(f"{k} {'PASS' if x else 'FAIL'}" for k, x in gates.items())]
    L += [f"{k} {x}" for k, x in out.items()] + [f"VERDICT {sum(x == 'HELD' for x in out.values())} of {len(out)} as registered"]; return L

def selftest():
    bad = []; ck = lambda name, ok: (print(("ok   " if ok else "FAIL ") + name), None if ok else bad.append(name))
    r = rng(9002, 0); v, chance = law(rng(9002, 1)); kind, hit, lot = maps(r, 30, chance); w = r.integers(-3, 4, (30, SIGNS)).astype(np.int16); at = look(w, kind, lot)
    slow = [sorted(range(PLACES), key=lambda p: -(sum(int(w[i, s]) for s in range(SIGNS) if kind[i, p] >> s & 1) + lot[i, p]))[:LOOKS] for i in range(5)]; ck("looking picks the 40 highest sums, ties by lot", all(set(slow[i]) == set(at[i].tolist()) for i in range(5)))
    ck("the exam counts the same targets as looking", exam(w[:1], kind, hit, lot) == int(np.take_along_axis(hit, look(np.repeat(w[:1], 30, 0), kind, lot), 1).sum()))
    one = np.zeros((1, 24), np.int64); one[0, [2, 5, 17]] = [2, 1, 3]; gone = [tuple(strike(one, np.array([k]))[0]) for k in range(6)]; ck("each line of a notebook can be struck, in proportion", [gone.count(tuple(one[0] - np.eye(24, dtype=np.int64)[c])) for c in (2, 5, 17)] == [2, 1, 3])
    ck("an empty notebook stays empty when a line is struck", strike(one * 0, np.array([0])).sum() == 0)
    many = np.repeat(one, 30000, 0); d = (blind(rng(9002, 2), many) - many).sum(1); ck("a blind change adds, strikes or replaces, a third each", all(abs((d == x).mean() - 1 / 3) < 0.02 for x in (1, -1, 0)) and abs(d).max() == 1)
    seen, found = np.take_along_axis(kind, at, 1), np.take_along_axis(hit, at, 1); base = np.zeros((30, 24), np.int64); got = diary(rng(9002, 3), base, seen, found); sg = rng(9002, 3).integers(0, SIGNS, 30); okd = True
    for i in range(30):
        a = [bool(found[i, j]) for j in range(LOOKS) if seen[i, j] >> sg[i] & 1]; b = [bool(found[i, j]) for j in range(LOOKS) if not seen[i, j] >> sg[i] & 1]; want = [0] * 24
        if a and b and Fraction(sum(a), len(a)) != Fraction(sum(b), len(b)): want[int(sg[i]) + (0 if Fraction(sum(a), len(a)) > Fraction(sum(b), len(b)) else 12)] = 1
        okd &= got[i].tolist() == want
    ck("the diary change writes the sign of the recounted difference", okd)
    sc = np.arange(100); pa = parents(rng(9002, 4), "score", sc); ck("choosing takes the 20 best", set(pa.tolist()) == set(range(80, 100))); ck("the lot never looks at the scores", (parents(rng(9002, 5), "lot", sc) == parents(rng(9002, 5), "lot", sc[::-1])).all())
    ck("the lot draws everybody equally often", abs(np.bincount(np.concatenate([parents(rng(9002, 6, i), "lot", sc) for i in range(5000)]), minlength=100) / 5000 - 0.2).max() < 0.03)
    c = clerk(seen, found); n1 = [int(((seen >> s) & 1).sum()) for s in range(SIGNS)]; h1 = [int((((seen >> s) & 1).astype(bool) & found).sum()) for s in range(SIGNS)]; ck("the clerk's weights are the recounted ratios", all(abs(c[s] - np.log2((h1[s] / n1[s]) / ((int(found.sum()) - h1[s]) / (seen.size - n1[s])))) < 1e-12 for s in range(SIGNS)))
    x, y = world((9002, 1, 7), days=4), world((9002, 1, 7), days=4); ck("the same world twice gives the same numbers", x == y and x["same_start"]); ck("with sabotage other notebooks are passed on", world((9002, 1, 7), True, 4)["curve"] != x["curve"])
    days, test = maps(rng(9002, 1, 7, 2), 20, chance)[0], maps(rng(9002, 1, 7, 3), 20, chance)[0]; ck("exam maps are not maps of the days", not any((t == d).all() for t in test for d in days))
    def law_on(w, stream): v, c = law(rng(9002, 1, w, 0)); return exam(v, *maps(rng(9002, 1, w, stream), EXAM, c))
    used = [world((9002, 1, w), days=1)["exam"]["law"] for w in (7, 8, 9)]; ck("the program holds its exam on the exam maps", used == [law_on(w, 3) for w in (7, 8, 9)] != [law_on(w, 2) for w in (7, 8, 9)])
    e = 1000000; good = {"worlds": WORLDS, "flat_worlds": WORLDS, "same_start": True, "A": 2 * e, "B": e, "C": 11 * e, "D": 10 * e, "E": e, "F": e // 50, "law": 3 * e, "none": e, "flat_A": 104 * e, "flat_B": 100 * e, "flat_C": 96 * e, "flat_D": 100 * e, "flat_E": e, "A>B": 190, "A<B": 10, "A>=2B": 100, "B>=2E": 1, "D>=2E": 100, "C>D": 150, "C<D": 50, "right_A": 180000}
    ck("on every bound all seven hold", list(judge(good)[1].values()) == ["HELD"] * 7)
    for p, ch in {"P1": [{"A>B": 189}, {"A>=2B": 99}], "P2": [{"E": 1176471}, {"E": 869565}], "P3": [{"B>=2E": 0}, {"B>=2E": 21}], "P4": [{"D>=2E": 99}], "P5": [{"C>D": 149}, {"C": 11 * e - 1}], "P6": [{"F": e // 50 - 1}], "P7": [{"right_A": 179999}]}.items():
        for c in ch: out = judge({**good, **c})[1]; ck(f"{p} falls one step outside: {c}", out[p] == "REFUTED" and all(x == "HELD" for k, x in out.items() if k != p))
    ck("the far ends of P2 and P3 still hold", judge({**good, "E": 1176470})[1]["P2"] == judge({**good, "E": 869566})[1]["P2"] == judge({**good, "B>=2E": 20})[1]["P3"] == "HELD")
    for c in ({"same_start": False}, {"worlds": 199}, {"flat_worlds": 199}, {"flat_A": 104 * e + 1}, {"flat_A": 96 * e - 1}, {"flat_C": 104 * e + 1}, {"flat_C": 96 * e - 1}, {"law": 3 * e - 1}, {"none": 0}, {"flat_B": 0, "flat_A": 0}): ck(f"a gate closes: {c}", set(judge({**good, **c})[1].values()) == {"NOT JUDGED"})
    ck("the sign test is exact", sign_test(8, 2) == Fraction(112, 1024) and sign_test(0, 0) == 1 and sign_test(5, 5) == 1); print(f"{'FAIL' if bad else 'PASS'} selftest, {len(bad)} failed"); return bool(bad)

def main(a):
    if "--selftest" in a: return selftest()
    sab = "--sabotage" in a
    with ProcessPoolExecutor() as ex: ws, flat = (list(ex.map(world, [(B, real, w) for w in range(WORLDS)], [sab] * WORLDS, chunksize=5)) for real in (1, 0))
    s = sums(ws, flat); gates, out = judge(s); L = report(s, gates, out); digest = hashlib.sha256(json.dumps([s, gates, out], sort_keys=True).encode()).hexdigest(); print("\n".join(L + ["DIGEST " + digest]))
    if not sab: OUT.mkdir(parents=True, exist_ok=True); (OUT / "worlds.json").write_text(json.dumps({"registration": REG, "sums": s, "gates": gates, "outcomes": out, "digest": digest, "worlds": ws, "flat": flat}, separators=(",", ":"))); (OUT / "run.txt").write_text("\n".join(L + ["DIGEST " + digest]) + "\n")
    return int(not all(gates.values()) or (out["P1"] == out["P5"] == "REFUTED" if sab else (out, digest) != RECORDED))
if __name__ == "__main__": sys.exit(main(sys.argv[1:]))
