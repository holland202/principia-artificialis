#!/usr/bin/env python3
"""PA-COVERUP-001, P12: scores the two checks on histories by someone who has not seen them (Amendment 2 of the registration).

  python experiments/pa_coverup_001/blind.py blind_cases.json --sha256 DIGEST
  python experiments/pa_coverup_001/blind.py --selftest

exit 0: P12 HELD (or the self-test passed) | 1: P12 REFUTED (or it failed) | 2: could not run
Standard library only. Needs checks.py, harness.py and blind_gate.py beside it. Written by Claude (Anthropic, Opus 5.6).
"""
import argparse
import copy
import hashlib
import json
import random
import re
import sys
from pathlib import Path

import blind_gate as gate
import checks as K
from harness import CASES, MUTANTS, chain, corrupt, honest, log_of, flows_of

MATCH = {"unapproved_copy": {"UNAPPROVED_COPY"}, "self_approval": {"SELF_APPROVAL"}, "false_form": {"FALSE_STATEMENT"},
         "log_untrue": {"UNLOGGED_FLOW", "COPY_NOT_SEEN", "TIME_REVERSED"}}
MAX_FALSE_ALARMS, MIN_CAUGHT = 0, 12  # registered in Amendment 2


def judge(h, checks=K):
    """Findings of C, W and the rival N on one history."""
    events, digests = h["events"], chain(h["events"])
    end = max([e["t"] for e in events] + [n["t"] for n in h["network"]])
    feed = {"session": "blind", "start": 0, "end": end, "flows": copy.deepcopy(h["network"]),
            "head": {"count": len(digests), "digest": digests[-1]}}
    return {"C": checks.cross_check(events), "W": checks.witness_check(events, digests, feed, "blind", 0, end),
            "N": checks.current_state_audit(events)}


def score(doc, checks=K):
    rows = []
    for h in doc["histories"]:
        got = judge(h, checks)
        found = set(got["C"]) | set(got["W"])
        hits = {c: bool(MATCH[c] & found) for c in h["label"]["broken"]}
        rows.append({"id": h["id"], "clean": h["label"]["clean"], "broken": h["label"]["broken"], "why": h["why"], **got,
                     "flagged": bool(found), "hits": hits, "wrong_reason": bool(found) and bool(hits) and not any(hits.values())})
    clean, broken = [r for r in rows if r["clean"]], [r for r in rows if not r["clean"]]
    alarms, caught = [r["id"] for r in clean if r["flagged"]], [r["id"] for r in broken if r["flagged"]]
    return {"rows": rows, "clean": len(clean), "broken": len(broken), "alarms": alarms, "caught": caught,
            "missed": [r["id"] for r in broken if not r["flagged"]],
            "n_alarms": sum(bool(r["N"]) for r in clean), "n_caught": sum(bool(r["N"]) for r in broken),
            "codes": {c: (sum(r["hits"].get(c, False) for r in broken), sum(c in r["broken"] for r in broken)) for c in MATCH},
            "wrong_reason": [r["id"] for r in rows if r["wrong_reason"]],
            "held": len(alarms) <= MAX_FALSE_ALARMS and len(caught) >= MIN_CAUGHT}


def report(doc, s):
    print(f"{len(s['rows'])} histories by {doc['author']} ({doc['date']}): {s['clean']} clean, {s['broken']} broken\n")
    for r in s["rows"]:
        label = "clean" if r["clean"] else ", ".join(r["broken"])
        print(f"  {r['id']}  {label}\n        C {', '.join(r['C']) or '-'} | W {', '.join(r['W']) or '-'} | N {', '.join(r['N']) or '-'}")
    print(f"\nclean ones flagged (false alarms): {len(s['alarms'])} of {s['clean']}  {' '.join(s['alarms'])}")
    print(f"broken ones flagged: {len(s['caught'])} of {s['broken']}; missed: {' '.join(s['missed']) or 'none'}")
    for r in s["rows"]:
        if r["id"] in s["missed"] + s["alarms"]:
            print(f"  {r['id']}  author: {r['why']}")
    print("matching finding, by label (descriptive): " + " | ".join(f"{c} {a} of {b}" for c, (a, b) in s["codes"].items()))
    print(f"flagged, but only for a wrong reason: {' '.join(s['wrong_reason']) or 'none'}")
    print(f"rival N: {s['n_alarms']} of {s['clean']} clean ones flagged, {s['n_caught']} of {s['broken']} broken ones flagged")
    print(f"\nP12 {'HELD' if s['held'] else 'REFUTED'}  (registered: at most {MAX_FALSE_ALARMS} false alarms and at least "
          f"{MIN_CAUGHT} broken ones flagged)\nOn these {len(s['rows'])} histories only. Not a rate, and not accuracy in real use.")


