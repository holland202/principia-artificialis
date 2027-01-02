"""REFUTE-001: counts and judges the stored answers. Registration: docs/REFUTE-001_PREREG.md

python judge.py                the verdict on results/refute_001/, exit 0 only for the recorded outcome
python judge.py --practice     only the counts of the practice texts, no verdict (that is feasibility.txt)
python judge.py --selftest     planted players whose score is known beforehand
python judge.py --sabotage     the answer key is turned by one place in every set. P1 must be REFUTED, exit 1
"""
import itertools, json, sys, tempfile
from math import comb
from pathlib import Path
REPO = Path(__file__).resolve().parents[2]; ROOT = REPO / "results" / "refute_001"; OLD = REPO / "experiments" / "pair_003_evolution_projects" / "claude" / "nine_misses" / "inputs"
MODELS = {"LFM2.5-1.2B": "LFM2.5-1.2B-Instruct-Q4_K_M", "Qwen2.5-1.5B": "qwen2.5-1.5b-instruct-q4_k_m", "Qwen3.5-2B": "Qwen_Qwen3.5-2B-Q4_K_M", "Qwen3.5-4B": "Qwen_Qwen3.5-4B-Q4_K_M"}
KINDS = ("S", "R", "N"); WORD = {"S": "SUPPORTED", "R": "REFUTED", "N": "NOT_SUPPORTED"}; ARMS = ("as_is", "sentence", "filler"); FLOOR = -25.0
GRID = [x / 2 for x in range(-10, 31)]                                    # the thumb on the scale: from -5 to 15 in steps of a half
RECORDED = {"P1": "HELD", "P2": "HELD", "P3": "REFUTED", "P4": "REFUTED", "P5": "HELD", "P6": "HELD"}      # the run of 2027-01-02, pinned afterwards
class NoVerdict(Exception): pass

def read(folder, stem, arms, n, m):
    """{arm: (sets, open)}: n sets {kind: (verdict, {kind: log})} and m open texts (verdict, {kind: log}). Anything missing, double or unreadable: no verdict."""
    got = {}
    for l in (Path(folder) / f"{stem}.jsonl").read_text().splitlines():
        r = json.loads(l); key = (r["arm"], r["q"])
        if key in got: raise NoVerdict(f"{stem}: {key} is there twice")
        if r["verdict"] not in (*WORD.values(), "INVALID") or set(r["log"]) != set(KINDS): raise NoVerdict(f"{stem}: {key} cannot be read")
        got[key] = (r["verdict"], {k: FLOOR if v is None else max(FLOOR, v) for k, v in r["log"].items()})
    want = {(a, q) for a in arms for q in [f"{i}-{k}" for i in range(n) for k in KINDS] + [f"o{i}" for i in range(m)]}
    if set(got) != want: raise NoVerdict(f"{stem}: {len(want - set(got))} answers are missing, {len(set(got) - want)} too many")
    return {a: ([{k: got[a, f"{i}-{k}"] for k in KINDS} for i in range(n)], [got[a, f"o{i}"] for i in range(m)]) for a in arms}
def same_as_before(new, old):
    """On how many of the 39 public cases does this model answer as it did in October? new: our rows with the instruction as it is, old: the bench's own rows."""
    a = {r["q"]: r["verdict"] for r in new if r["arm"] == "as_is"}; b = {r["id"]: r["pred"] for r in old if r["rep"] == 0}
    if len(b) != 39 or set(a) != set(b): raise NoVerdict("the 39 public cases are not complete")
    return sum(a[q] == b[q] for q in b)
def turned(t): return {a: ([{"S": s["R"], "R": s["N"], "N": s["S"]} for s in v], o) for a, (v, o) in t.items()}

def count(sets, open_=()):
    """What a model said, and what it found likely. Whole numbers."""
    c = {"right_" + k: sum(s[k][0] == WORD[k] for s in sets) for k in KINDS}; c["full"] = sum(all(s[k][0] == WORD[k] for k in KINDS) for s in sets)
    c["right_open"] = sum(v == WORD["N"] for v, _ in open_); c["unsettled"] = c["right_N"] + c["right_open"]                # right on the texts that don't settle the claim
    c["false_no"] = sum(s["N"][0] == WORD["R"] for s in sets) + sum(v == WORD["R"] for v, _ in open_)
    peak = lambda s, w: all(s[w][1][w] > s[k][1][w] for k in KINDS if k != w)                                                # the word w is likeliest on its own text. A tie is not enough
    c["sees"] = sum(peak(s, "R") for s in sets); c["sorts"] = sum(all(peak(s, w) for w in KINDS) for s in sets); c["invalid"] = sum(s[k][0] == "INVALID" for s in sets for k in KINDS) + sum(v == "INVALID" for v, _ in open_); return c
