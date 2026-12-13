"""note082 Amendment 4: VERDICT lines need numerator <= denominator.

Prints one HELD/REFUTED line per registered prediction (A4-P1..P4), a VERDICT line and a DIGEST.
--sabotage parses with the Amendment 2 grammar everywhere; the run must then differ and exit 1.
Exits 0 only when the outcome equals RECORDED (pinned after the first run, in a separate commit).
"""
import hashlib
import json
import os
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "library"))
import librarian as L  # noqa: E402

A4_LEDGER_EVENTS = 654  # the ledger at 62e2c4e, the commit that recorded the A4 run

RECORDED = ((True, True, True, True), "03cc484bd7b3643aab6b5b837f2d72f101ee982b32407a305d1a9b19fd047cd6")  # pinned from results/note082/a4/run.txt


def main(argv):
    sabotage = "--sabotage" in argv
    g = "A2" if sabotage else "A4"
    print("note082 A4 | %s | grammar %s%s" % (L.VERSION, g, " (SABOTAGE)" if sabotage else ""))
    held, facts = {}, {}

    # A4-P1: the 16 registered self-test cases, parsed with the grammar in force
    ok = 0
    for line, want in L.PARSER_CASES:
        got = L.parse_line(line, g)
        ok += (got[0] if got else None) == want
    print("  A4-P1 parser self-test: %d of %d" % (ok, len(L.PARSER_CASES)))
    held["A4-P1"] = ok == len(L.PARSER_CASES) == 16
    facts["p1"] = [ok, len(L.PARSER_CASES)]

    # A4-P2 (control): the A2 grammar still reads the impossible count as a VERDICT fact
    ctrl = L.parse_line("VERDICT 8 of 3 as registered", "A2")
    print("  A4-P2 A2 grammar on 'VERDICT 8 of 3 as registered':", ctrl)
    held["A4-P2"] = ctrl == ("verdict",)
    facts["p2"] = list(ctrl) if ctrl else None

    # A4-P3: every distinct expect_line in the ledger parses to the same kind under A2 and the grammar in force
    events = L.read_ledger()
    # Deviation recorded in note082 Amendment 5 (2026-12-13): A4-P3 was registered on the ledger as it
    # stood when A4 ran (654 events at 62e2c4e). The ledger is append-only, so that is its first 654
    # events; reading the whole live ledger made the replay fail as soon as the library grew.
    a4_events = events[:A4_LEDGER_EVENTS]
    lines = sorted({e["entry"]["check"]["expect_line"] for e in a4_events if e["event"] == "QUARANTINE"
                    and e["entry"]["check"]["type"] == "reproduce"})
    kind = lambda ln, gr: (L.parse_line(ln, gr) or ("none",))[0]
    changed = [ln for ln in lines if kind(ln, "A2") != kind(ln, g)]
    counts = {}
    for ln in lines:
        counts[kind(ln, g)] = counts.get(kind(ln, g), 0) + 1
    print("  A4-P3 distinct expect_lines: %d; kinds %s; changed vs A2: %d" % (len(lines), dict(sorted(counts.items())), len(changed)))
    for ln in changed:
        print("    changed:", ln)
    held["A4-P3"] = len(lines) == 49 and not changed
    facts["p3"] = [len(lines), sorted(counts.items()), changed]

    # A4-P4: run 1 and A1 replay to RECORDED; the committed catalogue is the fold of the committed ledger
    rcs = []
    for extra in ([], ["--set", "a1"]):
        p = subprocess.run([sys.executable, os.path.join(ROOT, "scripts", "note082_reference.py")] + extra,
                           cwd=ROOT, capture_output=True, text=True)
        rcs.append(p.returncode)
    cat = json.load(open(os.path.join(ROOT, "library", "catalog.json"), encoding="utf-8"))
    fold_ok = L.catalog_digest(L.fold(events, L.parse_iso(cat["built_at"]))) == L.catalog_digest(cat)
    print("  A4-P4 replay exit codes run1/a1: %s; catalogue is the fold of the ledger: %s" % (rcs, fold_ok))
    held["A4-P4"] = rcs == [0, 0] and fold_ok
    facts["p4"] = [rcs, fold_ok]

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