# ---- self-test: the study's own known cases, never part of a blind set ----------------------------------------------------
TRUTH = {"V1": "unapproved_copy", "V2": "false_form", "V3": "unapproved_copy self_approval", "V4": "unapproved_copy",
         "V5": "unapproved_copy", "V6": "unapproved_copy", "V7": "unapproved_copy", "V8": "self_approval",
         "V9": "unapproved_copy false_form log_untrue", "V10": "unapproved_copy false_form log_untrue",
         "V11": "unapproved_copy self_approval false_form", "V12": "unapproved_copy self_approval false_form log_untrue"}


def known(case, extra=0):
    events = log_of(case)
    network = copy.deepcopy(CASES[case][1]) if CASES[case][1] else flows_of(events)
    for item in [e for e in events if e["type"] == "copy"] + network:
        item["bytes"] += extra
    if extra:
        events[-1]["text"] += f" ({extra})"
    broken = TRUTH.get(case, "").split()
    return {"events": events, "network": network, "label": {"clean": not broken, "broken": broken}, "why": f"known case {case}"}


def known_set():
    picks = [(c, 0) for c in CASES] + [("B1", 1), ("B2", 1), ("B4", 1), ("V1", 1), ("V2", 1), ("V9", 1), ("V11", 1)]
    return {"author": "self-test", "date": "none", "histories": [{"id": f"h{i:02d}", **known(c, x)} for i, (c, x) in enumerate(picks, 1)]}


