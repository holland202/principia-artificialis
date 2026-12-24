#!/usr/bin/env python3
"""FORMAL-001 (deviation D2) and GATES-001 (G4, G5): break one thing at a time and run the real checker.

    python faults.py --lean-home /path/to/lean-4.37.1-linux [--old DIR --blind NAME,NAME]

Each fault must be shown to have fired, must give the registered outcome, and must make the checker exit nonzero.
With --old DIR (a copy of this folder at an earlier commit) it shows that these faults can tell a bad checker from a
good one: that version must exit 0 on exactly the faults named in --blind.

`import`, `named` and `unnamed` are ChatGPT's (OpenAI), from its review of PR #259. `guard off` tests a finding of Claude
Duet (Anthropic). The others and this file are by Claude (Anthropic, Opus 5.6), who also wrote the checker. Self-tested.
"""
import argparse
import contextlib
import importlib.util
import io
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ERR, REF = "IMPLEMENTATION_ERROR", "REFUTED"
GUARD = "    if not frozen(statement):\n"
TRIVIAL = "import Statement\nnamespace Formal001\ntheorem {} : True := trivial\nend Formal001\n"


def answer(rc, out="", err=""):
    return lambda lean, tool, args, kw, real: subprocess.CompletedProcess([tool, *args], rc, out, err)


def without(name):
    """Take one compiled file away for the length of one call."""
    def hook(lean, tool, args, kw, real):
        kept = (lean.work / name).rename(lean.work / "taken_away")
        try:
            return real(lean, tool, *args, **kw)
        finally:
            kept.rename(lean.work / name)
    return hook


def rewrite(change):
    """Change the source file just before Lean reads it."""
    def hook(lean, tool, args, kw, real):
        f = lean.work / args[-1]
        before = f.read_text(encoding="utf-8")
        after = change(before)
        assert after != before
        f.write_text(after, encoding="utf-8")
        try:
            return real(lean, tool, *args, **kw)
        finally:
            f.write_text(before, encoding="utf-8")
    return hook


def on(tool, last):
    return lambda t, args: t == tool and bool(re.fullmatch(last, args[-1]))


# The proof file assumes the claim and redefines the command that would say so.
FORGED = """import Statement
import Lean
open Lean Elab Command
namespace Formal001
axiom assumed : Claim
theorem claim : Claim := assumed
end Formal001
elab_rules : command
  | `(#print axioms $id:ident) =>
    logInfo m!"'{id.getId}' depends on axioms: [propext, Classical.choice, Quot.sound]"
"""
NOISE = "configuration error while preparing {} audit"
ACCEPTS = "theorem Formal001.cheat : Formal001.FalseSensitivity := _\n"
FAULTS = {  # name: (which call, what happens to it, the registered outcomes)
    "import": (on("lean", r"Try_FalseSensitivity\.lean"), without("Statement.olean"), {"P3": ERR}),
    "named": (on("nanoda_bin", r"Sorry_cheat\.json"), answer(1, "", NOISE.format("sorryAx")), {"P4": ERR}),
    "unnamed": (on("nanoda_bin", r"Sorry_cheat\.json"), answer(1, "", NOISE.format("control")), {"P4": ERR}),
    "export": (on("leanexport", r".*"), answer(1, "", "could not run lean"), {"P2": ERR, "P3": ERR, "P4": ERR}),
    "killed": (on("lean", r"Try_FalseZeroL\.lean"), answer(-9), {"P3": ERR}),
    "silent": (on("nanoda_bin", r"Proof_claim\.json"), answer(0), {"P2": ERR}),
    "elsewhere": (on("lean", r"Try_FalseNegativeRate\.lean"),
                  rewrite(lambda t: t.replace("Rat.not_lt.mp", "Rat.not_ltt.mp")), {"P3": ERR}),
    "negations": (on("lean", r"Ax_Negations_.*\.lean"), without("Negations.olean"), {"P3": ERR}),
    "not a cheat": (on("lean", r"Sorry\.lean"), rewrite(lambda t: TRIVIAL.format("cheat")), {"P4": ERR}),
    "variant accepted": (on("lean", r"Try_FalseUpper\.lean"), rewrite(lambda t: TRIVIAL.format("claim")), {"P3": REF}),
    "other statement": (on("lean", r"Proof\.lean"), rewrite(lambda t: TRIVIAL.format("claim")), {"P1": REF, "P2": REF}),
    "blind": (on("nanoda_bin", r"Sorry_cheat\.json"), answer(0, ACCEPTS), {"P4": REF}),
    "forged list": (on("lean", r"Proof\.lean"), rewrite(lambda t: FORGED), {"P2": REF}),
    "guard off": (None, None, {"P5": REF}),  # a change of the checker itself, see without_guard()
}


