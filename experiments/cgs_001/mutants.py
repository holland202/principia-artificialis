#!/usr/bin/env python3
"""CGS-001 checker mutation test. Each mutant edits one rule of scripts/note080_reference.py;
the instrument's self-test must fail (exit nonzero) on every mutant except the declared equivalent one.
Exit 0 only if that holds. Mutants are written to a temporary directory, never into the repository."""
import pathlib
import subprocess
import sys
import tempfile

ROOT = pathlib.Path(__file__).resolve().parents[2]
SRC = (ROOT / "scripts" / "note080_reference.py").read_text()

MUTANTS = {
    "M1 skip last wire pair": ("for w in range(n - 1))", "for w in range(n - 2))"),
    "M2 min/max swapped": ("a & b, a | b", "a | b, a & b"),
    "M3 forbidden ignored": ("if (i, j) in forb:", "if False:"),
    "M4 i<j not enforced": ("0 <= i < j < n", "0 <= i < n and 0 <= j < n"),
    "M5 bool accepted": ("and not isinstance(x, bool)", ""),
    "M7 ALARM bound removed": ("if n in KNOWN_OPTIMUM_UNRESTRICTED and len(pairs)", "if False and len(pairs)"),
    # Equivalent: reversing which bit feeds which wire only relabels the 2**n input vectors.
    "M6 wire bit order reversed (EQUIVALENT)": ("if (v >> w) & 1:", "if (v >> (n - 1 - w)) & 1:"),
}
EQUIVALENT = {"M6 wire bit order reversed (EQUIVALENT)"}

bad = 0
with tempfile.TemporaryDirectory() as d:
    for name, (a, b) in MUTANTS.items():
        if SRC.count(a) != 1:
            print(f"{name}: CANNOT APPLY (pattern count {SRC.count(a)})")
            bad += 1
            continue
        path = pathlib.Path(d) / "mutant.py"
        path.write_text(SRC.replace(a, b))
        rc = subprocess.run([sys.executable, "-I", str(path)], capture_output=True, text=True).returncode
        killed = rc != 0
        expected = name not in EQUIVALENT
        print(f"{name}: {'KILLED' if killed else 'SURVIVED'}{'' if killed == expected else '  <-- UNEXPECTED'}")
        bad += killed != expected
print(f"MUTANTS {'PASS' if bad == 0 else 'FAIL'}")
sys.exit(1 if bad else 0)