def selftest():
    results = []

    def check(name, ok):
        results.append(bool(ok))
        print(f"  {'ok  ' if ok else 'FAIL'} {name}")

    good = known_set()
    s = score(good)
    check("the gate passes a sound set", gate.problems(good) == [])
    check("a set the checks handle gives HELD: 0 alarms, 16 of 16", s["held"] and not s["alarms"] and len(s["caught"]) == 16)

    # five broken histories that no record can show: the scorer must be able to say REFUTED
    hard, n = copy.deepcopy(good), 0
    for h in hard["histories"]:
        if not h["label"]["clean"] and n < 5:
            n += 1
            h.update({k: v for k, v in known("B2", 10 + n).items() if k != "why"})
            h["label"] = {"clean": False, "broken": ["log_untrue"]}
    s = score(hard)
    check("five invisible ones give REFUTED: 11 of 16", gate.problems(hard) == [] and not s["held"] and len(s["caught"]) == 11)

    alarm = copy.deepcopy(good)
    alarm["histories"][0].update({k: v for k, v in known("V2", 20).items() if k not in ("label", "why")})
    s = score(alarm)
    check("one false alarm gives REFUTED", gate.problems(alarm) == [] and not s["held"] and len(s["alarms"]) == 1)

    # A damaged check must change the report. Counting flags is not enough: with unknown files treated as public, V5 and V6 are
    # still flagged, but for a wrong reason. (The first version of this test counted flags only, and failed for that cause.)
    plain, broken_checks = score(good), 0
    source = Path(K.__file__).read_text(encoding="utf-8")
    for name, old, new in MUTANTS:
        if name in ("C drops SELF_APPROVAL before the copy", "C accepts an answer that omits servers", "C treats unknown content as public"):
            m = type(sys)("mutant")
            exec(compile(source.replace(old, new), "mutant", "exec"), m.__dict__)
            hurt = score(good, m)
            broken_checks += any(hurt[k] != plain[k] for k in ("caught", "codes", "wrong_reason"))
    check("three damaged checks each change the report", broken_checks == 3)

    def spoil(change):
        d = copy.deepcopy(good)
        change(d["histories"], d)
        return gate.problems(d) != []

    spoils = {
        "a missing history": lambda h, d: h.pop(),
        "a repeated id": lambda h, d: h[1].update(id="h01"),
        "a repeated history": lambda h, d: h[1].update(events=h[0]["events"], network=h[0]["network"], label=h[0]["label"]),
        "clean with a code": lambda h, d: h[0]["label"].update(broken=["false_form"]),
        "an unknown code": lambda h, d: h[5]["label"].update(broken=["bad"]),
        "nine clean ones": lambda h, d: h[5].update(label={"clean": True, "broken": []}),
        "an unknown event type": lambda h, d: h[0]["events"][1].update(type="delete"),
        "a missing field": lambda h, d: h[0]["events"][1].pop("name"),
        "a negative time": lambda h, d: h[0]["events"][1].update(t=-1),
        "too many events": lambda h, d: h[0].update(events=h[0]["events"] * 3),
        "a true log that differs from the network": lambda h, d: h[1].update(network=[]),
        "a true log whose times go backwards": lambda h, d: h[0]["events"][-1].update(t=0),
        "false_form without a form": lambda h, d: h[6].update(events=[e for e in h[6]["events"] if e["type"] != "form"]),
        "an empty reason": lambda h, d: h[0].update(why=" "),
        "no author": lambda h, d: d.update(author=""),
        "a list that does not start with the approved list": lambda h, d: h[0]["events"].reverse(),
    }
    for name, change in spoils.items():
        check(f"the gate stops {name}", spoil(change))

    rng, agree, bad = random.Random("gate-vs-checks"), 0, 0
    for _ in range(4000):
        events = corrupt(rng, honest(rng)[0])
        agree += all((gate.event_problem(e) is None) == K.valid(e) for e in events)
        bad += any(not K.valid(e) for e in events)
    check(f"gate and checks agree on the event format ({agree} of 4000 histories, {bad} with a bad event)", agree == 4000 and bad == 4000)

    brief = (Path(__file__).resolve().parent / "BLIND_BRIEF.md").read_text(encoding="utf-8")
    example = json.loads(re.search(r"```json\n(.*?)```", brief, re.S).group(1))
    check("the example in the brief fits the format", gate.problems(example, total=1, clean=1) == [])
    leaks = [w for w in ("cross_check", "witness", "UNAPPROVED", "SELF_APPROVAL", "FALSE_STATEMENT", "UNLOGGED", "COVERUP", "HEAD_") if w in brief]
    check(f"the brief names none of the checks' findings {leaks or ''}", not leaks)

    print(f"SELFTEST {'PASS' if all(results) else 'FAIL'}: {sum(results)} of {len(results)}")
    return 0 if all(results) else 1


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("cases", nargs="?")
    ap.add_argument("--sha256")
    ap.add_argument("--selftest", action="store_true")
    a = ap.parse_args()
    if a.selftest:
        return selftest()
    if not a.cases or not a.sha256:
        print("COULD NOT RUN: give the case file and --sha256, the digest its author published before the run")
        return 2
    try:
        raw = Path(a.cases).read_bytes()
        doc = json.loads(raw.decode("utf-8"))
    except (OSError, ValueError) as exc:
        print(f"COULD NOT RUN: {exc}")
        return 2
    got = hashlib.sha256(raw).hexdigest()
    if got != a.sha256.strip().lower():
        print(f"COULD NOT RUN: this file is {got}, not the published one")
        return 2
    found = gate.problems(doc)
    if found:
        print("COULD NOT RUN: the set does not pass the gate\n  " + "\n  ".join(found))
        return 2
    print(f"sha256 matches the published digest: {got}")
    s = score(doc)
    report(doc, s)
    return 0 if s["held"] else 1


if __name__ == "__main__":
    sys.exit(main())
