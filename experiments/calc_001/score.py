#!/usr/bin/env python3
"""CALC-001, step 2: score the stored tries. Standard library only; no model needed.

  python score.py               exit 0 if the outcome is the recorded one, 1 if not, 2 if the data cannot be judged
  python score.py --sabotage    the calculator's verdicts are dealt out blindly first: must exit 1
  python score.py --planted     a made-up checker that rejects half of the wrong tries: the verdict must be MORE (exit 0)
  python score.py FILE          any other file of tries, without predictions
Claude (Anthropic, Opus 5.6) at Chad Holland's direction. SELF-TESTED only.
"""
import gzip
import hashlib
import json
import math
import random
import sys
import zlib
from itertools import combinations
from pathlib import Path

import arms as A

DATA = Path(__file__).resolve().parent.parent.parent / "results" / "calc_001" / "tries.jsonl.gz"
FIRST, LAST, TRIES, MARGIN = 560, 1159, 8, 0.03
RECORDED = ([True, True, True, False, False, True, True], "3b9b10f7798521ea6709b6a6722a61ed6855c572d4f020dc0493542888fddbc9")


def cannot(why):
    print(f"CANNOT BE JUDGED: {why}")
    sys.exit(2)


def load(path, registered):
    """The tries, or exit 2. A file that cannot be read says nothing about the calculator (corrected 2026-12-27, found by ChatGPT)."""
    try:
        return read(path, registered)
    except (OSError, EOFError, zlib.error, ValueError, KeyError, TypeError, AttributeError, OverflowError) as e:
        cannot(f"the tries cannot be read: {type(e).__name__}: {str(e)[:120]}")


def read(path, registered):
    raw = (gzip.open if str(path).endswith(".gz") else open)(path, "rb").read()
    rows = [json.loads(line) for line in raw.decode().splitlines()]
    if registered and [r.get("line") for r in rows] != list(range(FIRST, LAST + 1)):
        cannot("the lines are not the registered ones, once each and in order")
    if not rows or any(len(r.get("tries", [])) != len(rows[0]["tries"]) or not r["tries"] or not r.get("key") for r in rows):
        cannot("a question lacks tries or a key")
    if registered and len(rows[0]["tries"]) != TRIES:
        cannot(f"there are not {TRIES} tries")
    for r in rows:  # "false" is not False, and Python would take it for a finished try (corrected 2026-12-27, found by ChatGPT)
        if type(r["key"]) is not str or any(type(t["finished"]) is not bool or type(t["text"]) is not str or type(t["tokens"]) is not int
                                            or t["tokens"] < 0 for t in r["tries"]):
            cannot("a key or a try has a value of the wrong kind")
    out = []
    for r in rows:
        x = float(r["key"])
        key = str(int(x)) if x == int(x) else repr(x)
        said = [A.final(t["text"]) if t["finished"] else None for t in r["tries"]]  # an unfinished try has no answer
        out.append({"line": r["line"], "key": key, "said": said, "ok": [A.accepts(t["text"]) for t in r["tries"]],
                    "sums": [len(A.sums(t["text"])) for t in r["tries"]], "text": [t["text"] for t in r["tries"]],
                    "tokens": sum(t["tokens"] for t in r["tries"])})
    return out, hashlib.sha256(raw).hexdigest()


def right(q, allowed=None):
    return A.vote(q["said"], allowed) == q["key"]


def kept(q):
    return {i for i, ok in enumerate(q["ok"]) if ok}


def bound(k, n, upper, tail=0.0125):
    """Clopper-Pearson bound on a rate, by bisection."""
    if (k == n and upper) or (k == 0 and not upper):
        return float(upper)
    def cdf(j, p):
        return sum(math.exp(math.lgamma(n + 1) - math.lgamma(i + 1) - math.lgamma(n - i + 1) + i * math.log(p) + (n - i) * math.log(1 - p))
                   for i in range(j + 1))
    lo, hi = 0.0, 1.0
    for _ in range(50):
        mid = (lo + hi) / 2
        t = cdf(k, mid) if upper else 1 - cdf(k - 1, mid)
        lo, hi = (mid, hi) if (t > tail) == upper else (lo, mid)
    return (lo + hi) / 2


def blind(q):
    """The chance that the vote is right when the calculator's verdicts are dealt out blindly: over every way to deal them."""
    deals = list(combinations(range(len(q["said"])), len(kept(q))))
    return sum(right(q, set(d)) for d in deals) / len(deals)


def at_least(chances, seen):
    """Exact chance of `seen` or more successes when question i succeeds with chances[i]."""
    dist = [1.0]
    for p in chances:
        dist = [(dist[j] if j < len(dist) else 0) * (1 - p) + (dist[j - 1] * p if j else 0) for j in range(len(dist) + 1)]
    return min(1.0, math.fsum(dist[seen:]))


def over(q, m, asked):
    """The chance that a vote over m of the tries is right, over every way to take them."""
    ways = list(combinations(range(len(q["said"])), m))
    return sum(A.vote([q["said"][i] for i in w], {j for j, i in enumerate(w) if q["ok"][i]} if asked else None) == q["key"]
               for w in ways) / len(ways)


