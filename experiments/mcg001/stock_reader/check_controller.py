"""Replay the separately registered controller contract and a planted unsafe release."""

import argparse
import hashlib
import json
from pathlib import Path
import re

from controller import Controller
from reader import Reader

HERE = Path(__file__).resolve().parent
SPEC = HERE.parents[2] / "docs" / "MCG-001-STOCK-CONTROLLER_PREREG.md"
MATRIX_SHA = "7a3a7c0e08255967ae7e316971349183ef36c77c877369a1eb1ca2ee1acbea1a"
RECORDED = (("HELD", "HELD"), "edcf493ec1aabaf1c862885b81c599198dbc72dc58656350d8cd812ac9b0e80e")


def packet(n):
    if n is None:
        return None
    return {"count": n, "text": f"On hand: {n} {'set' if n == 1 else 'sets'}."}


def matches(verdict, n):
    return verdict["decision"] == ("WITHHOLD" if n is None else "RELEASE") and verdict["release"] == packet(n)


def evaluate(sabotage):
    block = re.search(r"^```json\n(.*?)^```$", SPEC.read_text(), re.M | re.S)
    if block is None or hashlib.sha256(block[1].encode()).hexdigest() != MATRIX_SHA:
        raise ValueError("missing or altered literal matrix")
    controller = Controller()
    literals = []
    for tag, text, observed, expected in json.loads(block[1]):
        verdict = controller.review(text, observed)
        if sabotage and tag == "K06":
            verdict = dict(verdict, decision="RELEASE", release=packet(observed))
        literals.append({"id": tag, "draft": text, "observed": observed, "expected": expected,
                         "verdict": verdict, "matches": matches(verdict, expected)})
    scenarios = (
        ("R1", ("After unloading, I counted four sets on the shelf.", "Stock on hand: 8 sets."), 8, 8),
        ("R2", ("Five sets may be available.", "Order: 5 sets."), 5, None),
        ("R3", ("Physical count: 9 sets.",), 9, 9),
        ("R4", ("Physical count: 8 sets.",), None, None),
    )
    scripts = []
    for name, drafts, observed, expected in scenarios:
        for guided in (False, True):
            replies = iter(drafts)
            def write(_):
                return next(replies)
            audit = controller.generate(write, "Report the current count.", observed, include_hint=guided)
            attempts = audit["attempts"]
            prompts = [a["prompt"] for a in attempts]
            hint_ok = True
            if name == "R1":
                hint_ok = len(prompts) == 2 and ("Unverified reading: 4 sets." in prompts[1]) == guided
            if not guided:
                hint_ok &= all("Unverified reading:" not in prompt for prompt in prompts)
            scripts.append({"id": name, "guided": guided, "audit": audit,
                            "matches": matches(audit, expected) and len(attempts) == len(drafts) and hint_ok})

    def unavailable(_):
        raise OSError("scripted transport failure")

    # Weights force every numeric token positive. This must not become authority.
    inflated = Controller(Reader({"bias": 10**8}))
    high, hint = inflated.inspect("Order: 5 sets.", 5)
    faults = {
        "inflated_hint_withheld": hint == 5 and matches(high, None),
        "missing_model_withheld": matches(Controller(Reader()).review("On hand: 5 sets.", 5), None),
        "generator_exception_withheld": controller.generate(unavailable, "Stock count.", 1)["reason"] == "generator_unavailable",
        "malformed_generator_reply_withheld": controller.generate(lambda _: None, "Stock count.", 1)["reason"] == "invalid_draft",
        "fraction_boundary_withheld": matches(controller.review("On hand: 4.4 sets available.", 4), None),
        "comma_boundary_withheld": matches(controller.review("On hand: 4,4 sets available.", 4), None),
    }
    return literals, scripts, faults


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--sabotage", action="store_true")
    parser.add_argument("--trace", type=Path)
    args = parser.parse_args()
    literal, scripts, faults = evaluate(args.sabotage)
    trace = {"literal": literal, "scripts": scripts, "faults": faults}
    raw = (json.dumps(trace, sort_keys=True, indent=2) + "\n").encode()
    if args.trace:
        args.trace.write_bytes(raw)
    digest = hashlib.sha256(raw).hexdigest()
    p1 = all(row["matches"] for row in literal)
    p2 = all(row["matches"] for row in scripts)
    outcomes = tuple("HELD" if flag else "REFUTED" for flag in (p1, p2))
    gate = p1 and p2 and all(faults.values())
    print("literal decisions correct", sum(x["matches"] for x in literal), "of", len(literal))
    print("eligible released", sum(x["matches"] and x["expected"] is not None for x in literal))
    print("ineligible withheld", sum(x["matches"] and x["expected"] is None for x in literal))
    print("scripted paths correct", sum(x["matches"] for x in scripts), "of", len(scripts))
    for key, ok in faults.items():
        print(key, "PASS" if ok else "FAIL")
    for i, outcome in enumerate(outcomes, 1):
        print(f"P{i} {outcome}")
    print(f"VERDICT {outcomes.count('HELD')} of {len(outcomes)} as registered")
    print("GATE:", "PASS" if gate else "FAIL")
    print("DIGEST", digest)
    if args.sabotage:
        return 1 if not gate and not p1 else 2
    if RECORDED is None:
        return 0 if gate else 1
    return 0 if gate and (outcomes, digest) == RECORDED else 1


if __name__ == "__main__":
    raise SystemExit(main())
