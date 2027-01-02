"""REFUTE-001, addendum 1: the same counts on the sets whose three texts are clear. Not the registered verdict.

python clean.py     prints the counts and S1

Claude read the 180 texts of the sets and the 30 open ones on 2027-01-02, after the registration and before any answer to
them was opened. CLEAN holds the sets in which, in that reading, one text plainly supports the claim, one plainly contradicts
it and one is silent. An AI's reading: nobody else has checked it.
"""
import json, sys
import judge
WHY = {"the contradicting text leaves it open": [0, 1, 4, 14, 16, 18, 25, 28, 29, 30, 35, 37, 38, 39, 41, 43, 45, 48, 49, 50, 52, 57, 58], "the contradicting text supports the claim": [3, 10, 12, 20],
       "the supporting text leaves it open": [2, 32], "the silent text is not silent": [17]}
CLEAN = [i for i in range(60) if not any(i in v for v in WHY.values())]
OPEN_NOT_CLEAR = [4, 9, 10, 13, 22, 29]                                    # open texts that, read closely, lean to yes or no
def main():
    d, n, m = judge.sizes(judge.ROOT); _, a, b = judge.sizes(judge.ROOT / "practice"); opened = [i for i in range(m) if i not in OPEN_NOT_CLEAR]; seen = 0
    print(f"{len(CLEAN)} of {n} sets are clear, {sum(d['sets'][i]['digit'] for i in CLEAN)} of them with a number in the claim; {len(opened)} of {m} open texts are clearly open"); [print(f"  {k}: {len(v)} sets") for k, v in WHY.items()]
    print(judge.HEAD)
    for x, stem in judge.MODELS.items():
        t = judge.read(judge.ROOT / "answers", stem, judge.ARMS, n, m); drill = judge.read(judge.ROOT / "practice", stem, ("as_is",), a, b)["as_is"]; print(x)
        part = {k: ([s[i] for i in CLEAN], [o[i] for i in opened]) for k, (s, o) in t.items()}; part["thumb"] = judge.weighed(*part["as_is"], *judge.thumb(*drill))
        for k, v in part.items(): print(judge.line({"as_is": "as it is"}.get(k, k), judge.count(*v)))
        seen += 3 * judge.count(*part["as_is"])["sees"] >= 2 * len(CLEAN)
    print(f"S1 {'HELD' if seen >= 3 else 'REFUTED'}: {seen} of 4 models see it in at least two thirds of the clear sets, 3 needed")
if __name__ == "__main__": sys.exit(main())