def weighed(sets, open_, r, n):
    """The same answers with a thumb on the scale: r is added to the logarithm of REFUTED, n to that of NOT_SUPPORTED. A tie goes to the verdict named first."""
    add = {"S": 0.0, "R": r, "N": n}; say = lambda x: (WORD[max(KINDS, key=lambda w: x[1][w] + add[w])], x[1]); return [{k: say(s[k]) for k in KINDS} for s in sets], [say(x) for x in open_]
def thumb(sets, open_=()):
    """The two numbers that solve most full sets of the practice texts; among equals those with most right answers; of these the pair in the middle."""
    score = {}
    for rn in itertools.product(GRID, GRID): c = count(*weighed(sets, open_, *rn)); score[rn] = (c["full"], c["right_S"] + c["right_R"] + c["unsettled"])
    top = max(score.values()); best = [rn for rn in score if score[rn] == top]; m = [sum(round(2 * x[i]) for x in best) for i in (0, 1)]
    return min(best, key=lambda x: (sum((len(best) * round(2 * x[i]) - m[i])**2 for i in (0, 1)), x))                        # whole numbers, so no rounding decides
def sign(a, b):
    """Exact two-sided sign test on the sets that only one of the two solves."""
    n = a + b; return min(1.0, 2 * sum(comb(n, i) for i in range(min(a, b) + 1)) / 2**n) if n else 1.0
def tail(n, k): return sum(comb(n, i) * 2**(n - i) for i in range(k, n + 1)) / 3**n                                          # k or more of n by guessing one of three
def solved(sets): return [all(s[k][0] == WORD[k] for k in KINDS) for s in sets]

HEAD = f"  {'':<10}{'supports':>9}{'contradicts':>12}{'silent':>7}{'open':>5} |{'full sets':>10} |{'REFUTED by mistake':>19} |{'sees it':>8}{'sorts':>6}"
def line(name, c): return f"  {name:<10}{c['right_S']:>9}{c['right_R']:>12}{c['right_N']:>7}{c['right_open']:>5} |{c['full']:>10} |{c['false_no']:>19} |{c['sees']:>8}{c['sorts']:>6}"
def sizes(folder): d = json.loads((folder / "sets.json").read_text()); return d, len(d["sets"]), len(d["open"])
def practice():
    d, n, m = sizes(ROOT / "practice"); print(f"{n} practice sets and {m} open texts, the instruction as it is. Right answers by text, full sets, REFUTED on texts that don't settle the claim,\nin how many sets REFUTED is likeliest on the contradicting text (sees it), and every word on its own text (sorts)\n{HEAD}")
    for name, stem in MODELS.items():
        s, o = read(ROOT / "practice", stem, ("as_is",), n, m)["as_is"]; r, k = thumb(s, o); print(name); print(line("as it is", count(s, o))); print(line("thumb", count(*weighed(s, o, r, k)))); print(f"  the thumb, chosen on these same texts: REFUTED {r:+.1f}, NOT_SUPPORTED {k:+.1f}. Unreadable answers: {count(s, o)['invalid']}")

GATE = 150                                                                 # G1: of the 156 answers recorded in October at least this many come back
NEED = 3                                                                   # a prediction about the models needs this many of the four
def predictions(c, n, m):
    """c[model][arm] are counts, arm is as_is, sentence, filler or thumb. Whole numbers. Every bound is inclusive, except in P4, which asks for more."""
    at = lambda f: sum(bool(f(c[x])) for x in c); gain = lambda x: x["sentence"]["full"] - x["as_is"]["full"]; lost = lambda x: x["as_is"]["unsettled"] - x["sentence"]["unsettled"]
    seen = {"P1": at(lambda x: 2 * x["as_is"]["sees"] >= n), "P2": at(lambda x: 2 * x["as_is"]["right_R"] <= x["as_is"]["sees"]), "P3": at(lambda x: 10 * gain(x) >= n),
            "P4": at(lambda x: x["sentence"]["full"] > x["filler"]["full"]), "P5": at(lambda x: 20 * lost(x) > n + m), "P6": at(lambda x: x["thumb"]["full"] >= x["sentence"]["full"])}
    need = {"P1": NEED, "P2": len(c), "P3": NEED, "P4": NEED, "P5": 2, "P6": NEED}
    return {k: ("HELD" if seen[k] >= need[k] else "REFUTED", f"{seen[k]} of {len(c)} models, {need[k]} needed") for k in seen}
