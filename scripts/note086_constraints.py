#!/usr/bin/env python3
"""Replay the exhaustive Note #086 comparison of two-way constraint solvers."""

import argparse
from collections import Counter
import hashlib
from itertools import product
import json
from typing import NamedTuple


DOMAIN = (0, 1, 2)
FULL_BUDGET = 6
SHORT_BUDGET = 5
EXPECTED_COUNTS = (156, 423, 144, 6)
RECORDED = (
    ("HELD", "HELD", "HELD", "HELD"),
    "38dd2bdb18a69ac01a1de6c94d9d6a81fd2c7ecf6e69e4def03fe15a9b3269ec",
)


class Finding(NamedTuple):
    status: str
    answer: int | None = None


NONE = Finding("NONE")
MULTIPLE = Finding("MULTIPLE")
UNVERIFIED = Finding("UNVERIFIED")
FIXTURES = (
    ("contradictory cycle", DOMAIN, (1, 2, 0), NONE, NONE),
    ("unique outside the starting cycle", DOMAIN, (1, 0, 2), Finding("UNIQUE", 2), NONE),
    ("stable but ambiguous", DOMAIN, (0, 1, 0), MULTIPLE, Finding("UNIQUE", 0)),
    ("unique answer reached", (1, 1, 1), (2, 2, 2), Finding("UNIQUE", 1), Finding("UNIQUE", 1)),
)


class BudgetExhausted(Exception):
    """The solver requested another table entry after its budget ran out."""


class Constraints:
    def __init__(self, forward, reverse, limit):
        self._forward = forward
        self._reverse = reverse
        self._limit = limit
        self.calls = 0

    def _read(self, table, key):
        if self.calls >= self._limit:
            raise BudgetExhausted
        self.calls += 1
        return table[key]

    def advance(self, premise):
        answer = self._read(self._forward, premise)
        return answer, self._read(self._reverse, answer)


def classify(answers):
    if len(answers) == 1:
        return Finding("UNIQUE", answers[0])
    return MULTIPLE if answers else NONE


def direct_scan(constraints):
    answers = []
    for premise in DOMAIN:
        answer, next_premise = constraints.advance(premise)
        if next_premise == premise:
            answers.append(answer)
    return classify(answers)


def full_loop(constraints):
    transitions = {}
    for seed in DOMAIN:
        premise = seed
        while premise not in transitions:
            answer, next_premise = constraints.advance(premise)
            transitions[premise] = (answer, next_premise)
            premise = next_premise
    return classify([
        answer for premise, (answer, next_premise) in transitions.items()
        if premise == next_premise
    ])


def single_start(constraints):
    seen = set()
    premise = DOMAIN[0]
    while premise not in seen:
        seen.add(premise)
        answer, next_premise = constraints.advance(premise)
        if premise == next_premise:
            return Finding("UNIQUE", answer)
        premise = next_premise
    return NONE


def solve(algorithm, forward, reverse, limit):
    constraints = Constraints(forward, reverse, limit)
    try:
        finding = algorithm(constraints)
    except BudgetExhausted:
        finding = UNVERIFIED
    return finding, constraints.calls


def pair_oracle(forward, reverse):
    pairs = [
        (premise, answer) for premise, answer in product(DOMAIN, repeat=2)
        if forward[premise] == answer and reverse[answer] == premise
    ]
    if not pairs:
        return 0, NONE
    if len(pairs) == 1:
        return 1, Finding("UNIQUE", pairs[0][1])
    return len(pairs), MULTIPLE


def check_fixtures():
    rows = []
    for name, forward, reverse, expected_oracle, expected_single in FIXTURES:
        _, oracle = pair_oracle(forward, reverse)
        single, _ = solve(single_start, forward, reverse, FULL_BUDGET)
        rows.append({
            "name": name,
            "oracle": oracle,
            "single_start": single,
            "as_registered": oracle == expected_oracle and single == expected_single,
        })
    return rows


