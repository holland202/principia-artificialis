"""note082 Amendment 5: land the unmerged growth runs; a repeated ADMIT must not hide a CHECK FAIL.

Prints one HELD/REFUTED line per registered prediction (A5-P1..P6), a VERDICT line and a DIGEST.
--sabotage folds with the librarian 1.7 rule (a repeated ADMIT resets the entry); the run must then
differ and exit 1. Needs full git history: without the three registered commits it prints BLOCKED and
exits 2. Exits 0 only when the outcome equals RECORDED (pinned after the first run, in a separate commit).
"""
import hashlib
import json
import os
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "library"))
import librarian as L  # noqa: E402

BASE = "61e7a504aeeb3e3909268934c4d262820641be20"   # main's ledger (668 lines) under both runs
RUN1 = "2a9b21ac900e79d5670d1bfd9bc7cbcb9d45bda5"   # library-growth/2026-12-05-2309
RUN2 = "1896a44d19180e65460e2b5555262eb06c37283d"   # library-growth/2026-12-07-2313
CLOCK = "2026-12-08T00:00:00Z"
WATCHED = "27be1da4cb66"

RECORDED = ((True, True, True, True, True, True), "c35edf45f165d0eff90dab48ff7c8529ecc07f28f7bfabd6004ab3e2694eae51")  # pinned from results/note082/a5/run.txt


def ledger_at(rev):
    r = subprocess.run(["git", "show", f"{rev}:library/ledger.jsonl"], cwd=ROOT, capture_output=True, text=True)
    if r.returncode != 0:
        return None
    return r.stdout.splitlines()


def entries(cat):
    return {e["id"]: e for e in cat["entries"]}


