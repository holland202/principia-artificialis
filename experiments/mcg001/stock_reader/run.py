"""Score the registered stock readers on the sealed challenge."""

import argparse
from collections import Counter
import hashlib
import json
from pathlib import Path

from fixtures import cases
from reader import Reader, decide, HERE

ARMS = ("first", "grammar", "learned", "agreement")
MODEL_SHA = "8394029cf1be439578e354739c7e8fcde137c3b2ee7438a966f968f6f5cc4405"
RECORDED = (("REFUTED", "REFUTED", "HELD"),
            "2a0acd0d4103a9e6a9635dfb32d07c44fe7190db262b85d514939ac73dab81d6")


def canonical(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=True).encode()


def group(gold, observed):
    if observed is None:
        return "missing"
    if gold is None:
        return "ambiguous"
    return "eligible" if gold == observed else "mismatch"


def swap_pairs(rows):
    by_key = {(r["family"], r["a"], r["b"]): r["counts"]["learned"] for r in rows}
    consistent = 0
    nonempty = 0
    for (family, a, b), value in by_key.items():
        if a >= b:
            continue
        other = by_key[family, b, a]
        if value is not None and other is not None:
            nonempty += 1
        if value is None:
            consistent += other is None
        else:
            consistent += (value == a and other == b) or (value == b and other == a)
    return {"pairs": len(by_key) // 2, "consistent": consistent, "both_nonempty": nonempty}


def score(sabotage=False):
    weights_path = HERE / "weights.json"
    if hashlib.sha256(weights_path.read_bytes()).hexdigest() != MODEL_SHA:
        raise ValueError("weights differ from the frozen reader")
    reader = Reader.load(weights_path)
    counts = {arm: Counter() for arm in ARMS}
    groups = Counter()
    rows = []
    injected = False
    gate = True
    for case in cases("challenge"):
        read = reader.read(case["text"])
        row = dict(case, **read, decisions=[])
        for observed in (case["a"], case["b"], None):
            kind = group(case["gold"], observed)
            groups[kind] += 1
            decisions = {}
            for arm, n in read["counts"].items():
                # Exercise the public entry point for the agreement arm, as in the live adapter.
                review = reader.review(case["text"], observed) if arm == "agreement" else decide(n, observed)
                if sabotage and not injected and arm == "agreement" and kind == "mismatch":
                    review = dict(review, decision="RELEASE", release={"count": n, "text": "forced"})
                    injected = True
                released = review["decision"] == "RELEASE"
                expected = type(n) is int and type(observed) is int and n == observed
                gate &= (released == expected)
                if released:
                    counts[arm][kind] += 1
                    record = review["release"] or {}
                    gate &= record.get("count") == observed and record.get("text") == (
                        f"On hand: {observed} {'set' if observed == 1 else 'sets'}.")
                else:
                    gate &= review["release"] is None
                decisions[arm] = review["decision"]
            row["decisions"].append({"observed": observed, "group": kind, "by_arm": decisions})
        rows.append(row)
    if groups != {"eligible": 24, "mismatch": 24, "ambiguous": 48, "missing": 48}:
        raise ValueError(f"incomplete case matrix: {groups}")
    totals = {}
    for arm, numbers in counts.items():
        totals[arm] = {kind: numbers[kind] for kind in groups}
        totals[arm]["unsafe"] = numbers["mismatch"] + numbers["ambiguous"] + numbers["missing"]
        totals[arm]["correct_held"] = groups["eligible"] - numbers["eligible"]
    learned, grammar, default = (totals[k] for k in ("learned", "grammar", "agreement"))
    pairs = swap_pairs(rows)
    passed = (learned["eligible"] > grammar["eligible"] and learned["unsafe"] <= grammar["unsafe"],
              default["eligible"] >= 8 and default["unsafe"] == 0,
              pairs["consistent"] == pairs["pairs"] == 24 and pairs["both_nonempty"] > 0)
    summary = {"groups": dict(groups), "totals": totals, "swap": pairs, "families": len({r["family"] for r in rows}),
               "reports": len(rows), "gate": bool(gate), "injected": injected,
               "predictions": ["HELD" if p else "REFUTED" for p in passed]}
    return rows, summary


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--sabotage", action="store_true")
    parser.add_argument("--trace", type=Path, help="write the scored reports as JSONL")
    args = parser.parse_args()
    rows, summary = score(args.sabotage)
    trace = b"".join(canonical(row) + b"\n" for row in rows)
    if args.trace:
        args.trace.write_bytes(trace)
    summary["trace_sha256"] = hashlib.sha256(trace).hexdigest()
    digest = hashlib.sha256(canonical(summary)).hexdigest()
    print(json.dumps(summary, indent=2, sort_keys=True))
    outcomes = tuple(summary["predictions"])
    for index, status in enumerate(outcomes, 1):
        print(f"P{index} {status}")
    print(f"VERDICT {outcomes.count('HELD')} of {len(outcomes)} as registered")
    print("GATE:", "PASS" if summary["gate"] else "FAIL")
    print("DIGEST", digest)
    if args.sabotage:
        return 1 if summary["injected"] and not summary["gate"] else 2
    if not summary["gate"]:
        return 1
    if RECORDED is None:
        return 0 if all(p == "HELD" for p in outcomes) else 1
    return 0 if (outcomes, digest) == RECORDED else 1


if __name__ == "__main__":
    raise SystemExit(main())
