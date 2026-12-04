#!/usr/bin/env python3
"""note081 reference harness — The Receipt.

Reference code for research_notes/note081_the_receipt.md. Imports the real
engine (scripts/receipt.py) and the frozen registered corpus
(scripts/note081_corpus.py); copies neither. Prints one HELD/REFUTED line
per registered prediction, a VERDICT line and a DIGEST.

  python scripts/note081_reference.py              registered run
  python scripts/note081_reference.py --sabotage   P8: mutator disabled; must exit 1

Exit 0 only when the outcome equals RECORDED (once pinned). Standard library
only. Self-tested: Claude (Anthropic, Opus 5.5) wrote the corpus, the engine
and this harness; nothing here is independent (note081, C-INDEP).
"""

import hashlib
import json
import os
import platform
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import receipt as R  # noqa: E402
import note081_corpus as C  # noqa: E402

# Pinned in a separate commit after the first registered run (held tuple, digest).
RECORDED = ((True, True, True, True, True, True, True),
            "de12151910e9f8c5c163a889e083951e80d5ad0f9c9ef9e4e540ff58080150e8")


def run_all(sabotage=False):
    suites = {}
    for fn in C.FUNCTIONS:
        for st in C.STYLES:
            r = R.issue_receipt(C.CORPUS[fn]["code"], C.CORPUS[fn][st], _sabotage=sabotage)
            suites[(fn, st)] = r
    controls = {name: R.issue_receipt(c["code"], c["tests"], _sabotage=sabotage)
                for name, c in C.CONTROLS.items()}
    return suites, controls


def canonical(suites, controls):
    out = {"suites": {}, "controls": {}}
    for (fn, st), r in sorted(suites.items()):
        out["suites"][fn + "/" + st] = {
            "status": r["status"], "n_tests": r.get("n_tests"),
            "coverage": [r["coverage"]["hit"], r["coverage"]["total"]] if "coverage" in r else None,
            "mutants": r.get("mutants"), "killed": r.get("killed"),
            "kills_by": r.get("kills_by"), "ci95": r.get("ci95"),
            "log": [[m["line"], m["op"], m["before"], m["after"], m["outcome"], m["by"]]
                    for m in r.get("mutant_log", [])],
        }
    for name, r in sorted(controls.items()):
        out["controls"][name] = {"status": r["status"], "exit_code": r["exit_code"],
                                 "has_rate": "kill_rate" in r}
    return out


def digest(obj):
    return hashlib.sha256(json.dumps(obj, sort_keys=True, separators=(",", ":")).encode()).hexdigest()


def pooled(suites, style):
    k = sum(suites[(fn, style)].get("killed", 0) for fn in C.FUNCTIONS)
    n = sum(suites[(fn, style)].get("mutants", 0) or 0 for fn in C.FUNCTIONS)
    hit = sum(suites[(fn, style)]["coverage"]["hit"] for fn in C.FUNCTIONS)
    tot = sum(suites[(fn, style)]["coverage"]["total"] for fn in C.FUNCTIONS)
    return k, n, hit, tot