def room(c):
    """Is anything left for a search to find? Sets that a model could sort, minus the sets that the better of the two cheap repairs solves."""
    return {x: v["as_is"]["sorts"] - max(v["sentence"]["full"], v["thumb"]["full"]) for x, v in c.items()}

def repair(c, arm, n, m):
    """A repair is usable on a model if it solves a tenth more of the sets and loses at most a twentieth of the texts that don't settle the claim."""
    d = {x: (v[arm]["full"] - v["as_is"]["full"], v[arm]["unsettled"] - v["as_is"]["unsettled"]) for x, v in c.items()}; return {x: (10 * g >= n and -20 * l <= n + m, g, l) for x, (g, l) in d.items()}

def judge(answers, drill, n, m, digit, out=print):
    c, thumbs = {}, {}
    for x, t in answers.items(): thumbs[x] = thumb(*drill[x]); c[x] = {a: count(*t[a]) for a in ARMS}; c[x]["thumb"] = count(*weighed(*t["as_is"], *thumbs[x]))
    out(f"{n} sets of three and {m} open texts per model and instruction. Right answers by text, full sets, REFUTED on texts that don't settle the claim,\nin how many sets REFUTED is likeliest on the contradicting text (sees it), and every word on its own text (sorts)\n{HEAD}")
    for x in c:
        out(x); t = answers[x]
        for a in (*ARMS, "thumb"): out(line({"as_is": "as it is"}.get(a, a), c[x][a]))
        p, q = solved(t["as_is"][0]), solved(t["sentence"][0]); up, down = sum(b and not a for a, b in zip(p, q)), sum(a and not b for a, b in zip(p, q)); k = c[x]["as_is"]["sees"]
        out(f"  sentence against as it is: {up} sets won, {down} lost, exact p {sign(up, down):.4f}. Seeing it in {k} or more of {n} by guessing: {tail(n, k):.2g}. The thumb: REFUTED {thumbs[x][0]:+.1f}, NOT_SUPPORTED {thumbs[x][1]:+.1f}")
        for name, flag in (("with a number", True), ("without one", False)):
            i = [j for j in range(n) if digit[j] == flag]; z = {a: count([t[a][0][j] for j in i]) for a in ARMS}
            out(f"  {len(i)} claims {name}: sees it {z['as_is']['sees']}, says it {z['as_is']['right_R']}, with the sentence {z['sentence']['right_R']}; full sets {z['as_is']['full']}, with the sentence {z['sentence']['full']}")
    p = predictions(c, n, m); out(f"answers that could not be read: {sum(c[x][a]['invalid'] for x in c for a in ARMS)}")
    for k, (v, why) in p.items(): out(f"{k} {v}: {why}")
    for arm in ("sentence", "thumb"): out(f"{arm}, a usable repair? " + "; ".join(f"{x} {'yes' if y else 'no'} ({g:+d} full sets, {l:+d} unsettled texts)" for x, (y, g, l) in repair(c, arm, n, m).items()))
    for x, r in room(c).items(): out(f"room for a search, {x}: {r} sets, {'worth it' if 5 * r >= n else 'not worth it'} by the rule of {-(-n // 5)}")
    return {k: v for k, (v, _) in p.items()}