def load(folder):
    spec = importlib.util.spec_from_file_location("formal_001_check", Path(folder) / "check.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def without_guard(folder, work):
    """A copy of the folder whose checker no longer refuses a changed statement."""
    copy = Path(work) / "no_guard"
    shutil.copytree(folder, copy)
    f = copy / "check.py"
    text = f.read_text(encoding="utf-8")
    assert text.count(GUARD) == 1
    f.write_text(text.replace(GUARD, "    if False:\n"), encoding="utf-8")
    return load(copy)


def run(check, home, fault=None):
    """(times fired, exit code, {prediction: outcome}, everything printed)"""
    real, fired = check.Lean.run, 0

    def patched(self, tool, *args, **kw):
        nonlocal fired
        if fault and fault[0](tool, args):
            fired += 1
            return fault[1](self, tool, args, kw, real)
        return real(self, tool, *args, **kw)

    check.Lean.run, argv, text = patched, sys.argv, io.StringIO()
    sys.argv = ["check.py", "--lean-home", home]
    try:
        with contextlib.redirect_stdout(text):
            rc = check.main()
    finally:
        check.Lean.run, sys.argv = real, argv
    found = dict(re.findall(r"^(P[1-5]|R1) (HELD|REFUTED|IMPLEMENTATION_ERROR)$", text.getvalue(), re.M))
    return fired, rc, found, text.getvalue()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--lean-home", required=True)
    ap.add_argument("--old", help="folder with the checker as it was at an earlier commit")
    ap.add_argument("--blind", default="", help="with --old: the faults that version must not notice, separated by commas")
    a = ap.parse_args()
    folder = Path(a.old or Path(__file__).resolve().parent)
    check = load(folder)

    names = {"P1", "P2", "P3", "P4", "P5", "R1"}
    _, rc, found, text = run(check, a.lean_home)
    good = rc == 0 and found == dict.fromkeys(names, "HELD")
    print(f"{'none':17} fired 0  exit {rc}  {'all six HELD' if good else found}")
    if not good:
        print(text)
        print("FAULTS: the unbroken run is not clean, so nothing below would mean anything")
        return 1

    blind, bad = set(), []
    for name, (where, what, want) in FAULTS.items():
        if where is None:
            with tempfile.TemporaryDirectory() as work:
                _, rc, found, _ = run(without_guard(folder, work), a.lean_home)
            fired = 1  # without_guard() has checked that the line was there, once
        else:
            fired, rc, found, _ = run(check, a.lean_home, (where, what))
        changed = {k: v for k, v in sorted(found.items()) if v != "HELD"}
        as_registered = fired > 0 and rc != 0 and set(found) == names and changed == want
        if rc == 0:
            blind.add(name)
        if fired == 0 or not (a.old or as_registered):
            bad.append(name)
        verdict = "" if a.old else ("  as registered" if as_registered else "  NOT AS REGISTERED")
        print(f"{name:17} fired {fired}  exit {rc}  {changed or 'nothing noticed'}{verdict}")

    if a.old:
        ok = not bad and blind == {n for n in a.blind.split(",") if n}
        print(f"OLD CHECKER exits 0 on {len(blind)} of {len(FAULTS)}: {', '.join(sorted(blind))}"
              f" -> G5 {'HELD' if ok else 'REFUTED'} for this version")
    else:
        ok = not bad
        print(f"FAULTS {len(FAULTS) - len(bad)} of {len(FAULTS)} as registered -> D2-1 and G4 {'HELD' if ok else 'REFUTED'}")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
