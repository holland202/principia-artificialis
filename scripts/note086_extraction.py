#!/usr/bin/env python3
"""Measure erasure and substitution errors in the Note #086 finite domain."""

import argparse
from collections import Counter
from functools import cache
import hashlib
from itertools import product
import json

from note086_constraints import DOMAIN, MULTIPLE, UNVERIFIED, Finding, describe, pair_oracle


SLOTS = 2 * len(DOMAIN)
MASKS = range(1 << SLOTS)
SLOT_BITS = tuple(1 << index for index in range(SLOTS))
EXPECTED_ERASURE_COUNTS = (729, 4374, 10935, 14580, 10935, 4374, 729)
EXPECTED_EDGES = 139968
EXPECTED_SUBSTITUTIONS = 8748
RECORDED = (
    ("HELD", "HELD", "HELD", "HELD"),
    "7f78f8d837b63df22cde36ef6516c1c1529ef5b1347b4671e51465d29555b899",
)


@cache
def verdict(record):
    split = len(DOMAIN)
    return pair_oracle(record[:split], record[split:])[1]


def zero_fill(record):
    return verdict(tuple(0 if value is None else value for value in record))


@cache
def completion_consensus(record):
    missing = [index for index, value in enumerate(record) if value is None]
    completed = list(record)
    possible = set()
    for values in product(DOMAIN, repeat=len(missing)):
        for index, value in zip(missing, values):
            completed[index] = value
        possible.add(verdict(tuple(completed)))
    return next(iter(possible)) if len(possible) == 1 else UNVERIFIED


def source_match(record, trusted_source):
    if trusted_source is None or record != trusted_source or None in record:
        return UNVERIFIED
    return verdict(record)


def completeness_only(record, trusted_source):
    return UNVERIFIED if None in record else verdict(record)


def replace_entry(record, index, value):
    return record[:index] + (value,) + record[index + 1:]


def erase(record, mask):
    return tuple(None if mask & bit else value for value, bit in zip(record, SLOT_BITS))


def new_totals():
    return {"cases": 0, "zero_fill": Counter(), "consensus": Counter(), "source_match": Counter()}


def tally(totals, expected, findings):
    totals["cases"] += 1
    for name, decision in findings.items():
        row = totals[name]
        if decision == UNVERIFIED:
            row["unverified"] += 1
        elif decision == expected:
            row["correct"] += 1
        else:
            row["wrong"] += 1
            row["false_unique"] += decision.status == "UNIQUE"


def assess(record, trusted, consensus, source_check):
    return {
        "zero_fill": zero_fill(record),
        "consensus": consensus(record),
        "source_match": source_check(record, trusted),
    }


def verify_monotonicity(by_mask):
    checked = 0
    violations = 0
    for mask, less_erased in enumerate(by_mask):
        for bit in SLOT_BITS:
            if not mask & bit:
                checked += 1
                more_erased = by_mask[mask | bit]
                violations += more_erased != UNVERIFIED and more_erased != less_erased
    return checked, violations


def sweep(consensus, source_check):
    omissions = [new_totals() for _ in range(SLOTS + 1)]
    substitutions = new_totals()
    edges = violations = substitution_disagreements = 0
    for original in product(DOMAIN, repeat=SLOTS):
        expected = verdict(original)
        by_mask = []
        for mask in MASKS:
            extracted = erase(original, mask)
            findings = assess(extracted, original, consensus, source_check)
            tally(omissions[mask.bit_count()], expected, findings)
            by_mask.append(findings["consensus"])
        checked, wrong = verify_monotonicity(by_mask)
        edges += checked
        violations += wrong

        for index, original_value in enumerate(original):
            for value in DOMAIN:
                if value != original_value:
                    extracted = replace_entry(original, index, value)
                    findings = assess(extracted, original, consensus, source_check)
                    tally(substitutions, expected, findings)
                    substitution_disagreements += findings["zero_fill"] != findings["consensus"]

    return {
        "erasures": omissions,
        "substitutions": substitutions,
        "monotonicity_edges": edges,
        "monotonicity_violations": violations,
        "substitution_disagreements": substitution_disagreements,
    }


