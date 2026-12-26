#!/usr/bin/env python3
"""CALC-001, the next idea tried on PRACTICE questions only: does a try use every number that the question gives? EXPLORATORY.

  python next_idea.py TRAIN.JSONL      GSM8K's train.jsonl (OpenAI, MIT); reads results/calc_001/practice.jsonl.gz, no test question
A checker of the plan, as cheap as the calculator: a try is rejected when a number of the question is missing from it.
"""
import json
import math
import re
import sys

import arms as A
import score as S

if len(sys.argv) != 2:
    sys.exit(__doc__)
with open(sys.argv[1], encoding="utf-8") as f:
    asked = [json.loads(line)["question"] for line in f]
Q, _ = S.load(S.DATA.parent / "practice.jsonl.gz", registered=False)
n = len(Q)


def numbers(text):
    return {float(x.replace(",", "").rstrip(".")) for x in re.findall(A.NUMBER, text)}


def show(name, verdicts):
    B = [{**q, "ok": ok} for q, ok in zip(Q, verdicts)]
    pairs = [(a == q["key"], ok) for q in B for a, ok in zip(q["said"], q["ok"]) if a is not None]
    good, bad = [ok for r, ok in pairs if r], [ok for r, ok in pairs if not r]
    vote, new = [S.right(q) for q in B], [S.right(q, S.kept(q)) for q in B]
    r = S.compare(new, vote)
    print(f"{name:34s} rejects {1 - sum(good) / len(good):5.1%} of the right and {1 - sum(bad) / len(bad):5.1%} of the wrong tries; "
          f"right answers {sum(new) / n:.1%} (vote {sum(vote) / n:.1%}, placebo {math.fsum(map(S.blind, B)) / n:.1%}); won {r['won']}, lost {r['lost']}")


calc = [q["ok"] for q in Q]
uses = [[numbers(asked[q["line"]]) <= numbers(t) for t in q["text"]] for q in Q]
print(f"{n} practice questions, {len(Q[0]['said'])} tries each")
show("calculator", calc)
show("uses every number", uses)
show("both", [[a and b for a, b in zip(x, y)] for x, y in zip(calc, uses)])