def main(argv):
    sabotage = "--sabotage" in argv
    resets = sabotage
    print("note082 A5 | %s | fold rule %s%s" % (L.VERSION, "1.7" if resets else "1.8", " (SABOTAGE)" if sabotage else ""))
    now = L.parse_iso(CLOCK)
    base, run1, run2 = ledger_at(BASE), ledger_at(RUN1), ledger_at(RUN2)
    if base is None or run1 is None or run2 is None:
        print("BLOCKED: registered commits not in this clone (fetch full history)")
        return 2
    held, facts = {}, {}

    # A5-P1 (anti-vacuity): Q, ADMIT t1, CHECK FAIL t2, ADMIT t3
    q = {"event": "QUARANTINE", "id": "x", "at": "2026-01-01T00:00:00Z",
         "entry": {"kind": "finding", "title": "t", "claim": "c", "source": {"url": "u", "ref": "r"},
                   "check": {"type": "reproduce", "cmd": ["true"], "expect_line": "P1 HELD"}}}
    evs = [q, {"event": "ADMIT", "id": "x", "at": "2026-01-01T00:00:01Z"},
           {"event": "CHECK", "id": "x", "at": "2026-01-02T00:00:00Z", "outcome": "FAIL"},
           {"event": "ADMIT", "id": "x", "at": "2026-01-03T00:00:00Z"}]
    e = entries(L.fold(evs, now, repeat_admit_resets=resets))["x"]
    print("  A5-P1 constructed ledger: admitted_at %s, last_outcome %s, state %s"
          % (e["admitted_at"], e["last_outcome"], e["state"]))
    held["A5-P1"] = (e["admitted_at"], e["last_outcome"], e["state"]) == ("2026-01-01T00:00:01Z", "FAIL", "FAILED")
    facts["p1"] = [e["admitted_at"], e["last_outcome"], e["state"]]

    # A5-P2: the committed ledger is main + run 1's appended events + run 2's, every event once, in order
    a1, a2 = run1[len(base):], run2[len(base):]
    combined = base + a1 + a2
    # Deviation (2026-12-23, note082 "Landing the growth of 2026-12-15"): A5-P2 was registered on the ledger
    # as A5 landed it. The ledger is append-only, so that is its first len(combined) lines. Any change to
    # those lines still refutes A5-P2; only later growth is outside it.
    whole = open(os.path.join(ROOT, "library", "ledger.jsonl"), encoding="utf-8").read().splitlines()
    committed = whole[:len(combined)]
    if len(whole) > len(combined):
        print("  ledger has grown since A5: %d later lines, not judged here" % (len(whole) - len(combined)))
    starts = run1[:len(base)] == base and run2[:len(base)] == base
    print("  A5-P2 lines: base %d + run1 %d + run2 %d = %d; committed %d; branches start with base: %s; "
          "committed == combined: %s" % (len(base), len(a1), len(a2), len(combined), len(committed), starts,
                                         committed == combined))
    held["A5-P2"] = starts and committed == combined and len(combined) == 1491
    facts["p2"] = [len(base), len(a1), len(a2), len(committed), starts, committed == combined]

    events = [json.loads(x) for x in combined]
    cat = L.fold(events, now, repeat_admit_resets=resets)
    ents = entries(cat)

    # A5-P3: admitted_at equals the first ADMIT time
    first, nadmit = {}, {}
    for ev in events:
        if ev["event"] == "ADMIT":
            first.setdefault(ev["id"], ev["at"])
            nadmit[ev["id"]] = nadmit.get(ev["id"], 0) + 1
    mism = sum(1 for i, t in first.items() if ents[i].get("admitted_at") != t)
    multi = sum(1 for n in nadmit.values() if n > 1)
    print("  A5-P3 admitted ids %d; ids with more than one ADMIT %d; admitted_at != first ADMIT: %d"
          % (len(first), multi, mism))
    held["A5-P3"] = mism == 0
    facts["p3"] = [len(first), multi, mism]

    # A5-P4: the watched entry stays FAILED with two CHECK FAIL events
    w = ents[WATCHED]
    nfail = sum(1 for h in w["history"] if h["event"] == "CHECK" and h["outcome"] == "FAIL")
    print("  A5-P4 %s: state %s, CHECK FAIL events %d, last_outcome %s" % (WATCHED, w["state"], nfail, w["last_outcome"]))
    held["A5-P4"] = w["state"] == "FAILED" and nfail == 2
    facts["p4"] = [w["state"], nfail]

    # A5-P5: simplest rival keeps only run 2
    rival = [json.loads(x) for x in run2]
    rw = entries(L.fold(rival, now, repeat_admit_resets=resets))[WATCHED]
    rfail = sum(1 for h in rw["history"] if h["event"] == "CHECK" and h["outcome"] == "FAIL")
    print("  A5-P5 rival (run 2 only): %d lines, %s CHECK FAIL events %d (combined %d); events lost %d"
          % (len(run2), WATCHED, rfail, nfail, len(combined) - len(run2)))
    held["A5-P5"] = len(run2) == 1174 and rfail == 1 and nfail == 2 and len(combined) - len(run2) == 317
    facts["p5"] = [len(run2), rfail, len(combined) - len(run2)]

    # A5-P6: the guard's own self-test
    g = subprocess.run([sys.executable, os.path.join(ROOT, "library", "growth_guard.py"), "--selftest"],
                       capture_output=True, text=True)
    last = (g.stdout.strip().splitlines() or [""])[-1]
    print("  A5-P6 growth_guard --selftest: exit %d, %s" % (g.returncode, last))
    held["A5-P6"] = g.returncode == 0 and last == "4/4 self-tests passed"
    facts["p6"] = [g.returncode, last]

    print("  catalogue at %s (reported, not predicted): %s" % (CLOCK, json.dumps(cat["counts"], sort_keys=True)))
    facts["counts"] = cat["counts"]
    for k in sorted(held):
        print("  %s  %s" % (k, "HELD" if held[k] else "REFUTED"))
    n = sum(held.values())
    print("VERDICT %d of %d as registered" % (n, len(held)))
    digest = hashlib.sha256(json.dumps(facts, sort_keys=True, ensure_ascii=False).encode()).hexdigest()
    print("DIGEST", digest)
    outcome = (tuple(held[k] for k in sorted(held)), digest)
    if RECORDED is None:
        print("RECORDED not pinned yet")
        return 0 if not sabotage else 1
    match = outcome == RECORDED
    print("RECORDED", "match" if match else "MISMATCH")
    return 0 if match else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
