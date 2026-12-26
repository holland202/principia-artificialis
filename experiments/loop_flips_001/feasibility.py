#!/usr/bin/env python3
"""LOOP-FLIPS-001, feasibility counts only (C-FEAS). No model is loaded or run; every answer below is planted.

  python experiments/loop_flips_001/feasibility.py      standard library only, about 15 seconds, same output every time

How many questions would the study need, can its checks tell different mistakes apart, and what would it cost?
"""
import math
import random
from functools import lru_cache
from itertools import accumulate, product

PASSES = {k: 14 + 24 * k + 14 for k in (1, 2, 4)}  # layer passes per token at k loops, from the model's published layout


@lru_cache(None)
def pmf(n, p):
    if p in (0, 1):
        return [float(k == n * p) for k in range(n + 1)]
    lg, a, b = math.lgamma, math.log(p), math.log(1 - p)
    return [math.exp(lg(n + 1) - lg(k + 1) - lg(n - k + 1) + k * a + (n - k) * b) for k in range(n + 1)]


@lru_cache(None)
def bound(k, n, upper, tail=0.0125):
    """Clopper-Pearson bound on a rate, by bisection."""
    if (k == n and upper) or (k == 0 and not upper):
        return float(upper)
    lo, hi = 0.0, 1.0
    for _ in range(40):
        mid = (lo + hi) / 2
        t = sum(pmf(n, mid)[:k + 1]) if upper else sum(pmf(n, mid)[k:])
        lo, hi = (mid, hi) if (t > tail) == upper else (lo, mid)
    return (lo + hi) / 2


@lru_cache(None)
def sign_test(b, c):
    return sum(math.comb(b + c, j) for j in range(b, b + c + 1)) / 2 ** (b + c)


# 1. The decision on breakage, exactly. n answers were right at one loop. Four loops break f4 of them, new names break f0.
def outcomes(n, f0, f4, margin=0.05):
    only4, only0 = f4 * (1 - f0), f0 * (1 - f4)
    B = pmf(n, only4)
    near = [b for b in range(n + 1) if B[b] > 1e-7]
    up = {b: bound(b, n, True) for b in near}
    cs = [c for c, p in enumerate(pmf(n, only0)) if p > 1e-7]
    low = {c: bound(c, n, False) for c in cs}
    more = not_more = 0.0
    for b in near:
        C = pmf(n - b, only0 / (1 - only4))
        for c in cs:
            if c > n - b:
                continue
            p = B[b] * C[c]
            if sign_test(b, c) <= 0.025:
                more += p
            elif up[b] - low[c] <= margin:
                not_more += p
    return more, not_more


print("1. Breakage: chance of each verdict, for n answers that were right at one loop")
print("   n     new names break   4 loops break   MORE    NOT MORE (within 5 points)   UNDECIDED")
for n, (f0, f4) in product((400, 800, 1200), ((0.05, 0.05), (0.10, 0.10), (0.05, 0.10), (0.10, 0.15))):
    m, k = outcomes(n, f0, f4)
    print(f"   {n:<5} {f0:<17.0%} {f4:<15.0%} {m:<7.2f} {k:<28.2f} {1-m-k:.2f}")

print("   (breakage by loops and by names is taken as independent; if the same questions break under both, less is needed)")
enough = {N: sum(pmf(N, 0.7)[1200:]) for N in range(math.ceil(1200 / 0.7), 1800)}  # chance of 1,200 right answers or more
first, safe = min(enough), min(N for N, p in enough.items() if p >= 0.95)
print(f"   at 70% right at one loop, {first:,} questions give 1,200 right answers {enough[first]:.0%} of the time, "
      f"{safe:,} give them {enough[safe]:.0%}")

# The control that must make the effect vanish: which labels may be shuffled? 40 answers broken by four loops only, none by
# new names only, none repaired. (The first version shuffled A and C. ChatGPT showed that this keeps the effect.)
half = pmf(40, 0.5)
swap_ac = sum(w for b, w in enumerate(half) if sign_test(b, 0) <= 0.025)       # a swapped break leaves the group instead of
swap_bc = sum(w for b, w in enumerate(half) if sign_test(b, 40 - b) <= 0.025)  # changing sides; only B and C can trade places
print(f"   shuffle control, chance of still saying MORE: A and C swapped {swap_ac:.6f}; B and C swapped {swap_bc:.3f}")


