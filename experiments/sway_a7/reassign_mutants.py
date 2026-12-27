#!/usr/bin/env python3
"""Move every rule to every other floor, consistently, and see whether the lint notices (Amendment 7, final review item 4).

A consistent move changes METHOD.md's index, its floors table and the excerpt in CLAUDE.md together, so no two copies
disagree. That is how a rule could leave the gate, or the base, without any mismatch to catch. In memory only.

  python experiments/sway_a7/reassign_mutants.py      exit 0 if every move is reported, else 1
"""
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
import method_lint as L  # noqa: E402

text, raw = L.load_tree()
base = L.check(text, raw)
if base:
    print("COULD NOT RUN: the tree has violations")
    sys.exit(2)
index = L.table_rows(L.block(text["METHOD.md"], "index"))
floors = sorted(L.HOLDS)
caught, survived = 0, []
for rid, force, title, now in index:
    for to in floors:
        if to == now:
            continue
        t = dict(text)
        old_row, new_row = f"| {rid} | {force} | {title} | {now} |", f"| {rid} | {force} | {title} | {to} |"
        for f in ("METHOD.md", "CLAUDE.md"):
            if t[f].count(old_row) != 1:
                print(f"COULD NOT RUN: {rid} has no single index row in {f}")
                sys.exit(2)
            t[f] = t[f].replace(old_row, new_row)
        lines = t["METHOD.md"].split("\n")
        for i, line in enumerate(lines):
            m = re.match(r"\| \*\*[^|]+\*\* \| [^|]+ \| `([^`]+)`.*\| ([^|]+) \|$", line)
            if not m:
                continue
            ids = [x.strip() for x in m.group(2).split(",")]
            if m.group(1) == now:
                ids.remove(rid)
            elif m.group(1) == to:
                ids.append(rid)
            else:
                continue
            lines[i] = line[:line.rindex("| ", 0, len(line) - 2)] + f"| {', '.join(ids)} |"
        t["METHOD.md"] = "\n".join(lines)
        errs = L.check(t, raw)
        if any(e.startswith(("EXCERPT", "INDEX")) or "the floors table says" in e for e in errs):
            print(f"COULD NOT RUN: the move of {rid} to {to} was not consistent: {errs[:2]}")
            sys.exit(2)
        if any(e.startswith("FLOOR") for e in errs):  # not TEXT: that one reports every change, whatever it is (MC-029)
            caught += 1
        else:
            survived.append((rid, now, to))
print(f"consistent moves tried {caught + len(survived)} ({len(index)} rules, {len(floors) - 1} other floors each)")
print(f"reported by the lint's floor checks {caught}, not noticed {len(survived)}")
if survived:
    left = sorted({r for r, now, to in survived if now == "claiming" and to in ("exploring", "upkeep")})
    print(f"rules that could leave the gate unseen: {', '.join(left) or 'none'}")
sys.exit(1 if survived else 0)