def compare(new, old):
    """Paired and exact. MORE: the new one wins more often than a coin would. NOT MORE: any gain is below the margin."""
    n = len(new)
    b, c = sum(x and not y for x, y in zip(new, old)), sum(y and not x for x, y in zip(new, old))
    p = sum(math.comb(b + c, j) for j in range(b, b + c + 1)) / 2 ** (b + c)
    low, high = bound(b, n, False) - bound(c, n, True), bound(b, n, True) - bound(c, n, False)
    verdict = "MORE" if p <= 0.025 else "NOT MORE" if high < MARGIN else "UNDECIDED"
    return {"won": b, "lost": c, "gain": (b - c) / n, "low": low, "high": high, "p": p, "verdict": verdict}


def main(argv):
    flag = next((a for a in argv if a.startswith("--")), None)
    path = next((a for a in argv if not a.startswith("--")), None)
    if flag not in (None, "--sabotage", "--planted") or len(argv) > 1:
        print(__doc__)
        return 2
    Q, sha = load(path or DATA, registered=path is None)
    n, k, rng = len(Q), len(Q[0]["said"]), random.Random(1)
    if flag == "--sabotage":
        for q in Q:
            rng.shuffle(q["ok"])
    if flag == "--planted":
        for q in Q:
            q["ok"] = [a == q["key"] or rng.random() < 0.5 for a in q["said"]]
    print(f"questions {n}, tries {k} each, {sum(q['tokens'] for q in Q):,} tokens; data sha256 {sha[:16]}")

    good = [(q, i) for q in Q for i in range(k) if q["said"][i] == q["key"]]
    wrong = [(q, i) for q in Q for i in range(k) if q["said"][i] is not None and q["said"][i] != q["key"]]
    none = n * k - len(good) - len(wrong)
    reject = lambda pairs: sum(not q["ok"][i] for q, i in pairs) / max(1, len(pairs))
    print(f"tries: right {len(good)}, wrong {len(wrong)}, no answer {none}; written sums checked {sum(sum(q['sums']) for q in Q):,}")
    print(f"the calculator rejects {reject(good):.1%} of the right tries and {reject(wrong):.1%} of the wrong ones")

    vote, calc = [right(q) for q in Q], [right(q, kept(q)) for q in Q]
    chances = [blind(q) for q in Q]
    one, room = len(good) / (n * k), sum(q["key"] in q["said"] for q in Q) / n
    V, C, P, p_deal = sum(vote) / n, sum(calc) / n, math.fsum(chances) / n, at_least(chances, sum(calc))
    print("\nright answers")
    for name, x in (("one try", one), ("vote", V), ("vote, random rejections (placebo)", P), ("vote, calculator", C), ("a perfect checker", room)):
        print(f"  {name:34s} {x:.1%}")
    r = compare(calc, vote)
    print(f"\ncalculator against vote: won {r['won']}, lost {r['lost']}; gain {100 * r['gain']:+.1f} points, "
          f"interval {100 * r['low']:+.1f} to {100 * r['high']:+.1f}; p {r['p']:.4f}: {r['verdict']}")
    print(f"calculator against placebo: {100 * (C - P):+.1f} points; exact chance that blind rejections do as well: {p_deal:.2g}")
    share = (C - V) / (room - V) if room > V else 0.0
    print(f"of the {100 * (room - V):.1f} points between the vote and a perfect checker, the calculator closes {share:.0%}")
    half = k // 2
    v4, c4 = (math.fsum(over(q, half, asked) for q in Q) / n for asked in (False, True))
    print(f"with only {half} of the {k} tries: vote {v4:.1%}, with the calculator {c4:.1%}")
    if path:
        return 0
    if flag == "--planted":
        print("PLANTED CHECKER: " + ("seen" if r["verdict"] == "MORE" else "NOT SEEN, so this set could not show a gain"))
        return 0 if r["verdict"] == "MORE" else 1
    finished = 1 - none / (n * k)
    for name, ok in (("at least 85% of the tries have an answer", finished >= 0.85), ("one try is right 15% to 60% of the time", 0.15 <= one <= 0.6),
                     ("the calculator rejects at most 5% of the right tries", flag == "--sabotage" or reject(good) <= 0.05)):
        print(f"gate: {name}: {'ok' if ok else 'FAILED'}")
        if not ok:
            cannot("a gate failed")
    print()
    held = []
    for name, ok in (
            ("P1 the calculator beats the vote (verdict MORE)", r["verdict"] == "MORE"),
            ("P2 by less than 3 points", 0 < r["gain"] < MARGIN),
            ("P3 it beats blind rejections, chance at most 0.01", p_deal <= 0.01),
            ("P4 blind rejections cost the vote at least half a point", V - P >= 0.005),
            ("P5 it adds less to 8 tries than to 4", C - V < c4 - v4),
            ("P6 it rejects fewer than 40% of the wrong tries", reject(wrong) < 0.4),
            ("P7 doubling the tries is worth more: the vote over 8 beats the calculator over 4", V > c4)):
        held.append(bool(ok))
        print(f"{'HELD   ' if ok else 'REFUTED'} {name}")
    digest = hashlib.sha256(json.dumps([sha, held, r["won"], r["lost"], *(round(x, 6) for x in (one, V, P, C, room, v4, c4, p_deal))]).encode()).hexdigest()
    print(f"VERDICT {sum(held)} of {len(held)} as registered\nDIGEST {digest}")
    if RECORDED is None:
        print("nothing is recorded yet")
        return 1
    return 0 if RECORDED == (held, digest) else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
