#!/usr/bin/env python3
"""CALC-001: the calculator, and three ways to pick one answer from the same tries. Standard library only.

vote        the most frequent answer; a tie goes to the one that came first
calculator  the same vote among the tries in which no written sum is wrong; if none is left, among all
placebo     the same vote among as many tries, but picked at random: the calculator's verdicts, dealt out blindly
Claude (Anthropic, Opus 5.6) at Chad Holland's direction. SELF-TESTED only.
"""
import ast
import operator
import re
from collections import Counter

OPS = {ast.Add: operator.add, ast.Sub: operator.sub, ast.Mult: operator.mul, ast.Div: operator.truediv}
NUMBER = r"\d[\d,]*(?:\.\d+)?|\.\d+"


def value(expression):
    """(value, number of operations) of a plain sum, or None if it is not one."""
    def walk(n):
        if isinstance(n, ast.Constant) and type(n.value) in (int, float):
            return n.value, 0
        if isinstance(n, ast.UnaryOp) and isinstance(n.op, ast.USub):
            v, k = walk(n.operand)
            return -v, k
        if isinstance(n, ast.BinOp) and type(n.op) in OPS:
            (a, i), (b, j) = walk(n.left), walk(n.right)
            return OPS[type(n.op)](a, b), i + j + 1
        raise ValueError
    try:
        return walk(ast.parse(expression.strip(), mode="eval").body)
    except (ValueError, SyntaxError, ZeroDivisionError, OverflowError, RecursionError, MemoryError):
        return None


def plain(side):
    """One side of an equation without currency signs, thousands commas and unit words; None if it holds an unknown."""
    s = side.replace("×", "*").replace("÷", "/").replace("−", "-").replace("–", "-").replace("\\times", "*").replace("\\div", "/")
    s = re.sub(r"\\text\{[^{}]*\}", " ", s)
    s = re.sub(r"\\d?frac\{([^{}]*)\}\{([^{}]*)\}", r"((\1)/(\2))", s)
    s = re.sub(r"\\[()\[\]]|\\[,;! ]|\\(?=\$|%)|\*\*|`", " ", s)  # what LaTeX and Markdown put around a sum
    s = re.sub(r"(?<=[\d)%])\s*[xX]\s*(?=[\d($])|(?<=[A-Za-z])\s+[xX]\s+(?=[\d($])", " * ", s)  # 3 x 4, 3 boxes x 4
    s = re.sub(r"(?<=\d),(?=\d{3}\b)", "", s).replace("$", "")
    s = re.sub(rf"({NUMBER})\s*%", r"(\1/100)", s)
    if re.search(r"(?<![A-Za-z])[A-Za-z](?![A-Za-z])", s):  # a single letter: an unknown, not a unit
        return None
    s = re.sub(r"\([^()\d]*\)", "", s)                       # a remark in brackets
    s = re.sub(r"/\s*(?=[A-Za-z])", " ", s)                  # "/box" is a unit, not a division
    s = re.sub(r"[A-Za-z][A-Za-z'’-]*", " ", s)               # units and other words
    return s.strip().rstrip(".,;:").strip()


def last_sum(side):
    """The sum that ends a side: '2 years ago she tried 2 * 25' has lost its words by now and reads '2 2 * 25'."""
    parts = side.split()
    for i in range(len(parts)):
        if i and parts[i - 1][-1] in "+-*/(":
            return None  # what comes before belongs to the sum, so it cannot be read
        got = value(" ".join(parts[i:]))
        if got and got[1]:
            return " ".join(parts[i:]), got[0]
    return None


def sums(text):
    """Every written sum that can be checked, as (left side, shown result, is it right?)."""
    found = []
    for line in text.split("\n"):
        sides = [plain(s) for s in line.split("=")]
        for left, right in zip(sides, sides[1:]):
            if not left or not right:
                continue
            a, b = last_sum(left), value(right)
            if a is None:
                continue
            left, worth = a
            if b is None or b[1] == 0:  # a result: right when it is the value rounded to the digits shown
                shown = re.match(rf"-?\s*(?:{NUMBER})(?!\s*[-+*/\d])", right)
                if not shown:
                    continue
                shown = shown.group().replace(" ", "")
                if "," in shown:  # a comma in the wrong place, as in 1,5120: not a readable number (deviation 1)
                    continue
                digits, gap = len(shown.partition(".")[2]), abs(worth - float(shown))
                found.append((left, shown, gap < 1e-9 or gap < 0.5 * 10 ** -digits - 1e-9))
            else:  # another sum, as in 20 * (1 - 30%) = 20 * 0.7 = 14
                found.append((left, repr(b[0]), abs(worth - b[0]) < 1e-6 * max(1, abs(worth))))
    return found


def accepts(text):
    """The calculator: no written sum is wrong. It never sees the question or the key. Nothing to check means accepted."""
    return all(ok for _, _, ok in sums(text))


def final(text):
    """The answer a try gives: the number after 'answer is', else the last sum's result, else none."""
    said = re.findall(rf"answer is[^\d\-]*(-?\s*(?:{NUMBER}))", text)
    if said:
        got = said[-1]
    elif sums(text):
        got = sums(text)[-1][1]
    else:
        return None
    x = float(got.replace(",", "").replace(" ", ""))
    return str(int(x)) if x == int(x) else repr(x)


def vote(answers, allowed=None):
    """The most frequent answer among the allowed tries; ties go to the first. None is no vote."""
    pool = [a for i, a in enumerate(answers) if a is not None and (allowed is None or i in allowed)]
    if not pool:
        return vote(answers) if allowed is not None else None
    n = Counter(pool)
    return max(n, key=lambda a: (n[a], -pool.index(a)))
