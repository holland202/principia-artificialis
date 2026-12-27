#!/usr/bin/env python3
"""CALC-001: twelve of the 88 questions where the winning wrong answer has no wrong sum, picked at random. EXPLORATORY.

  python read_plans.py TEST.JSONL      GSM8K's test.jsonl (OpenAI, MIT); prints question, key and one of the winning tries
"""
import json
import random
import sys

import arms as A
import score as S

if len(sys.argv) != 2:
    sys.exit(__doc__)
with open(sys.argv[1], encoding="utf-8") as f:
    asked = [json.loads(line) for line in f]
Q, _ = S.load(S.DATA, registered=True)
case = []
for q in Q:
    win = A.vote(q["said"])
    if win != q["key"] and q["key"] in q["said"] and all(ok for a, ok in zip(q["said"], q["ok"]) if a == win):
        case.append((q, win))
print(f"{len(case)} questions; twelve of them, picked with seed 1")
for q, win in (case[c] for c in sorted(random.Random(1).sample(range(len(case)), 12))):
    source = asked[q["line"]]
    assert source["answer"].split("####")[1].strip().replace(",", "") == q["key"], "another file or another numbering"
    print(f"\n--- test line {q['line']}, key {q['key']}, winner {win} with {q['said'].count(win)} tries, the right answer has {q['said'].count(q['key'])}")
    print("    asked: " + " ".join(source["question"].split()))
    print("\n".join("    " + x for x in q["text"][q["said"].index(win)].strip().split("\n") if x.strip()))