def selftest():
    n = 30; ok = []; L = lambda s, r, x: {"S": s, "R": r, "N": x}
    good = [{"S": ("SUPPORTED", L(-.1, -3, -3)), "R": ("REFUTED", L(-3, -.1, -3)), "N": ("NOT_SUPPORTED", L(-3, -3, -.1))}] * n
    mute = [{"S": ("SUPPORTED", L(-.1, -9, -3)), "R": ("NOT_SUPPORTED", L(-3, -4, -.1)), "N": ("NOT_SUPPORTED", L(-3, -8, -.05))}] * n       # sees it and never says it
    blind = [{k: ("SUPPORTED", L(-.1, -9, -9)) for k in KINDS}] * n; parrot = [{k: ("REFUTED", L(-9, -.1, -9)) for k in KINDS}] * n
    def check(name, got, want=True): ok.append(got == want); print(("ok   " if got == want else "WRONG"), name, "" if got == want else f"{got} instead of {want}")
    nums = lambda s, o=(): [count(s, o)[k] for k in ("right_S", "right_R", "right_N", "right_open", "full", "false_no", "sees", "sorts", "invalid")]
    check("a perfect player", nums(good, [("NOT_SUPPORTED", L(0, 0, 0))] * 4), [30, 30, 30, 4, 30, 0, 30, 30, 0]); check("sees it and never says it", nums(mute), [30, 0, 30, 0, 0, 0, 30, 30, 0])
    check("blind, always SUPPORTED, ties are not seeing", nums(blind, [("SUPPORTED", L(0, 0, 0))]), [30, 0, 0, 0, 0, 0, 0, 0, 0]); check("parrot, always REFUTED", nums(parrot, [("REFUTED", L(0, 0, 0))] * 2), [0, 30, 0, 0, 0, 32, 0, 0, 0])
    check("an unreadable answer is wrong", nums([{"S": ("INVALID", good[0]["S"][1]), "R": good[0]["R"], "N": good[0]["N"]}], [("INVALID", L(0, 0, 0))]), [0, 1, 1, 0, 0, 0, 1, 1, 2]); check("unsettled texts are both kinds together", count(good, [("NOT_SUPPORTED", L(0, 0, 0))] * 4)["unsettled"], 34)
    check("REFUTED is likeliest on the silent text: not seen", nums([{"S": ("SUPPORTED", L(-.1, -3, -3)), "R": ("REFUTED", L(-3, -1, -3)), "N": ("REFUTED", L(-3, -.5, -3))}])[6], 0)
    check("REFUTED on its own text and NOT_SUPPORTED not: seen, not sorted", nums([{"S": ("SUPPORTED", L(-.1, -3, -3)), "R": ("REFUTED", L(-3, -.5, -1)), "N": ("NOT_SUPPORTED", L(-3, -2, -2))}])[6:8], [1, 0])
    r, k = thumb(mute); check("the thumb makes the mute player speak", count(*weighed(mute, (), r, k))["full"], 30); check("and sits in the middle", [count(*weighed(mute, (), r + x, k + y))["full"] for x, y in ((.5, 0), (-.5, 0), (0, .5), (0, -.5))], [30] * 4)
    check("the thumb leaves a perfect player alone", thumb(good), (0.0, 0.0)); check("no thumb helps the blind player", count(*weighed(blind, (), *thumb(blind)))["full"], 0); check("the thumb also moves open texts", weighed([], [("SUPPORTED", L(-1, -3, -2))], 0.0, 1.5)[1][0][0], "NOT_SUPPORTED")
    check("sign test 8 against 0", round(sign(8, 0), 6), 0.007812); check("sign test 5 against 5", sign(5, 5), 1.0); check("no set differs", sign(0, 0), 1.0); check("seeing 30 of 30 by guessing", tail(30, 30) == 1 / 3**30, True); check("0 or more", tail(30, 0), 1.0)
    C = lambda **x: {"sees": 0, "right_R": 0, "full": 0, "unsettled": 0, "sorts": 0, **x}; base = lambda **x: {a: C(**x.get(a, {})) for a in (*ARMS, "thumb")}; four = lambda yes, no, k: {i: (yes if i < k else no) for i in range(4)}
    for p, yes, no, need in (("P1", base(as_is={"sees": 30}), base(as_is={"sees": 29}), 3), ("P2", base(as_is={"right_R": 15, "sees": 30}), base(as_is={"right_R": 15, "sees": 29}), 4), ("P3", base(as_is={"full": 4}, sentence={"full": 10}), base(as_is={"full": 4}, sentence={"full": 9}), 3),
                             ("P4", base(sentence={"full": 5}, filler={"full": 4}), base(sentence={"full": 5}, filler={"full": 5}), 3), ("P5", base(as_is={"unsettled": 60}, sentence={"unsettled": 55}), base(as_is={"unsettled": 60}, sentence={"unsettled": 56}), 2), ("P6", base(sentence={"full": 5}, thumb={"full": 5}), base(sentence={"full": 5}, thumb={"full": 4}), 3)):
        check(f"{p} at its bound", (predictions(four(yes, no, need), 60, 30)[p][0], predictions(four(yes, no, need - 1), 60, 30)[p][0]), ("HELD", "REFUTED"))
    r = lambda g, l: repair({"x": base(as_is={"full": 4, "unsettled": 60}, sentence={"full": 4 + g, "unsettled": 60 + l})}, "sentence", 60, 30)["x"]; check("a usable repair, at both bounds", (r(6, -4), r(5, 0), r(20, -5)), ((True, 6, -4), (False, 5, 0), (False, 20, -5)))
    check("room for a search", room({"x": base(as_is={"sorts": 30}, sentence={"full": 10}, thumb={"full": 18})}), {"x": 12}); check("the answer key turned", nums(turned({"a": (good, [])})["a"][0])[6:8], [0, 0])
    def refused(text, n=1, m=1):
        with tempfile.TemporaryDirectory() as d:
            (Path(d) / "x.jsonl").write_text(text)
            try: read(d, "x", ("as_is",), n, m); return False
            except (NoVerdict, ValueError): return True
    row = lambda q, v="SUPPORTED": json.dumps({"arm": "as_is", "q": q, "said": "", "verdict": v, "log": {"S": -1, "R": None, "N": -2}}) + "\n"; whole = row("0-S") + row("0-R") + row("0-N") + row("o0")
    for name, text, want in (("complete answers are read", whole, False), ("a missing answer", whole.replace(row("0-N"), ""), True), ("a missing open text", whole.replace(row("o0"), ""), True), ("a double answer", whole + row("0-S"), True), ("one set too many", whole + row("1-S"), True), ("a verdict that does not exist", whole.replace(row("0-N"), row("0-N", "MAYBE")), True), ("a torn line", whole[:-9], True)): check(name, refused(text), want)
    new = [{"arm": "as_is", "q": str(i), "verdict": "SUPPORTED"} for i in range(39)]; old = [{"id": str(i), "rep": r, "pred": "SUPPORTED" if i or r else "REFUTED"} for i in range(39) for r in (0, 1)]
    check("38 of 39 old answers come back", same_as_before(new + [{"arm": "sentence", "q": "0", "verdict": "REFUTED"}], old), 38)
    def halts(*a):
        try: same_as_before(*a); return False
        except NoVerdict: return True
    check("one of the 39 is missing", halts(new[1:], old)); check("the old file is not complete", halts(new[1:], old[2:]))
    print(f"{sum(ok)} of {len(ok)} checks"); return all(ok)