# 2. Does the partial check catch answers broken by loops less often than answers broken by new names? Both kinds were right
# in run A, and an answer broken by both is left out, so the groups are of one population and do not overlap. Fisher, one-sided.
def fisher_power(na, nb, pa, pb):
    A, B, total = pmf(na, pa), pmf(nb, pb), 0.0
    for k in range(na + nb + 1):  # for each number of catches in all: how few of them may fall on the first group
        first = max(0, k - nb)
        ways = accumulate(math.comb(na, i) * math.comb(nb, k - i) for i in range(first, min(na, k) + 1))
        for a, w in enumerate(ways, first):
            if w / math.comb(na + nb, k) > 0.025:
                break
            total += A[a] * B[k - a]
    return total


print("\n2. The partial check: chance of showing that it catches answers broken by loops less often than those broken by names")
for each, pa in product((55, 108, 160), (0.40, 0.50, 0.70)):
    print(f"   {each:<4} of each kind; it catches {pa:.0%} against 70%: {fisher_power(each, each, pa, 0.70):.3f}")
print("   (108 of each is what 1,200 right answers give at 10% breakage; the 70% rows are false alarms)")
for shared in (0.01, 0.05, 0.08):
    left = round(1200 * (0.10 - shared))
    print(f"   if {shared:.0%} break under both, {left} of each kind are left; 50% against 70%: {fisher_power(left, left, 0.50, 0.70):.3f}")

# 3. The questions and the three checks, on planted answers.
rng = random.Random(20261226)
grid = [(x, d, m) for x in range(6, 61) for d in range(2, 31) for m in range(2, 6)]  # Ben x, Ann x+d, Cara m times Ben


def shown(q):  # what the question says out loud: the total, the difference and the multiple. The answer stays here.
    x, d, m = q
    return (m + 2) * x + d, d, m


def checks(question, ans):
    total, d, m = question
    form = len(ans) == 3 and all(isinstance(v, int) and v > 0 for v in ans)
    partial = form and sum(ans) == total
    return form, partial, partial and ans[0] - ans[1] == d and ans[2] == m * ans[1]


def one_solution(q):
    x, d, m = q
    return [(b + d, b, m * b) for b in range(1, shown(q)[0]) if checks(shown(q), (b + d, b, m * b))[2]] == [(x + d, x, m * x)]


kinds = {
    "right": lambda x, d, m: (x + d, x, m * x),
    "one number slips": lambda x, d, m: (x + d + rng.choice([-1, 1]) * rng.randint(1, 4), x, m * x),
    "sum kept, split wrong": lambda x, d, m: (x + d - 1, x, m * x + 1),
    "not a whole number": lambda x, d, m: (x + d, x, None),
}
print(f"\n3. Questions of the simplest kind: {len(grid)}; with exactly one solution: {sum(map(one_solution, grid))}")
print("   planted answers rejected, of 1,000 each      form   sum only   all conditions")
for name, make in kinds.items():
    got = [0, 0, 0]
    for q in rng.sample(grid, 1000):
        for i, ok in enumerate(checks(shown(q), make(*q))):
            got[i] += not ok
    print(f"   {name:<44} {got[0]:<6} {got[1]:<10} {got[2]}")

# 4. Cost, in layer passes per token. What a run really costs depends on its tokens too, so the study multiplies and adds up.
print("\n4. Layer passes per token:", ", ".join(f"{k} loop{'s' * (k > 1)} {v}" for k, v in PASSES.items()))
print("   the rival, if every answer had the same length: " + ", ".join(
    f"{PASSES[1] * (1 + r):.0f} when {r:.0%} are tried again" for r in (0, 0.3, 1)) + f"; against {PASSES[4]}")
runs = 3 * PASSES[1] + PASSES[4]
print(f"   all four runs of a question (A twice, B, C): {runs}, or {runs / PASSES[1]:.1f} times a single one-loop run")

# 5. What one published table implies (arXiv 2612.25599, Inkling-V, 128 questions answered without written reasoning).
one, three, recovered = 44, 64, 23
broken = one + recovered - three
print(f"\n5. Published: {one} right at one loop, {three} at three, {recovered} recovered. So {broken} of {one} right answers broke: "
      f"{broken / one:.1%} (95% interval {bound(broken, one, False, .025):.1%} to {bound(broken, one, True, .025):.1%})")
