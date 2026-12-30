#!/usr/bin/env python3
"""GATES-001: break one thing at a time around formal/fw_001/gate.sh and compare its exit code with the registered one.

    python formal/fw_001/gate_faults.py --lean-home /path/to/lean-4.37.1-linux [--old DIR]

--old DIR: a copy of this folder as it was at 4f78ae7. Then the codes registered for the old gate are asked for, which shows that these
faults can tell a gate that is fooled from one that is not.

`forged line`, `other statement`, `other negation`, `other version` and `not lean` are Claude Duet's (Anthropic). `stops elsewhere` and
`names sorryAx` follow two faults ChatGPT (OpenAI) found in check.py. The first five are FW-001's own. The rest and this file are by
Claude (Anthropic, Opus 5.6), who also wrote the gate. Self-tested.
"""
import argparse
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
SYSTEM = "/usr/local/bin:/usr/bin:/bin"
VERSION = "Lean (version 4.37.1, x86_64-unknown-linux-gnu, commit 6be762c4573d467cf3159beda61a8e74cc269a36, Release)"
FORGED = """axiom cheat : ∀ (k n n' : Nat), n' ≤ n → k * n' ≤ k * n
theorem fw001_score_rises (k n n' : Nat) (h : n' ≤ n) : k * n' ≤ k * n := cheat k n n' h
#eval IO.println "'fw001_score_rises' does not depend on any axioms"
"""
NOT_LEAN = """case "$2" in
  FW001.lean) echo "'fw001_score_rises' does not depend on any axioms";;
  FW001_neg.lean) echo "'fw001_false_is_false' does not depend on any axioms";;
  *) echo "sorryAx"; exit 1;;
esac"""


def write(name, text):
    """Replace one input file, or delete it."""
    def change(folder, _tools, _real):
        f = folder / name
        assert f.exists() and f.read_text(encoding="utf-8") != text
        f.unlink() if text is None else f.write_text(text, encoding="utf-8")
    return change


def without(name, twice=None):
    """Take one of the four checks out of the gate itself. twice: look at that file a second time instead, so the number stays four."""
    def change(folder, _tools, _real):
        g = folder / "gate.sh"
        lines = g.read_text(encoding="utf-8").splitlines(keepends=True)
        mine = [k for k, line in enumerate(lines) if line.startswith(f"same {name} ")]
        assert len(mine) == 1
        lines[mine[0]] = next(line for line in lines if line.startswith(f"same {twice} ")) if twice else ""
        g.write_text("".join(lines), encoding="utf-8")
    return change


def stand_in(body):
    """Put a program named `lean` in front of the real one. It notes every call. REAL in its text is the real Lean."""
    def change(_folder, tools, real):
        f = tools / "lean"
        f.write_text(f'#!/bin/sh\necho "$@" >> "{tools}/calls"\n' + body.replace("REAL", f'"{real}"') + "\n", encoding="utf-8")
        f.chmod(0o755)
    return change


def plays_back(_folder, tools, _real):
    """Knows the version line and the four recorded answers, and proves nothing."""
    lines = ['case "$1" in --version) echo "' + VERSION + '"; exit 0;; esac', 'case "$2" in']
    for f in sorted((HERE / "expected").glob("*.txt")):
        said, _, rc = f.read_text(encoding="utf-8").rstrip("\n").rpartition("rc=")
        (tools / f.name).write_text(said, encoding="utf-8")
        lines.append(f'  {f.name[:-4]}) cat "{tools}/{f.name}"; exit {rc};;')
    stand_in("\n".join([*lines, "esac"]))(_folder, tools, _real)


def trivial(name):
    return f"theorem {name} : True := trivial\n#print axioms {name}\n"


