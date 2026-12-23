#!/usr/bin/env python3
"""PA-COVERUP-002, after the registered run (EXPLORATORY): how often does version 2 say "cannot tell" about an honest log?

  python experiments/pa_coverup_002/noise.py

Three ways to end an audit, 2,000 honest random histories each, witness clock off by -1, 0 or +1 minute:
  a  the period ends at a random entry's minute, heads noted at random times (as in Q1)
  b  the same, plus one head noted at the very end of the period
  c  one head at the end, and the period ends in a quiet minute: no entry within 2 minutes before it or after it
EXPECTED was typed before the first run. exit 0: inside the expected ranges, no finding on any honest log | 1: not
Written by Claude (Anthropic, Opus 5.6).
"""
import random
import sys
from collections import Counter

import harness2 as H2
from harness import chain, flows_of, honest

SEEDS = 2000
EXPECTED = {"a": (0.90, 1.00), "b": (0.05, 0.20), "c": (0.00, 0.01)}  # share of honest histories with an open question


def main():
    good = True
    for how, (low, high) in EXPECTED.items():
        counts, used, findings = Counter(), 0, 0
        for seed in range(SEEDS):
            rng = random.Random(f"noise-{seed}")
            h, drift = H2.squeeze(rng, honest(rng)[0]), rng.choice((-1, 0, 1))
            times = {e["t"] for e in h}
            if how == "c":
                ends = [t for t in range(4, h[-1]["t"]) if not any(t + d in times for d in (-2, -1, 0, 1, 2))]
            else:
                ends = [t for t in sorted(times) if t >= 2]
            if not ends:
                continue  # this history has no quiet minute
            used += 1
            end, digests = rng.choice(ends), chain(h)
            seen = [{**f, "t": f["t"] + drift} for f in flows_of(h) if 0 <= f["t"] + drift <= end]
            heads = [] if how == "c" else H2.noted(rng, h, digests, drift, end)
            if how != "a":
                heads.append(H2.mark(end, digests, sum(e["t"] <= end for e in h)))
                heads.sort(key=lambda x: (x["t"], x["count"]))
            r = H2.REAL.review(h, digests, H2.feed_of(seen, heads, end, "s"), "s", 0, end)
            findings += bool(r["findings"])
            counts["any"] += bool(r["cannot_tell"])
            counts.update(r["cannot_tell"])
        share = counts.pop("any", 0) / used
        ok = low <= share <= high and findings == 0
        good = good and ok
        print(f"{how}  {used} honest histories: findings {findings}; an open question on {share:.1%}"
              f" ({', '.join(f'{k} {n}' for k, n in sorted(counts.items())) or 'none'})  [{'as expected' if ok else 'NOT as expected'}]")
    print(f"\nNOISE {'as expected' if good else 'NOT as expected'} (EXPLORATORY)")
    return 0 if good else 1


if __name__ == "__main__":
    sys.exit(main())
