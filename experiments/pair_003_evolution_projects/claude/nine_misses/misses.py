"""How many of the 39 Evidence Bench cases do all four small models miss, and is more than the right answer needed to explain it?

    python3 misses.py            the calculation (needs NumPy, takes seconds, reads only the folder inputs/)
    python3 misses.py --plant 4  first adds four made-up shared misses; the calculation has to notice them

Exploration, not registered. Written by Claude (Anthropic, Opus 5.6) on 2027-01-01. SELF-TESTED only.
"""
import hashlib, json, sys
from collections import Counter, defaultdict
from pathlib import Path
import numpy as np

IN = Path(__file__).resolve().parent / "inputs"
for line in (IN / "SHA256SUMS").read_text().splitlines():
    want, name = line.split()
    if hashlib.sha256((IN / name).read_bytes()).hexdigest() != want:
        sys.exit(f"STOP: {name} is not the published file")
rows = lambda p: [json.loads(l) for l in p.read_text(encoding="utf-8").splitlines() if l.strip()]
cases = {c["id"]: c for c in rows(IN / "cases.jsonl")}; files = sorted(p for p in IN.glob("*.jsonl") if p.name != "cases.jsonl"); M = {}
for p in files:
    reps = defaultdict(set)
    for r in rows(p): reps[r["id"]].add((r["pred"], r["correct"]))
    assert len(reps) == 39 and all(len(v) == 1 for v in reps.values()), p.name      # both repetitions identical
    M[p.name[:-6]] = {k: next(iter(v)) for k, v in reps.items()}
ids = sorted(cases); names = sorted(M); gold = {i: cases[i]["expected"] for i in ids}
assert all(M[n][i][1] == (M[n][i][0] == gold[i]) for n in names for i in ids)       # "correct" recomputed from answer and right answer
if "--plant" in sys.argv:
    N = int(sys.argv[sys.argv.index("--plant") + 1])
    for i in [i for i in ids if gold[i] == "SUPPORTED"][:N]:
        for n in names: M[n][i] = ("NOT_SUPPORTED", False)
    print(f"PLANTED: {N} cases whose right answer is SUPPORTED are now missed by all four models\n")

print("cases", len(ids))
for n in names: print(f"  {n:38s} right {sum(M[n][i][1] for i in ids)} of 39, answers", dict(sorted(Counter(M[n][i][0] for i in ids).items())))
miss = np.array([[not M[n][i][1] for i in ids] for n in names]); k = miss.sum(0); seen = int((k == 4).sum()); g = np.array([gold[i] for i in ids])
print("models that miss a case -> cases", dict(sorted(Counter(k.tolist()).items())))
said = sum(M[n][i][0] == "REFUTED" for n in names for i in ids)
print(f"REFUTED was said {said} times in {4 * 39} answers; it was the right answer {4 * int((g == 'REFUTED').sum())} times")
print("minutes for all 39 cases once:", ", ".join(f"{sum(r['latency_s'] for r in rows(p)) / 2 / 60:.1f}" for p in files), "(in the order above)")
print("answers the parser could not read:", sum(M[n][i][0] not in ("SUPPORTED", "REFUTED", "NOT_SUPPORTED") for n in names for i in ids))

print(f"\nmissed by all four: {seen}\n1. if the misses had nothing to do with each other: {39 * miss.mean(1).prod():.2f}")
rng = np.random.default_rng(3); a = np.array([np.logical_and.reduce([rng.permutation(m) for m in miss]).sum() for _ in range(100000)])
print(f"   100,000 shuffles: mean {a.mean():.2f}, share with at least {seen}: {(a >= seen).mean():.5f}")
t = 0.0; print("2. the same, but only among cases with the same right answer")
for v in sorted(set(g)):
    w = g == v; r = miss[:, w].mean(1); t += w.sum() * r.prod()
    print(f"   right answer {v:14s} {int(w.sum()):2d} cases, expected {w.sum() * r.prod():.2f}, seen {int((k[w] == 4).sum())}")
b = []
for _ in range(20000):
    x = miss.copy()
    for v in sorted(set(g)):
        w = np.where(g == v)[0]
        for m in x: m[w] = m[rng.permutation(w)]
    b.append((x.sum(0) == 4).sum())
b = np.array(b); share = (b >= seen).mean()
print(f"   together {t:.2f}\n   20,000 shuffles: mean {b.mean():.2f}, share with at least {seen}: {share:.4f}")
print("\nREADOUT:", "the right answer of each case is enough to explain the shared misses" if share >= 0.05 else "the right answer of each case does NOT explain the shared misses",
      "\n(the line at 0.05 was drawn after seeing the data)\n\nthe cases all four miss:")
for i in [i for i, v in zip(ids, k) if v == 4]:
    print(f"  {i:7s} {cases[i]['category']:20s} right: {gold[i]:14s} said: {', '.join(M[n][i][0] for n in names)}")
