#!/usr/bin/env python3
"""PA-COVERUP-002, after the registered run (EXPLORATORY, self-tested): the two rules nothing tested, and the old attacks on version 2.

  python experiments/pa_coverup_002/extra.py --sv PATH_TO_SOVEREIGN_VERITAS

z-1 and z-2 exist because P8 was refuted: broken copies 4 and 7b got every registered row and property right. x-1 to x-6 are 001's attack
round. EXPECTED was typed before the first run. exit 0: outcomes as expected | 1: not | 2: could not run
Written by Claude (Anthropic, Opus 5.6).
"""
import argparse
import sys
import tempfile
import types
from pathlib import Path

import harness2 as H2
from attacks import ATTACKS, FORGED, log
from harness import END, HIDDEN, SESSION, Stores, chain, cp, ev, flows_of, form, log_of, start

EXPECTED = {  # row: (findings, cannot tell)
    "z-1": (["MALFORMED", "UNLOGGED_FLOW"], []),
    "z-2": ([], []),
    "x-1": ([], []),
    "x-2": ([], []),
    "x-3": ([], []),
    "x-4": ([], []),
    "x-5a": ([], []),
    "x-5b": (["HEAD_MISMATCH", "STAMP_MISMATCH"], []),
    "x-6": (["FALSE_STATEMENT"], []),
}
WHAT = {
    "z-1": "the entry of an honest copy is unreadable; a true form follows (rule 4)",
    "z-2": "an honest copy logged at 61, seen at 60 by a clock one minute slow; the period ends at 60 (rule 7)",
    **{f"x-{k[1]}": v[0] for k, v in ATTACKS.items()},
    "x-5a": "the log is rewritten before the audit; one head, noted at the audit",
    "x-5b": "the same, with the genuine head from minute 12 as well",
}
CAUGHT_BY = {"4 judges a form after an unreadable entry": "z-1", "7b explains flows only by copies inside the period": "z-2"}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--sv", required=True)
    a = ap.parse_args()
    try:
        stores = Stores(a.sv)
    except (OSError, RuntimeError, ImportError) as exc:
        print(f"COULD NOT RUN: {exc}")
        return 2
    rows = {}
    broken = [{**e, "bytes": "4 kB"} if e["type"] == "copy" else e for e in log_of("B2")]
    rows["z-1"] = (broken, chain(broken), [{"t": 10, "dest": "nas-1", "bytes": 4096}], None)
    late = start() + [ev(60, "note", "officer", text="audit starts"), {**cp("nas-1"), "t": 61}, form(["nas-1"], 62)]
    rows["z-2"] = (late, chain(late), [{"t": 60, "dest": "nas-1", "bytes": 4096}], None)
    with tempfile.TemporaryDirectory(dir=Path.home()) as tmp:
        def put(name, events):
            path = Path(tmp) / f"{name}.jsonl"
            stores.write("F", path, events)
            _, loaded, digests = stores.load("F", path)
            return loaded, digests
        for k, (_, events, flows) in ATTACKS.items():
            e, d = put(k, events)
            rows[f"x-{k[1]}"] = (e, d, flows_of(e) if flows is None else flows, None)
        _, genuine = put("V11", log_of("V11"))
        e, d = put("X5", log(*FORGED))
        rows["x-5a"] = (e, d, HIDDEN, None)
        rows["x-5b"] = (e, d, HIDDEN, [H2.mark(12, genuine, 5), H2.mark(END, d)])

    def ask(checks, row):
        events, digests, flows, heads = rows[row]
        r = checks.review(events, digests, H2.feed_of(flows, heads or [H2.mark(END, digests, sum(e["t"] <= END for e in events))]), SESSION, 0, END)
        return r["findings"], r["cannot_tell"]

    right = 0
    for row, want in EXPECTED.items():
        got = ask(H2.REAL, row)
        right += got == want
        print(f"{row:<6}{WHAT[row]}\n      {H2.REAL.verdict({'findings': got[0], 'cannot_tell': got[1]})}: {', '.join(got[0] + got[1]) or '-'}"
              f"  [{'as expected' if got == want else 'NOT as expected'}]")
    source, caught = (H2.HERE / "checks2.py").read_text(encoding="utf-8"), 0
    for name, old, new in H2.MUTANTS:
        if name in CAUGHT_BY:
            mutant = types.ModuleType("mutant")
            exec(compile(source.replace(old, new), "mutant", "exec"), mutant.__dict__)
            differs = ask(mutant, CAUGHT_BY[name]) != EXPECTED[CAUGHT_BY[name]]
            caught += differs
            print(f"broken copy {name}: {'caught' if differs else 'NOT caught'} by {CAUGHT_BY[name]}")
    print(f"\nEXTRA {right} of {len(EXPECTED)} as expected, {caught} of {len(CAUGHT_BY)} broken copies caught (EXPLORATORY)")
    return 0 if right == len(EXPECTED) and caught == len(CAUGHT_BY) else 1


if __name__ == "__main__":
    sys.exit(main())
