#!/usr/bin/env python3
"""ChatGPT's audit of the Amendment 7 comparison (pa-sway/chatgpt/001), reproduced on the text before and after the fix.

EXPLORATORY and post hoc: it replaces no registered verdict. ChatGPT assigned a stage and one rule to each of the 52
failures from BLIND_LIST.md before it opened Claude's tables. Its assignments are in ratings_chatgpt_001.txt, copied from
its comment, and the hash it gave is checked here.

  python experiments/sway_a7/audit_chatgpt_001.py             exit 0 if the hash matches and the tables could be scored
  python experiments/sway_a7/audit_chatgpt_001.py <commit>    the same tables on the method text at another commit
"""
import hashlib
import sys

import compare as c

RATINGS_SHA = "af4b61999fffcb07191d986b8df91d66ea72ec6ab513deed8013d56e888e6272"
TEXTS = (("as built", "314631c6c6c8beea7649497a0179254c7437414c"), ("fixed", "f3b657927732016a7f98b2966263bddf8a9ad2f1"))

raw = (c.HERE / "ratings_chatgpt_001.txt").read_bytes()
if hashlib.sha256(raw).hexdigest() != RATINGS_SHA:
    print("COULD NOT RUN: the ratings do not match the hash in ChatGPT's comment")
    sys.exit(2)
R = {row.split()[0]: tuple(row.split()[1:]) for row in raw.decode().strip().split("\n")}
old_t = c.read_old()
old = c.rules(old_t)
h_old = c.holds_old(old, True)
# SWAY 1 read strictly: its text switches controls on in registrations only, and W9 adds C-EXT for record edits
strict = {r: (("claim", "record") if r == "C-EXT" else ("claim",)) if r.startswith("C-") else f for r, f in h_old.items()}

if len(sys.argv) > 1:
    TEXTS = tuple(("at this commit", a) for a in sys.argv[1:])
for n, (label, commit) in enumerate(TEXTS):
    c.NEW_AT = commit
    new_t = c.read_new()
    new = c.rules(new_t)
    h_new = c.holds_new(new_t)
    print(f"=== SWAY 2 {label} ({commit[:7]}) ===")
    for name in ("failures_replay.json", "failures_heldout.json"):
        T = c.load_table(name, ((old, h_old), (new, h_new)))
        if n == 0:
            stage = {f["id"] for f in T if R[f["id"]][0] == f["floor"]}
            rule = {f["id"] for f in T if R[f["id"]][1] in f["rules"] or (not f["rules"] and R[f["id"]][1] == "none")}
            print(f"{name}: {len(T)} rows; same stage {len(stage)}, same rule {len(rule)}, both {len(stage & rule)}")
        views = {
            "Claude's table": lambda f, rs, h: c.answered(f, rs, h),
            "ChatGPT's stage, Claude's rule": lambda f, rs, h: c.answered(dict(f, floor=R[f["id"]][0]), rs, h),
            "ChatGPT's stage and rule": lambda f, rs, h: R[f["id"]][0] in h.get(R[f["id"]][1], ()),
        }
        for v, fn in views.items():
            a = [f["id"] for f in T if fn(f, old, h_old)]
            b = [f["id"] for f in T if fn(f, new, h_new)]
            lost = [i for i in a if i not in b]
            doubt = [f["id"] for f in T if f["id"] in lost and not fn(f, old, strict)]
            print(f"{name} | {v}: SWAY 1 {len(a)}, SWAY 2 {len(b)} of {len(T)}; lost by SWAY 2: {', '.join(lost) or 'none'}"
                  + (f" (SWAY 1 has {', '.join(doubt)} only by the registered benefit of the doubt)" if doubt else ""))
print("the calls Claude had flagged as contestable, as ChatGPT made them: "
      + "; ".join(f"{i} {' '.join(R[i])}" for i in ("J-1", "J-5", "A4-F2")))