def benchmark(loop):
    by_solution_count = [Counter() for _ in range(len(DOMAIN) + 1)]
    for forward, reverse in product(product(DOMAIN, repeat=len(DOMAIN)), repeat=2):
        count, oracle = pair_oracle(forward, reverse)
        row = by_solution_count[count]
        row["systems"] += 1
        for name, algorithm in (("direct", direct_scan), ("loop", loop), ("single", single_start)):
            finding, calls = solve(algorithm, forward, reverse, FULL_BUDGET)
            row[f"{name}_correct"] += finding == oracle
            if name == "single":
                row[f"single_reported_{finding.status.lower()}"] += 1
                continue
            row[f"{name}_used_full_budget"] += calls == FULL_BUDGET
            short_finding, short_calls = solve(algorithm, forward, reverse, SHORT_BUDGET)
            row[f"{name}_guarded_short_budget"] += (
                short_finding == UNVERIFIED and short_calls == SHORT_BUDGET
            )
    return by_solution_count


def describe(finding):
    return finding.status if finding.answer is None else f"{finding.status}({finding.answer})"


def run(loop):
    rows = benchmark(loop)
    fixtures = check_fixtures()
    total = sum(row["systems"] for row in rows)
    held = (
        tuple(row["systems"] for row in rows) == EXPECTED_COUNTS
        and all(row["direct_correct"] == row["loop_correct"] == row["systems"] for row in rows),
        all(row["direct_used_full_budget"] == row["loop_used_full_budget"] == row["systems"] for row in rows),
        all(fixture["as_registered"] for fixture in fixtures),
        all(row["direct_guarded_short_budget"] == row["loop_guarded_short_budget"] == row["systems"] for row in rows),
    )
    outcomes = tuple("HELD" if prediction else "REFUTED" for prediction in held)
    record = {
        "domain": DOMAIN,
        "full_budget": FULL_BUDGET,
        "short_budget": SHORT_BUDGET,
        "rows": rows,
        "fixtures": fixtures,
        "outcomes": outcomes,
    }
    encoded = json.dumps(record, sort_keys=True, separators=(",", ":")).encode()
    digest = hashlib.sha256(encoded).hexdigest()

    print(f"domain size={len(DOMAIN)}, systems={total}, full budget={FULL_BUDGET}, short budget={SHORT_BUDGET}")
    print("solutions | systems | direct correct | loop correct | single correct | single NONE | single UNIQUE")
    for count, row in enumerate(rows):
        print(
            f"{count} | {row['systems']} | {row['direct_correct']} | {row['loop_correct']}"
            f" | {row['single_correct']} | {row['single_reported_none']} | {row['single_reported_unique']}"
        )
    for name in ("direct", "loop"):
        exact_cost = sum(row[f"{name}_used_full_budget"] for row in rows)
        guarded = sum(row[f"{name}_guarded_short_budget"] for row in rows)
        print(f"{name}: exactly {FULL_BUDGET} calls on {exact_cost}/{total};"
              f" correctly UNVERIFIED at {SHORT_BUDGET} calls on {guarded}/{total}")
    single_correct = sum(row["single_correct"] for row in rows)
    print(f"single start: {single_correct}/{total} correct; {total - single_correct}/{total} incorrect")
    for fixture in fixtures:
        print(
            f"{fixture['name']}: oracle={describe(fixture['oracle'])},"
            f" single={describe(fixture['single_start'])}"
        )
    for index, outcome in enumerate(outcomes, start=1):
        print(f"P{index} {outcome}")
    print(f"VERDICT {sum(held)} of {len(held)} as registered")
    print(f"DIGEST {digest}")
    return outcomes, digest


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--sabotage", action="store_true", help="substitute single-start closure for full coverage")
    args = parser.parse_args()
    outcomes, digest = run(single_start if args.sabotage else full_loop)
    return 0 if (outcomes, digest) == RECORDED else 1


if __name__ == "__main__":
    raise SystemExit(main())