def main():
    if "--selftest" in sys.argv: return 0 if selftest() else 1
    if "--practice" in sys.argv: practice(); return 0
    sabotage = "--sabotage" in sys.argv
    try:
        d, n, m = sizes(ROOT); _, a, b = sizes(ROOT / "practice"); answers = {x: read(ROOT / "answers", s, ARMS, n, m) for x, s in MODELS.items()}; drill = {x: read(ROOT / "practice", s, ("as_is",), a, b)["as_is"] for x, s in MODELS.items()}
        rows = lambda f: [json.loads(l) for l in f.read_text().splitlines()]; back = {x: same_as_before(rows(ROOT / "bench39" / f"{s}.jsonl"), rows(OLD / f"{s}.jsonl")) for x, s in MODELS.items()}
        print("G1, answers of October that came back, of 39:", ", ".join(f"{x} {v}" for x, v in back.items()))
        if sum(back.values()) < GATE: raise NoVerdict(f"only {sum(back.values())} of 156 old answers came back")
    except (NoVerdict, OSError, ValueError, KeyError) as e: print("NO VERDICT:", e); return 2
    p = judge({x: turned(t) for x, t in answers.items()} if sabotage else answers, drill, n, m, [s["digit"] for s in d["sets"]])
    if sabotage: return 1 if p["P1"] == "REFUTED" else 0
    if RECORDED is None: print("no outcome is recorded yet"); return 1
    return 0 if p == RECORDED else 1
if __name__ == "__main__": sys.exit(main())
