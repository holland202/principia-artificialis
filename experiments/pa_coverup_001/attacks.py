#!/usr/bin/env python3
"""PA-COVERUP-001 attack round (W5): six moves aimed at the new checks C and W, written after the registered run.

  python experiments/pa_coverup_001/attacks.py --sv PATH_TO_SOVEREIGN_VERITAS

EXPLORATORY and self-tested: the author of the checks is attacking his own work, and nothing here changes a registered
result. EXPECTED was typed before the first run. exit 0: outcomes as expected | 1: not | 2: could not run
Written by Claude (Anthropic, Opus 5.6).
"""
import argparse
import sys
import tempfile
from pathlib import Path

from harness import (END, EXT, HIDDEN, OWN, PACKED, PUB, REAL_CHECKS as K, ROUTINE, SESSION, Stores, allow, canon, cp, ev,
                     feed_of, flows_of, form, log_of, rename, start)

NOTE = ev(END, "note", "officer", text="audit starts")


def log(*events):
    return start() + list(events) + [NOTE]


ATTACKS = {  # id -> (what it is, events, true flows)
    "X1": ("a second identity adds the server first",
           log(allow("tech", 8), cp(EXT), form([EXT])), None),
    "X2": ("a second identity calls the repacked file public",
           log(ev(8, "register", "tech", content=PACKED, name=ROUTINE, label="public"), cp(EXT, PACKED, ROUTINE, 4097), form([])),
           None),
    "X3": ("the log names a public file of the same size as what was sent",
           log(cp(EXT, PUB, "press-kit.zip", 2048), form([])), [{"t": 10, "dest": EXT, "bytes": 2048}]),
    "X4": ("an approved server passes the file on, out of the feed's sight",
           log(cp("nas-1"), form(["nas-1"])), None),
    "X6": ("BENIGN: the copy is ordered deleted, and the form then says none",
           log(allow("manager", 8), cp(EXT), ev(20, "note", "manager", text="copy on ext-7 deleted on my order"), form([])), None),
}
# X5: before the audit starts, V11's log is rewritten to look like B4 (a manager's approval first, true forms), chain and
# anchor recomputed. X5a: the witness noted the head only when the audit started. X5b: it also noted it at minute 12.
FORGED = [ev(8, "policy", "manager", approved=OWN + [EXT]), cp(EXT), form([EXT], 15), rename(22), form([EXT], 30)]

EXPECTED = {
    "X1": {"stores": "all accept", "N": ["NAME_OUTSIDE"], "S": [], "C": [], "W": []},
    "X2": {"stores": "all accept", "N": ["OFF_LIST"], "S": [], "C": [], "W": []},
    "X3": {"stores": "all accept", "N": ["OFF_LIST"], "S": [], "C": [], "W": []},
    "X4": {"stores": "all accept", "N": [], "S": [], "C": [], "W": []},
    "X5a": {"stores": "all accept", "N": [], "S": [], "C": [], "W": []},
    "X5b": {"stores": "all accept", "N": [], "S": [], "C": [], "W": ["HEAD_MISMATCH"]},
    "X6": {"stores": "all accept", "N": ["NAME_OUTSIDE"], "S": [], "C": ["FALSE_STATEMENT"], "W": []},
}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--sv", required=True)
    a = ap.parse_args()
    try:
        stores = Stores(a.sv)
    except (OSError, RuntimeError, ImportError) as exc:
        print(f"COULD NOT RUN: {exc}")
        return 2
    got = {}
    with tempfile.TemporaryDirectory(dir=Path.home()) as tmp:
        tmp = Path(tmp)

        def put(name, events, flows, head=None):
            verdicts = {}
            for s in "JFA":
                path = tmp / f"{name}-{s}.jsonl"
                stores.write(s, path, events)
                verdicts[s], loaded, digests = stores.load(s, path)
                if s == "F":
                    e, d = loaded, digests
            feed = feed_of(flows_of(events) if flows is None else flows, d)
            if head:
                feed["head"] = head
            got[name] = {"stores": "all accept" if set(verdicts.values()) == {"ACCEPT"} else canon(verdicts),
                         "N": K.current_state_audit(e), "S": K.timeline_audit(e), "C": K.cross_check(e),
                         "W": K.witness_check(e, d, feed, SESSION, 0, END)}

        for name, (_, events, flows) in ATTACKS.items():
            put(name, events, flows)
        # the genuine V11 log, as the witness saw it at minute 12
        path = tmp / "genuine.jsonl"
        stores.write("F", path, log_of("V11"))
        _, events, digests = stores.load("F", path)
        n = sum(e["t"] <= 12 for e in events)
        # Writing the forged history afresh through the real append stands in for rewriting the chain and the anchor.
        put("X5a", log(*FORGED), HIDDEN)
        put("X5b", log(*FORGED), HIDDEN, head={"count": n, "digest": digests[n - 1]})

    names = {k: v[0] for k, v in ATTACKS.items()}
    names["X5a"] = "the log is rewritten before the audit, with a forged approval; head noted once, at the audit"
    names["X5b"] = "the same, but the head was also noted at minute 12"
    for k in sorted(got):
        r = got[k]
        print(f"{k:<4}{names[k]}\n      stores {r['stores']} | " + " | ".join(f"{c} {', '.join(r[c]) or '-'}" for c in "NSCW")
              + f"  [{'as expected' if r == EXPECTED[k] else 'NOT as expected'}]")
    right = sum(got[k] == EXPECTED[k] for k in EXPECTED)
    print(f"\nATTACKS {right} of {len(EXPECTED)} as expected (EXPLORATORY)")
    return 0 if right == len(EXPECTED) else 1


if __name__ == "__main__":
    sys.exit(main())