def fixtures(consensus, source_check):
    ambiguous = (0, 1, 2, 0, 1, 0)
    unique = (0, 0, 0, 1, 0, 0)
    return [
        ("ambiguous with erased reverse entry", verdict(ambiguous),
         assess(replace_entry(ambiguous, 4, None), ambiguous, consensus, source_check)),
        ("unique with irrelevant entry erased", verdict(unique),
         assess(replace_entry(unique, 5, None), unique, consensus, source_check)),
        ("ambiguous with substituted reverse entry", verdict(ambiguous),
         assess(replace_entry(ambiguous, 4, 0), ambiguous, consensus, source_check)),
        ("trusted source unavailable", verdict(ambiguous),
         assess(ambiguous, None, consensus, source_check)),
    ]


def predict(swept, examples):
    erased = swept["erasures"]
    changed = swept["substitutions"]
    _, ambiguous_truth, omitted = examples[0]
    _, unique_truth, preserved = examples[1]
    _, changed_truth, substituted = examples[2]
    _, _, missing_source = examples[3]
    unique_zero = Finding("UNIQUE", 0)
    return (
        tuple(row["cases"] for row in erased) == EXPECTED_ERASURE_COUNTS
        and all(row["consensus"]["wrong"] == 0 for row in erased)
        and erased[0]["consensus"]["correct"] == erased[0]["cases"]
        and ambiguous_truth == MULTIPLE
        and omitted["zero_fill"] == unique_zero
        and omitted["consensus"] == UNVERIFIED
        and unique_truth == preserved["consensus"] == unique_zero,
        swept["monotonicity_edges"] == EXPECTED_EDGES
        and swept["monotonicity_violations"] == 0
        and any(row["zero_fill"]["false_unique"] > 0 for row in erased[1:]),
        changed["cases"] == EXPECTED_SUBSTITUTIONS
        and swept["substitution_disagreements"] == 0
        and changed["zero_fill"]["false_unique"] > 0
        and changed["consensus"]["false_unique"] > 0
        and changed_truth == MULTIPLE
        and substituted["zero_fill"] == substituted["consensus"] == unique_zero,
        erased[0]["source_match"]["correct"] == erased[0]["cases"]
        and all(row["source_match"]["unverified"] == row["cases"] for row in erased[1:] + [changed])
        and substituted["source_match"] == missing_source["source_match"] == UNVERIFIED,
    )


def print_totals(label, totals):
    fields = ("correct", "wrong", "false_unique", "unverified")
    counts = [" / ".join(str(totals[name][field]) for field in fields)
              for name in ("zero_fill", "consensus", "source_match")]
    print(f"{label} | {totals['cases']} | " + " | ".join(counts))


def run(consensus, source_check):
    swept = sweep(consensus, source_check)
    examples = fixtures(consensus, source_check)
    held = predict(swept, examples)
    outcomes = tuple("HELD" if condition else "REFUTED" for condition in held)
    record = {"summary": swept, "fixtures": examples, "outcomes": outcomes}
    digest = hashlib.sha256(json.dumps(record, sort_keys=True, separators=(",", ":")).encode()).hexdigest()

    print("counts per arm: correct definitive / wrong definitive / false unique / unverified")
    print("damage | cases | zero fill | completion consensus | source match")
    for depth, totals in enumerate(swept["erasures"]):
        print_totals(f"{depth} erased", totals)
    print_totals("1 substituted", swept["substitutions"])
    print(f"mask extension checks: {swept['monotonicity_edges']},"
          f" violations: {swept['monotonicity_violations']}")
    print(f"substitution disagreements between unchecked arms: {swept['substitution_disagreements']}")
    for name, expected, findings in examples:
        decisions = ", ".join(f"{arm}={describe(finding)}" for arm, finding in findings.items())
        print(f"{name}: oracle={describe(expected)}, {decisions}")
    for index, outcome in enumerate(outcomes, start=1):
        print(f"P{index} {outcome}")
    print(f"VERDICT {sum(held)} of {len(held)} as registered")
    print(f"DIGEST {digest}")
    return outcomes, digest


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--sabotage", choices=("consensus", "source"))
    args = parser.parse_args()
    consensus = zero_fill if args.sabotage == "consensus" else completion_consensus
    source_check = completeness_only if args.sabotage == "source" else source_match
    outcomes, digest = run(consensus, source_check)
    return 0 if (outcomes, digest) == RECORDED else 1


if __name__ == "__main__":
    raise SystemExit(main())