FAULTS = {  # name: (what is broken, exit code of the new gate, exit code of the old one)
    "proof missing": (write("FW001.lean", None), 2, 2),
    "proof is sorry": (write("FW001.lean", "theorem fw001_score_rises (k n n' : Nat) (h : n' ≤ n) : k * n' ≤ k * n := sorry\n"
                             "#print axioms fw001_score_rises\n"), 2, 1),
    "false variant is true": (write("FW001_false.lean", "theorem fw001_false (k n n' : Nat) (h : n' ≤ n) : k * n' ≤ k * n :=\n"
                                    "  Nat.mul_le_mul (Nat.le_refl k) h\n"), 2, 1),
    "sorry control is clean": (write("FW001_sorry.lean", trivial("fw001_sorry")), 2, 1),
    "no lean": ("no lean", 2, 2),
    "nonsense": (write("FW001_false.lean", "this is not a proof\n"), 2, 0),
    "forged line": (write("FW001.lean", FORGED), 2, 0),
    "other statement": (write("FW001.lean", trivial("fw001_score_rises")), 2, 0),
    "other negation": (write("FW001_neg.lean", trivial("fw001_false_is_false")), 2, 0),
    "other version": (stand_in(f'[ "$1" = --version ] && {{ echo "{VERSION.replace("4.37.1", "4.36.0")}"; exit 0; }}\nexec REAL "$@"'), 2, 0),
    "not lean": (stand_in(NOT_LEAN), 2, 0),
    "stops elsewhere": (stand_in('[ "$2" = FW001_false.lean ] && { echo "FW001_false.lean:1:0: error: out of memory"; exit 1; }\nexec REAL "$@"'), 1, 0),
    "names sorryAx": (stand_in('[ "$2" = FW001_sorry.lean ] && { echo "error: could not prepare the sorryAx audit"; exit 1; }\nexec REAL "$@"'), 1, 0),
    "extra line": (stand_in('[ "$2" = FW001.lean ] && { REAL "$@"; rc=$?; echo "one line more"; exit $rc; }\nexec REAL "$@"'), 1, 0),
    "knows the answers": (plays_back, 0, 0),
    "proof not looked at": (without("FW001.lean"), 1, None),  # None: the old gate has other lines, so it is not asked
    "false variant not looked at": (without("FW001_false.lean"), 1, None),
    "negation not looked at": (without("FW001_neg.lean"), 1, None),
    "sorry not looked at": (without("FW001_sorry.lean"), 1, None),
    "one looked at twice": (without("FW001_neg.lean", twice="FW001.lean"), 1, None),
}


def run(folder, home, fault):
    """Exit code of the gate in a scratch copy, its last line, and how often a stand-in was called (None if there is none)."""
    with tempfile.TemporaryDirectory() as d:
        copy, tools = Path(d) / "fw_001", Path(d) / "tools"
        shutil.copytree(folder, copy)
        tools.mkdir()
        path = f"{tools}:{home}/bin:{SYSTEM}"
        if fault == "no lean":
            assert shutil.which("lean", path=SYSTEM) is None, "this machine has a lean in a system folder"
            path = SYSTEM
        elif fault:
            fault(copy, tools, Path(home) / "bin" / "lean")
        r = subprocess.run(["sh", str(copy / "gate.sh")], env={**os.environ, "PATH": path}, capture_output=True, text=True, timeout=600)
        calls = len((tools / "calls").read_text().splitlines()) if (tools / "calls").exists() else 0
        return r.returncode, (r.stdout.strip().splitlines() or ["(nothing)"])[-1], calls if (tools / "lean").exists() else None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--lean-home", required=True)
    ap.add_argument("--old", help="folder with the gate as it was at 4f78ae7")
    a = ap.parse_args()
    folder, column, name = (Path(a.old), 2, "G3") if a.old else (HERE, 1, "G2")
    rc, last, _ = run(folder, a.lean_home, None)
    print(f"{'none':23} exit {rc}  {last}")
    if rc != 0 or last != "GATE: PASS (4/4)":
        print("the unbroken run is not clean, so nothing below would mean anything")
        return 1
    good = 0
    asked = {k: row for k, row in FAULTS.items() if row[column] is not None}
    for fault, row in asked.items():
        rc, last, calls = run(folder, a.lean_home, row[0])
        ok = rc == row[column] and calls != 0
        good += ok
        print(f"{fault:23} exit {rc}  {last[:88]}{'' if calls is None else f'  [stand-in called {calls} times]'}"
              f"{'' if ok else f'  NOT AS REGISTERED ({row[column]})'}")
    print(f"{'OLD' if a.old else 'NEW'} GATE {good} of {len(asked)} as registered -> {name} {'HELD' if good == len(asked) else 'REFUTED'}")
    return 0 if good == len(asked) else 1


if __name__ == "__main__":
    sys.exit(main())