def cli_exit(code, tests):
    """Run the shipped command line on real files; return its exit code."""
    with tempfile.TemporaryDirectory() as d:
        a, b = os.path.join(d, "code.py"), os.path.join(d, "tests.py")
        with open(a, "w", encoding="utf-8") as f:
            f.write(code)
        with open(b, "w", encoding="utf-8") as f:
            f.write(tests)
        p = subprocess.run([sys.executable, os.path.join(HERE, "receipt.py"), a, b],
                           stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        return p.returncode


def main(argv):
    sabotage = "--sabotage" in argv
    print("note081 | %s | python %s | %s | budget=%d alpha=%s"
          % ("SABOTAGE (mutator disabled)" if sabotage else "registered run",
             platform.python_version(), R.ENGINE, R.BUDGET, R.ALPHA))

    suites, controls = run_all(sabotage)
    canon = canonical(suites, controls)
    dg = digest(canon)

    # ---- per-suite lines (C-FEAS / C-SYNTH: counts first) ----
    for fn in C.FUNCTIONS:
        for st in C.STYLES:
            r = suites[(fn, st)]
            c = r["coverage"]
            if "killed" in r:
                b = r["kills_by"]
                print("  %-13s %s  tests %d  cov %2d/%-2d %.4f  mutants %3d  killed %3d "
                      "(a%d e%d b%d)  rate %.4f  95%% [%.4f, %.4f]  %s"
                      % (fn, st, r["n_tests"], c["hit"], c["total"], c["rate"], r["mutants"],
                         r["killed"], b["assert"], b["error"], b["budget"], r["kill_rate"],
                         r["ci95"][0], r["ci95"][1], r["status"]))
            else:
                print("  %-13s %s  %s" % (fn, st, r["status"]))

    pools = {}
    for st in C.STYLES:
        k, n, hit, tot = pooled(suites, st)
        lo, hi = R.clopper_pearson(k, n) if n else (None, None)
        pools[st] = (k, n, hit, tot, lo, hi)
        print("  POOLED %s  killed %d of %d = %.4f  95%% [%.4f, %.4f]  coverage %d/%d = %.4f"
              % (st, k, n, k / n if n else 0.0, lo, hi, hit, tot, hit / tot))

    print("  B survivors (to be classified by hand after the run; exploration):")
    for fn in C.FUNCTIONS:
        for m in suites[(fn, "B")].get("mutant_log", []):
            if m["outcome"] == "survived":
                print("    %-13s line %d %-9s %s  ->  %s" % (fn, m["line"], m["op"], m["before"], m["after"]))

    for name, r in controls.items():
        print("  control %-15s %s  exit %d  rate reported: %s"
              % (name, r["status"], r["exit_code"], "kill_rate" in r))

    # ---- predictions ----
    held = {}

    v_blind = [fn for fn in C.FUNCTIONS
               if suites[(fn, "V")]["coverage"]["rate"] >= 0.80
               and suites[(fn, "V")].get("kill_rate", 1.0) <= 0.10]
    held["P1"] = len(v_blind) >= 2
    print("  P1 V suites with coverage >= 0.80 and kill rate <= 0.10: %d of 6 %s"
          % (len(v_blind), v_blind))

    rv = pools["V"][0] / pools["V"][1]
    re_ = pools["E"][0] / pools["E"][1]
    rb = pools["B"][0] / pools["B"][1]
    held["P2"] = rv < re_ < rb and pools["V"][5] < pools["B"][4]
    print("  P2 pooled V %.4f < E %.4f < B %.4f ; V upper %.4f < B lower %.4f"
          % (rv, re_, rb, pools["V"][5], pools["B"][4]))

    held["P3"] = rb >= 0.85
    held["P4"] = rb < 1.0
    print("  P3/P4 pooled B kill rate %.4f (P3 needs >= 0.85, P4 needs < 1.00)" % rb)

    suites2, controls2 = run_all(sabotage)
    dg2 = digest(canonical(suites2, controls2))
    held["P5"] = dg == dg2
    print("  P5 second run digest %s" % ("identical" if dg == dg2 else "DIFFERENT: " + dg2))

    want = {"no_tests": ("NOTHING RAN", 2), "no_mutants": ("NOTHING RAN", 2),
            "baseline_fails": ("BASELINE FAILS", 3)}
    p6 = True
    for name, (status, code) in want.items():
        r = controls[name]
        ce = cli_exit(C.CONTROLS[name]["code"], C.CONTROLS[name]["tests"])
        ok = r["status"] == status and r["exit_code"] == code and ce == code and "kill_rate" not in r
        p6 &= ok
        print("  P6 %-15s status %s, receipt exit %d, command-line exit %d -> %s"
              % (name, r["status"], r["exit_code"], ce, "ok" if ok else "WRONG"))
    held["P6"] = p6

    cov_ratio = (pools["V"][2] / pools["V"][3]) / (pools["B"][2] / pools["B"][3])
    kill_ratio = rv / rb if rb else float("inf")
    held["P7"] = cov_ratio >= 0.50 and kill_ratio <= 0.25
    print("  P7 coverage ratio V/B %.4f (>= 0.50)  kill-rate ratio V/B %.4f (<= 0.25)"
          % (cov_ratio, kill_ratio))

    order = ["P1", "P2", "P3", "P4", "P5", "P6", "P7"]
    for p in order:
        print("  %s  %s" % (p, "HELD" if held[p] else "REFUTED"))
    n_held = sum(held[p] for p in order)
    if sabotage:
        p8 = (not held["P2"]) and (not held["P3"])
        print("  P8  %s (sabotage: P2 and P3 must both be REFUTED)" % ("HELD" if p8 else "REFUTED"))
    print("VERDICT %d of %d as registered (P8 is --sabotage)" % (n_held, len(order)))
    print("DIGEST %s" % dg)

    outcome = (tuple(held[p] for p in order), dg)
    if RECORDED is None:
        print("RECORDED not pinned yet")
        if sabotage:
            return 1 if outcome[0] != tuple([True] * 7) else 0
        return 0
    if outcome == RECORDED:
        print("RECORDED match")
        return 0
    print("RECORDED MISMATCH")
    return 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
