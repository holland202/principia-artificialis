"""SEEDS-010: the step that called moved rows the same. It broke three times and was dropped on 2026-12-26. new_seeds.py does not use it.

Kept only so that the recorded outcomes of SEEDS-008 and SEEDS-009 can be reproduced. Do not use it for anything else.
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "seeds_001"))
import new_seeds as T  # noqa: E402
from new_seeds import NAME, WORDS, plain  # noqa: E402


def only_rows(record, text):
    """True if whole rows changed places and nothing else (SEEDS-009): both sides hold the same rows, and every row that is out of place
    holds one claim's name, found nowhere else in its text, and a verdict word that is known."""
    sides = [[(rest, tuple(WORDS.findall(line)), tuple(NAME.findall(line))) for line, rest in plain(t)] for t in (record, text)]
    if sorted(sides[0]) != sorted(sides[1]):
        return False
    apart = [pair for pair in zip(*sides) if pair[0] != pair[1]]
    names = [[n for row in side for n in row[2]] for side in sides]
    return bool(apart) and all(row[1] and len(row[2]) == 1 and names[i].count(row[2][0]) == 1 for pair in apart for i, row in enumerate(pair))


def judge(name, record, code, text, stopped):
    """T.judge() as it was with the step."""
    kind, show = T.classify(name, record, code, text, stopped)
    a, b = T.by_name(record), T.by_name(text)
    named = kind == "SAME VERDICTS" and any(c in b and a[c] != b[c] for c in a)
    if kind in ("SAME VERDICTS", "VERDICT CHANGED") and not named and only_rows(record, text):
        return "SAME VERDICTS", "rows changed places"
    return T.compared(name, record, code, text, stopped)
