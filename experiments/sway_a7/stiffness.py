#!/usr/bin/env python3
"""Where is SWAY stiff? Counts from this repository's own record (exploratory; decides nothing).

  python experiments/sway_a7/stiffness.py      reads the history of `main` at 7201267; needs a full clone (exit 2 if not)
"""
import collections
import json
import re
import statistics
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
AT = "7201267efcd1d3b38bd524c350d7cd38a28bd211"


def git(*args):
    r = subprocess.run(["git", "-C", str(HERE), *args], capture_output=True)
    if r.returncode:
        print("COULD NOT RUN: needs the full history")
        sys.exit(2)
    return r.stdout.decode("utf-8", "replace")


top = git("rev-parse", "--show-toplevel").strip()
tree = git("-C", top, "ls-tree", "-r", "--name-only", AT).strip().split("\n")
plans = [f for f in tree if re.search(r"(?i)(prereg|registration)[^/]*\.md$", f) and "DRAFT" not in f.upper()]
words = []
for f in plans:  # as first committed, so later amendments do not count
    first = git("-C", top, "log", AT, "--no-merges", "--diff-filter=A", "--format=%H", "--", f).strip().split("\n")[-1]
    if first:
        words.append(len(git("-C", top, "show", f"{first}:{f}").split()))
print(f"registration files, as first committed: {len(words)}; words: shortest {min(words)}, "
      f"median {statistics.median(words):.0f}, longest {max(words)}; under 500 words: {sum(w < 500 for w in words)}")
index = re.search(r"canonical:index -->\n(.*?)\n<!--", (HERE.parent.parent / "METHOD.md").read_text(encoding="utf-8"), re.S)
rules = [row.split("|")[1].strip() for row in index.group(1).split("\n")[2:]]
used, n = collections.Counter(), 0
for name in ("failures_replay.json", "failures_heldout.json"):
    for x in json.loads((HERE / name).read_text(encoding="utf-8"))["failures"]:
        n += 1
        used.update(x["rules"])
never = [r for r in rules if r not in used]
print(f"rules: {len(rules)}; named as the answer to at least one of the {n} recorded failures: {len(rules) - len(never)}; "
      f"to none: {len(never)} ({', '.join(never)})")
print("a rule that prevents a failure leaves no trace here, so 'none' is a question, not a verdict")
