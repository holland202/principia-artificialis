#!/usr/bin/env python3
"""
note063_reference.py -- Evidence-Bound Learning Loop (EBLL) reference experiment.

Prints every number claimed in research_notes/note063_evidence_bound_learning_loop.md.

    python3 scripts/note063_reference.py

Dependency-light: stdlib only (ebll package is pure stdlib).
Deterministic. No training. No deployment.
"""

import sys
import os

# Allow running from repo root
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from ebll.experiment import run_reference_experiment

CLAIMED = {
    "n_decisions": "15",
    "n_outcomes": "15",
    "n_dev": "8",
    "n_heldout": "7",
    "H1_dev_result": "SUPPORTED",
    "H1_held_result": "SUPPORTED",
    "H2_held_result": "REFUTED",
    "H2_refutations_retained": "True",
    "H2_promotion": "REJECTED",
    "history_immutable": "True",
}


def main() -> int:
    print("note063_reference.py -- EBLL reference experiment")
    print("Status: Draft, verified reference code")
    print("Validity axes: mathematical=yes, implementation=yes, empirical=synthetic only")
    print()
    r = run_reference_experiment(code_revision="note063-0.1.0")
    for k in sorted(r.keys()):
        print(f"{k}: {r[k]}")
    # What the note claims, beside what the experiment returned. Until 2026-12-29 these lines were fixed text.
    print()
    print("--- claimed numbers ---")
    for k in CLAIMED:
        print(f"{k}: {r.get(k)}")
    wrong = [k for k, v in CLAIMED.items() if str(r.get(k)) != v]
    for k in wrong:
        print(f"NOT AS CLAIMED {k}: the note says {CLAIMED[k]}")
    return 1 if wrong else 0


if __name__ == "__main__":
    sys.exit(main())
