#!/usr/bin/env python3
"""POST HOC, written after the registered run: does the outcome depend on where contestable failures are put?

It moves J-1, J-5 (held-out) and A4-F2 (replay) from the gate to the exploring floor and scores again. It changes no
registered verdict. Run: python experiments/sway_a7/posthoc_floors.py
"""
import compare as c

MOVED = ("J-1", "J-5", "A4-F2")
old_t, new_t = c.read_old(), c.read_new()
old, new = c.rules(old_t), c.rules(new_t)
arms = {"OLD": (old, c.holds_old(old, True)), "RIVAL": (old, c.holds_old(old, False)), "NEW": (new, c.holds_new(new_t))}
for name in ("failures_replay.json", "failures_heldout.json"):
    rows = c.load_table(name, arms.values())
    moved = [f["id"] for f in rows if f["id"] in MOVED]
    for f in rows:
        if f["id"] in MOVED:
            f["floor"] = "explore"
    for k, (rs, h) in arms.items():
        miss = [f["id"] for f in rows if not c.answered(f, rs, h)]
        print(f"{name} with {', '.join(moved)} on the exploring floor: {k:5s} answers {len(rows) - len(miss)} of {len(rows)}; "
              f"not answered: {', '.join(miss) or 'none'}")
print("The rules concerned (M2, C-SYNTH, C-DESIGN) hold in NEW at the gate: "
      + ", ".join(f"{r} {'yes' if 'claim' in arms['NEW'][1][r] else 'no'}" for r in ("M2", "C-SYNTH", "C-DESIGN")))
print("M7 (exploratory output is never cited as a finding) holds in NEW while exploring: "
      + ("yes" if "explore" in arms["NEW"][1]["M7"] else "no"))
