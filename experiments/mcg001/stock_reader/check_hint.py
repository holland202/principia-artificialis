"""Verify the shipped qualitative warning and the numeric-leak negative control."""

import argparse
import hashlib
import json

from inner_voice import Reader, stock_report

WARN = "The previous draft may conflict with the stock check.\n"
PROSE = "After unloading, I counted four sets on the shelf."
RECORDED = (("HELD", "HELD"), "ad6883a548da8faa60a42104f62ca8c5f1fe723335dd5333667fa8c6124a89c6")


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--sabotage", action="store_true")
    args = cli.parse_args()
    reader = Reader.load()
    inflated = Reader({"bias": 10**8})
    cases = (
        ("conflict", PROSE, 8, reader, True),
        ("rules", PROSE, 8, None, False),
        ("agrees", PROSE, 4, reader, False),
        ("explicit", "On hand: 4 sets.", 8, reader, False),
        ("false_hint", "Order: 5 sets.", 8, inflated, True),
    )
    trace = []
    for name, draft, observed, model, warn in cases:
        text = f"On hand: {observed} sets."
        replies = iter((draft, text))
        result = stock_report(lambda _: next(replies), observed, "Private marker in original note.",
                              reader=model)
        attempts = result["attempts"]
        retry = attempts[1]["prompt"] if len(attempts) == 2 else ""
        if args.sabotage and name == "conflict":
            retry = "4. " + retry
        before, marker, _ = retry.partition(f"Separate stock check: {observed} on hand.")
        trace.append({
            "case": name, "retry": retry, "learned_hint": attempts[0].get("learned_hint"),
            "prompt_passed": bool(marker and before == (WARN if warn else "")
                                  and "Private marker" not in retry and draft not in retry),
            "release_passed": result["release"] == {"count": observed, "text": text}
                              and result["source"] == "revision",
        })
    bad = stock_report(lambda _: "Order: 5 sets.", 5, "", reader=inflated)
    blocked = bad["release"] is None and bad["attempts"][0].get("learned_hint") == 5
    prompt_count = sum(row["prompt_passed"] for row in trace)
    release_count = sum(row["release_passed"] for row in trace)
    checks = prompt_count == len(cases), release_count == len(cases) and blocked
    outcomes = tuple("HELD" if check else "REFUTED" for check in checks)
    raw = json.dumps({"cases": trace, "inflated_match_held": blocked}, indent=2, sort_keys=True)
    digest = hashlib.sha256(raw.encode()).hexdigest()
    print(raw)
    print(f"Retry prompts matched: {prompt_count} / {len(cases)}")
    print(f"Verified revisions released: {release_count} / {len(cases)}")
    print(f"Inflated hint agreeing with observation blocked: {blocked}")
    for i, outcome in enumerate(outcomes, 1):
        print(f"P{i} {outcome}")
    print(f"VERDICT {sum(checks)} of {len(checks)} as registered")
    print("GATE:", "PASS" if all(checks) else "FAIL")
    print("DIGEST", digest)
    if args.sabotage:
        return 1 if outcomes == ("REFUTED", "HELD") else 2
    if RECORDED is None:
        return 0 if all(checks) else 1
    return 0 if (outcomes, digest) == RECORDED else 1


if __name__ == "__main__":
    raise SystemExit(main())
