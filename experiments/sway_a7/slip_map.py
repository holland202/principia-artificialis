#!/usr/bin/env python3
"""Where a slip can come from: the rules that hold at a stage in SWAY 1 and not in SWAY 2, read from the two texts.

  python experiments/sway_a7/slip_map.py      the working tree's METHOD.md against the archived SWAY 1

SWAY 1 gets the benefit of the doubt registered in Amendment 7: its triggered controls count at every stage.
"""
import compare as c

STAGE = {"explore": "while exploring", "claim": "at the gate", "record": "in record edits", "method": "in edits to the method"}
c.NEW_AT = None
old, new = c.rules(c.read_old()), c.rules(c.read_new())
in_1, in_2 = c.holds_old(old, True), c.holds_new(c.read_new())
for title, a, b in (("SWAY 1 holds it there, SWAY 2 does not (a slip can come from here)", in_1, in_2),
                    ("SWAY 2 holds it there, SWAY 1 does not (a reverse slip can)", in_2, in_1)):
    print(title)
    for s in c.FLOORS:
        only = [r for r in new if s in a[r] and s not in b[r]]
        print(f"  {STAGE[s]}: {', '.join(only) or 'none'}")
print("Texts that differ: " + ", ".join(r for r in new if c.norm(old[r][2]) != c.norm(new[r][2])))
