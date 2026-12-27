#!/usr/bin/env python3
"""How much can A7-P6 show? Counts from this repository's own history, and exact chances. P6 itself is not changed.

  python experiments/sway_a7/p6_review.py      reads the history of `main` at 7201267; needs a full clone (exit 2 if not)
"""
import math
import re
import statistics
import subprocess
import sys
from datetime import datetime
from fractions import Fraction

AT = "7201267efcd1d3b38bd524c350d7cd38a28bd211"


def log(*args):
    r = subprocess.run(["git", "log", AT, "--no-merges", *args], capture_output=True, text=True)
    if r.returncode or not r.stdout.strip():
        print("COULD NOT RUN: needs the full history")
        sys.exit(2)
    return r.stdout.strip().split("\n")


rows = [line.split("\t", 2) for line in log("--format=%aI%x09%h%x09%s")]
regs = sorted(datetime.fromisoformat(d) for d, h, s in rows if "REGISTRATION" in s)  # the subject W2 asks for
print(f"registrations on main at {AT[:7]}, by the subject W2 asks for: {len(regs)}, "
      f"{regs[0]:%Y-%m-%d} to {regs[-1]:%Y-%m-%d}")
for name, start in (("all", regs[0]), ("since 2026-12-01", datetime.fromisoformat("2026-12-01T00:00:00+00:00"))):
    some = [r for r in regs if r >= start]
    spans = [(some[i + 9] - some[i]).total_seconds() / 3600 for i in range(len(some) - 9)]
    print(f"hours for 10 registrations in a row, {name}: shortest {min(spans):.1f}, median {statistics.median(spans):.1f}, "
          f"longest {max(spans):.1f} ({len(some)} registrations)")
added = sorted({f for f in log("--diff-filter=A", "--name-only", "--format=") if re.search(r"RESULTS[^/]*\.md$", f)})
family = {}
for f in added:
    parts = f.split("/")
    name = parts[1] if parts[0] in ("experiments", "contributions") and len(parts) > 2 else parts[-1]
    family.setdefault(re.split(r"\d|RESULTS", name.upper().replace("_", "-"))[0].strip("-") or name, []).append(f)
capped = sum(min(3, len(v)) for v in family.values())
print(f"results files added on main in the same history: {len(added)}, from {len(family)} families; "
      f"{capped} when at most 3 per family count")
print("chance that 10 registrations show at least one slip, if each has the chance given:")
for p in (Fraction(1, 50), Fraction(1, 20), Fraction(1, 10), Fraction(1, 5)):
    print(f"  slip chance 1 in {p.denominator // p.numerator}: {float(1 - (1 - p) ** 10):.2f}")
print(f"10 clean ones rule out, at 95%, only a slip rate above {1 - 0.05 ** (1 / 10):.2f}")
for p in (Fraction(1, 10), Fraction(1, 20)):
    n = math.ceil(math.log(0.05) / math.log(1 - p))
    while (1 - p) ** (n - 1) <= Fraction(1, 20):
        n -= 1
    print(f"clean ones needed to rule out 1 in {p.denominator} at 95%: {n}")
