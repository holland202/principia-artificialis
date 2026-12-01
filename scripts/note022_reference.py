#!/usr/bin/env python3
"""note022_reference.py - prints every number note #022 cites from QFI-001 (experiment 2 on one stand-in).

What it does, in this order (NumPy only, no model, about a second):
  1. Instrument: the QFI-001 reference code (experiments/qfi_001/qfi_ref.py, imported, not copied) on three closed
     forms (qubit rotation, commuting family, pure qubit). It also runs the public cases (must pass) and the A16
     must-fail cases (must fail) through experiments/qfi_001/run_cases.py.
  2. Record: results/qfi_001/q6/results.json, which q5_run.py at 97150f7 wrote in the Q6 confirmatory run. Its
     sha256 is checked. Then the gains G = (SSE_A - SSE_B) / SSE_A and the exact binomial tails are recomputed from
     the recorded SSE, N and k, and must match the recorded values to 1e-12.

It does NOT rerun the model. The model run is `python -I experiments/qfi_001/q5_run.py --split test --q5-results
results/qfi_001/q5/rerun_a3/results.json` (needs torch, transformers and network access to huggingface.co).

  python scripts/note022_reference.py              exit 0 when every check holds
  python scripts/note022_reference.py --sabotage   perturbs one recorded SSE by 1% before recomputing; must exit 1

Author: Claude (Anthropic, Opus 5.5), QFI-001 Q7. SELF-TESTED: the author of the code it checks wrote it.
"""
import hashlib
import json
import math
import os
import subprocess
import sys

import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
QFI = os.path.join(ROOT, "experiments", "qfi_001")
sys.path.insert(0, QFI)
import qfi_ref  # noqa: E402

Q6_JSON = os.path.join(ROOT, "results", "qfi_001", "q6", "results.json")
Q6_SHA = "6cce420624d8d06a19bde6e9b44e7132954240ef1d18643f302a748b29e122dc"
Q5_JSON = os.path.join(ROOT, "results", "qfi_001", "q5", "rerun_a3", "results.json")
Q5_SHA = "a2af0db90934bb60eeb85efd5db5cb073ed5f522157268347d162085957a6a32"


def sha256(path):
    with open(path, "rb") as fh:
        return hashlib.sha256(fh.read()).hexdigest()


def tail(n, k):
    """P(Binom(n, 1/2) >= k), exact."""
    return sum(math.comb(n, i) for i in range(k, n + 1)) / 2 ** n


def main():
    sabotage = "--sabotage" in sys.argv[1:]
    ok = {}

    # 1. instrument
    t = 0.3
    fq, fc, fr = qfi_ref.qfi_split(qfi_ref.c1_rho(t), qfi_ref.c1_drho(t))
    print(f"C1 qubit rotation (r = 0.6): F_Q {fq:.12f} F_C {abs(fc):.3e} F_R {fr:.12f} (closed form 0.36, 0, 0.36)")
    ok["C1"] = abs(fq - 0.36) < 1e-10 and abs(fc) < 1e-10 and abs(fr - 0.36) < 1e-10
    fq, fc, fr = qfi_ref.qfi_split(qfi_ref.c2_rho(t), qfi_ref.c2_drho(t))
    p, dp = qfi_ref.c2_p(t), (qfi_ref.c2_p(t + 1e-6) - qfi_ref.c2_p(t - 1e-6)) / 2e-6
    var = float(np.sum(dp ** 2 / p))
    print(f"C2 commuting family: F_Q {fq:.9f} F_C {fc:.9f} F_R {abs(fr):.3e} (classical Fisher of p {var:.9f})")
    ok["C2"] = abs(fq - fc) < 1e-10 and abs(fr) < 1e-10 and abs(fq - var) < 1e-6
    fq, fc, fr = qfi_ref.qfi_split(qfi_ref.c3_rho(t), qfi_ref.c3_drho(t))
    print(f"C3 pure qubit: F_Q {fq:.12f} (closed form 4)")
    ok["C3"] = abs(fq - 4.0) < 1e-10
    for name, path, want_rc in (("public", "public.jsonl", 0), ("must-fail", "a16_must_fail.jsonl", 1)):
        r = subprocess.run([sys.executable, "-I", os.path.join(QFI, "run_cases.py"), os.path.join(QFI, "cases", path)],
                           capture_output=True, text=True)
        line = next((x for x in r.stdout.splitlines() if x.startswith("cases ")), "")
        print(f"cases {name}: rc {r.returncode} ({line.split(', impl')[0]}); expected rc {want_rc}")
        ok[f"cases {name}"] = r.returncode == want_rc and bool(line)

    # 2. record
    for name, path, want in (("Q5 rerun (frozen coefficients, l*)", Q5_JSON, Q5_SHA), ("Q6", Q6_JSON, Q6_SHA)):
        got = sha256(path)
        print(f"{name} results.json sha256 {got} -> {'MATCH' if got == want else 'MISMATCH'}")
        ok[f"sha {name}"] = got == want
    q5, q6 = json.load(open(Q5_JSON)), json.load(open(Q6_JSON))
    print(f"l* {q5['l_star']}; tau_q4 {q6['tau_q4']}; Q6 gates passed {sum(v is True for v in q6['gates'].values())} "
          f"of {len(q6['gates'])}; DIGEST {q6['digest']}")
    ok["gates"] = all(v is True for v in q6["gates"].values())
    for model in ("trained", "step0"):
        for arm in ("real", "pc", "nc"):
            h = q6["h1_test"][model][arm]
            sse_b = h["SSE_B"] * (1.01 if sabotage and model == "trained" and arm == "real" else 1.0)
            g = (h["SSE_A"] - sse_b) / h["SSE_A"]
            p = tail(h["N"], h["k"])
            match = abs(g - h["G"]) < 1e-12 and abs(p - h["p"]) < 1e-12 * max(1.0, h["p"]) + 1e-300
            ok[f"{model} {arm}"] = match
            gains = " ".join(f"{f} {v:.4f}" for f, v in h["frame_gain"].items())
            print(f"{model:7s} {arm:4s}: G {g:.6f} ({100 * g:.2f}%) k {h['k']}/{h['N']} p {p:.6g} frames>0 {h['m']} of 6 "
                  f"-> {h['outcome']}; recomputed {'matches' if match else 'DOES NOT MATCH'} the record")
            if arm == "real":
                print(f"    frame gains: {gains}")
    hp, ho = q6["h2_P"], q6["h2_own"]
    d = np.array(hp["d"])
    k2 = int(np.sum(d > 0))
    p2 = tail(len(d), k2)
    ok["H2"] = k2 == hp["k"] and abs(p2 - hp["p"]) < 1e-12 and hp["d"] == ho["d"]
    print(f"H2-P: |P| {len(d)} k {k2} p {p2:.6g} median d {float(np.median(d)):.6g} -> {hp['outcome']}; "
          f"H2-own -> {ho['outcome']}; arrays identical {hp['d'] == ho['d']}")
    print(f"Q6 VERDICT {q6['verdict']} (Q4_PREREG rule {q6['verdict_registered']}; Amendment 1 rule "
          f"{q6['verdict_amend1']}); OUTCOME-SCREENED {q6['outcome_screened']}")

    bad = [k for k, v in ok.items() if not v]
    print(f"checks {len(ok) - len(bad)} of {len(ok)}" + (f"; failed: {', '.join(bad)}" if bad else ""))
    print("VERDICT " + ("PASS" if not bad else "FAIL"))
    return 0 if not bad else 1


if __name__ == "__main__":
    sys.exit(main())
