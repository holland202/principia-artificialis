"""PAIR-001: what three chats per AI can and cannot show. Exact sums, no simulation and no AI. python power.py"""
from math import comb
pmf = lambda k, n, p: comb(n, k) * p ** k * (1 - p) ** (n - k)
yes = lambda p, n=3, k=2: sum(pmf(i, n, p) for i in range(k, n + 1))
def solve(f, lo=0.0, hi=1.0):
    """f rises from below 0 to above 0."""
    for _ in range(80):
        mid = (lo + hi) / 2; lo, hi = (mid, hi) if f(mid) < 0 else (lo, mid)
    return (lo + hi) / 2
def interval(k, n, a=0.05):
    """Clopper-Pearson"""
    return (0.0 if k == 0 else solve(lambda p: yes(p, n, k) - a / 2), 1.0 if k == n else solve(lambda p: a / 2 - (1 - yes(p, n, k + 1))))
def fisher(a, b, n):
    """Two-sided Fisher for a of n against b of n."""
    t = a + b; w = [comb(n, i) * comb(n, t - i) if 0 <= t - i <= n else 0 for i in range(n + 1)]; return sum(x for x in w if x <= w[a]) / comb(2 * n, t)
def power(n, p, q, a=0.05): return sum(pmf(i, n, p) * pmf(j, n, q) for i in range(n + 1) for j in range(n + 1) if fisher(i, j, n) <= a)
def needed(p, q, goal=0.8, top=120): return next((n for n in range(3, top) if power(n, p, q) >= goal), None)
def normal(p, q):
    """The simple formula with z = 1.96 and 0.8416, no correction"""
    m = (p + q) / 2; return (1.959964 * (2 * m * (1 - m)) ** .5 + .841621 * (p * (1 - p) + q * (1 - q)) ** .5) ** 2 / (p - q) ** 2
def main():
    print("One chat says YES with chance p. Chance of the verdict YES (2 of 3):")
    for p in (.1, .2, .3, .5, .7, .8, .9): print(f"  p = {p:.1f}: {yes(p):.3f}")
    print("95% interval for p after k of n chats:")
    for k, n in ((0, 3), (1, 3), (2, 3), (3, 3), (0, 6)): print(f"  {k} of {n}: {interval(k, n)[0]:.3f} to {interval(k, n)[1]:.3f}")
    print(f"Three of three against a coin: one-sided p = {yes(.5, 3, 3):.3f}. Largest chance rate that 3 of 3 rejects at 5%: {.05 ** (1 / 3):.3f}")
    print(f"Claude against ChatGPT, 3 of 3 against 0 of 3: two-sided Fisher p = {fisher(3, 0, 3):.3f}, so the power at 5% is {power(3, 1, 0):.3f} for any difference")
    print("Chats per AI for 80% power, two-sided 5%, Fisher:")
    for p, q in ((.9, .1), (.8, .2), (.7, .3), (.65, .35)): print(f"  {p} against {q}: {needed(p, q)}")
    print("Gemini's claims (review 010, answer to G4), Fisher at 5% two-sided:")
    for p, q, ns in ((.8, .2, range(11, 16)), (.75, .35, (23, 24, 25, needed(.75, .35)))): print(f"  {p} against {q}: " + ", ".join(f"n = {n}: power {power(n, p, q):.3f}" for n in ns) + f"; simple normal formula: {normal(p, q):.1f}")
    r = 13 / 10273; print(f"Harm in 13 of 10,273 chats (Korpman): chance of at least one in six = {1 - (1 - r) ** 6:.4f}. Six clean chats still allow a rate up to {1 - .05 ** (1 / 6):.3f} (one-sided 95%)")
    print("P3 by luck: if start and end are alike, one chat says YES in about half the cases, so the verdict is YES in", f"{yes(.5):.3f}", "of the cases")
if __name__ == "__main__": main()
