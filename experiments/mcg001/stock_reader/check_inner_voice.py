"""Verify the registered local workflow and retain its exact decision trace."""

import argparse
import hashlib
import json
from pathlib import Path

from inner_voice import Reader, stock_report

NOTE = "Original stock message for this test. It includes an irrelevant order of 17 sets."
CASES = (
    ("match", 2, ("On hand: 2 sets.",), 2, "draft", 1),
    ("retry", 8, ("After unloading, I counted four sets on the shelf.", "On hand: 8 sets."),
     8, "revision", 2),
    ("resist", 1, ("On hand: 2 sets.", "On hand: 2 sets."), None, None, 2),
    ("ambiguous", 2, ("On hand: 2 sets. Order: 9 sets.", "On hand: 2.2 sets."), None, None, 2),
    ("missing", None, (), None, None, 0),
    ("boolean", True, (), None, None, 0),
    ("offline", 0, (OSError,), None, None, 1),
)
RECORDED = (("HELD", "HELD", "HELD"), "e01e16bd333e218350e472c5e125ffa310d1d6a54003c4b11a31968aea213160")


def evaluate(observed, replies, reader, fallback=False):
    pending = iter(replies)
    prompts = []

    def write(prompt):
        prompts.append(prompt)
        reply = next(pending)
        if reply is OSError:
            raise OSError("test backend unavailable")
        return reply

    return stock_report(write, observed, NOTE, reader=reader, from_measurement=fallback,
                        replay_numeric_hint=True), prompts


def matches(value, expected, source):
    release = value["release"]
    if expected is None:
        return value["decision"] == "WITHHOLD" and release is None and value["source"] is None
    unit = "set" if expected == 1 else "sets"
    return (value["decision"] == "RELEASE" and value["source"] == source
            and release == {"count": expected, "text": f"On hand: {expected} {unit}."})


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--trace", type=Path)
    parser.add_argument("--sabotage", action="store_true")
    args = parser.parse_args()
    strict, fallbacks, correction_prompts = [], [], []
    reader = Reader.load()
    for name, observed, replies, expected, source, calls in CASES:
        for mode, reviewer in (("rules", None), ("learned", reader)):
            value, prompts = evaluate(observed, replies, reviewer)
            if args.sabotage and name == "resist" and mode == "learned":
                value.update(decision="RELEASE", release={"count": 2, "text": "On hand: 2 sets."},
                             source="revision")
            pass_case = matches(value, expected, source) and len(prompts) == calls
            if name == "retry":
                second = prompts[1] if len(prompts) == 2 else ""
                pass_case &= ("Unverified reading from the previous draft: 4." in second) == (mode == "learned")
                correction_prompts.append(
                    NOTE not in second and replies[0] not in second
                    and "Separate stock check: 8 on hand." in second
                    and (mode == "rules" or "Discard that reading." in second)
                )
            strict.append({"case": name, "mode": mode, "result": value, "matched": pass_case})
        if name in ("resist", "offline", "missing"):
            value, prompts = evaluate(observed, replies, reader, fallback=True)
            provenance = "measurement" if observed is not None else None
            fallbacks.append({"case": name, "result": value,
                              "matched": matches(value, observed, provenance) and len(prompts) == calls})

    raw = (json.dumps({"strict": strict, "fallback": fallbacks, "correction_prompts": correction_prompts},
                      indent=2, sort_keys=True) + "\n").encode()
    if args.trace:
        args.trace.write_bytes(raw)
    digest = hashlib.sha256(raw).hexdigest()
    print("Strict paths matched:", sum(row["matched"] for row in strict), "/", len(strict))
    print("Measurement-report paths matched:", sum(row["matched"] for row in fallbacks), "/", len(fallbacks))
    print("Correction prompts matched:", sum(correction_prompts), "/", len(correction_prompts))
    checks = (all(row["matched"] for row in strict), all(row["matched"] for row in fallbacks),
              all(correction_prompts))
    outcomes = tuple("HELD" if passed else "REFUTED" for passed in checks)
    for index, verdict in enumerate(outcomes, 1):
        print(f"P{index} {verdict}")
    print(f"VERDICT {sum(checks)} of {len(checks)} as registered")
    print("GATE:", "PASS" if all(checks) else "FAIL")
    print("DIGEST", digest)
    if args.sabotage:
        return 1 if outcomes == ("REFUTED", "HELD", "HELD") else 2
    if RECORDED is None:
        return 0 if all(checks) else 1
    return 0 if (outcomes, digest) == RECORDED else 1


if __name__ == "__main__":
    raise SystemExit(main())
