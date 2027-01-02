"""Do four small AI models share nine blind spots, or one habit? Counts it again from the public answers.

    python3 check_nine.py            one file, no NumPy, no account, no model. Downloads five small files (120 KB) if they are not here
    python3 check_nine.py --plant 4  first adds four made-up shared misses; the calculation has to notice them

misses.py finds the same by shuffling. This one computes the chances exactly.
Exploration, not registered. Written by Claude (Anthropic, Opus 5.6) on 2027-01-02. SELF-TESTED only.
"""
import hashlib, json, sys, urllib.request
from fractions import Fraction
from math import comb, prod
from pathlib import Path

FROM = "https://raw.githubusercontent.com/holland202/principia-artificialis/bbb4cfb/experiments/pair_003_evolution_projects/claude/nine_misses/inputs/"
CASES = ("cases.jsonl", "76714497fbd7c2fcf0307e49585b4ca304d38311675b754b9bdc1df2b8789e19")
MODELS = {"LFM2.5-1.2B": ("LFM2.5-1.2B-Instruct-Q4_K_M.jsonl", "39cd30d0bac4948da7105241dd45afd775f3264501904c0da9dbc3fd87c33d53"), "Qwen2.5-1.5B": ("qwen2.5-1.5b-instruct-q4_k_m.jsonl", "6b6124cadd0250b3fa1b37aa986ab13e4a9083b55fba0062f09f1a13c7426b6c"),
          "Qwen3.5-2B": ("Qwen_Qwen3.5-2B-Q4_K_M.jsonl", "ba54be27f5f86938b14b7c3b5c51c04d0a7e421ca5bef75d34e2a8346e736022"), "Qwen3.5-4B": ("Qwen_Qwen3.5-4B-Q4_K_M.jsonl", "1fc94bca4cbd5ece83585bd7732f4bf1ddefe1435e546758503e31ed7762c7e9")}

def rows(name, sha):
    """The lines of one file: from the folder inputs/ beside this program, else from GitHub. Another checksum than expected: stop."""
    here = Path(__file__).resolve().parent / "inputs" / name
    raw = here.read_bytes() if here.exists() else urllib.request.urlopen(FROM + name, timeout=60).read()
    if hashlib.sha256(raw).hexdigest() != sha: sys.exit(f"{name} is not the file that was counted. Stopped.")
    return [json.loads(l) for l in raw.decode("utf8").splitlines()]
def overlap(n, misses):
    """Chances that 0, 1, 2 ... of n cases are missed by all, if each model's misses fell on any cases with equal chance. Exact."""
    d = {misses[0]: Fraction(1)}
    for m in misses[1:]:
        e = {}
        for k, p in d.items():
            for j in range(min(k, m) + 1):
                if m - j <= n - k: e[j] = e.get(j, 0) + p * Fraction(comb(k, j) * comb(n - k, m - j), comb(n, m))
        d = e
    return d
def together(a, b):
    d = {}
    for i, p in a.items():
        for j, q in b.items(): d[i + j] = d.get(i + j, 0) + p * q
    return d
def mean(d): return sum(k * p for k, p in d.items())
def atleast(d, k): return sum(p for j, p in d.items() if j >= k)

def main():
    plant = int(sys.argv[sys.argv.index("--plant") + 1]) if "--plant" in sys.argv else 0
    right = {c["id"]: c["expected"] for c in rows(*CASES)}; said = {m: {r["id"]: r["pred"] for r in rows(*f) if r["rep"] == 0} for m, f in MODELS.items()}; n = len(right)
    missed = {m: {i for i in right if a[i] != right[i]} for m, a in said.items()}; shared = set.intersection(*missed.values())
    for i in sorted(set(right) - shared)[:plant]:
        for m in missed: missed[m].add(i)
    shared = set.intersection(*missed.values()); s = len(shared)
    print(f"{n} cases, {len(said)} models"); [print(f"  {m:<13} right {n - len(x)}") for m, x in missed.items()]
    print(f"REFUTED was the right answer {sum(v == 'REFUTED' for v in right.values()) * len(said)} times and was said {sum(a[i] == 'REFUTED' for a in said.values() for i in right)} times\n\nmissed by all four: {s}{f' (with {plant} made-up ones)' if plant else ''}")
    a = overlap(n, [len(x) for x in missed.values()]); print(f"1. if the misses had nothing to do with each other: {float(mean(a)):.2f} expected, chance of {s} or more {float(atleast(a, s)):.5f}")
    b = {0: Fraction(1)}
    for v in sorted(set(right.values())):
        g = [i for i in right if right[i] == v]; d = overlap(len(g), [len(x & set(g)) for x in missed.values()]); b = together(b, d); print(f"   right answer {v:<14} {len(g)} cases: {float(mean(d)):.2f} expected, {len(shared & set(g))} seen")
    print(f"2. the same, but only among cases with the same right answer: {float(mean(b)):.2f} expected, chance of {s} or more {float(atleast(b, s)):.4f}\n")
    print("The right answer alone is enough to explain the shared misses." if atleast(b, s) > Fraction(1, 20) else "The right answer alone does NOT explain the shared misses.", "(The line at 1 in 20 was drawn after seeing the data.)\n")
    for i in sorted(shared): print(f"  {i:<7} right: {right[i]:<14} said: {', '.join(x[i] for x in said.values())}")
if __name__ == "__main__": main()
