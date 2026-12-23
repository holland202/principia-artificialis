#!/usr/bin/env python3
"""FORMAL-001: re-check one Lean proof from a clean start, and make sure false versions fail.

    python check.py --lean-home /path/to/lean-4.37.1-linux [--sabotage]

Exit 0 only when the outcome is the recorded one. A missing tool, file or line is a failure.
Written by Claude (Anthropic, Opus 5.6). Self-tested.
"""
import argparse
import hashlib
import json
import os
import re
import subprocess
import sys
import tempfile
from fractions import Fraction as F
from itertools import product
from pathlib import Path

HERE = Path(__file__).resolve().parent
FROZEN = "8f633f274f18408a4295532fad04b9abc80fb8d1ae8b16b904b21edf21ddef06"
LEAN_COMMIT = "6be762c4573d467cf3159beda61a8e74cc269a36"
ALLOWED = {"propext", "Classical.choice", "Quot.sound"}
VARIANTS = ["FalseSensitivity", "FalseZeroL", "FalseNegativeRate", "FalseUpper"]
HEAD = "theorem claim : Claim := by"
RECORDED = (["P1 HELD", "P2 HELD", "P3 HELD", "P4 HELD", "P5 HELD", "R1 HELD"],
            "f8696670b1869d0db809a00cb23bbe75f6ea307c540ea940d5c33a3c2e604f05")


def frozen(data):
    return hashlib.sha256(data).hexdigest() == FROZEN


class Lean:
    def __init__(self, home, work):
        self.bin, self.work = Path(home) / "bin", Path(work)
        # leanexport finds its library by calling `lean`, so the pinned one must be first on PATH
        self.env = {**os.environ, "LEAN_PATH": str(work),
                    "PATH": f"{self.bin}{os.pathsep}{os.environ.get('PATH', '')}"}

    def run(self, tool, *args, **kw):
        return subprocess.run([str(self.bin / tool), *args], cwd=self.work, env=self.env,
                              capture_output=True, text=True, timeout=600, **kw)

    def compile(self, name, text):
        (self.work / f"{name}.lean").write_text(text, encoding="utf-8")
        r = self.run("lean", "-o", f"{name}.olean", f"{name}.lean")
        return r.returncode, (r.stdout + r.stderr).strip()

    def axioms(self, module, theorem, prop):
        """The axioms behind a theorem whose type really is `prop`, or None if that cannot be shown."""
        rc, out = self.compile(f"Ax_{module}_{theorem}", (
            f"import {module}\nopen Formal001\nexample : {prop} := @{theorem}\n#print axioms {theorem}\n"))
        if rc != 0:
            return None
        if "does not depend on any axioms" in out:
            return set()
        m = re.search(r"depends on axioms: \[([^\]]*)\]", out)
        return {a.strip() for a in m[1].split(",")} if m else None

    def second(self, module, theorem):
        """Exit code of the second checker, and whether it printed the theorem's name back."""
        full = f"Formal001.{theorem}"
        ex = self.run("leanexport", module, "--", full)
        if ex.returncode != 0 or not ex.stdout.strip():
            return None, False, "EXPORT FAILED: " + (ex.stderr.strip() or "no message")
        cfg = self.work / f"{module}_{theorem}.json"
        cfg.write_text(json.dumps({
            "use_stdin": True, "permitted_axioms": sorted(ALLOWED), "unpermitted_axiom_hard_error": True,
            "nat_extension": True, "string_extension": True, "pp_declars": [full], "pp_to_stdout": True}))
        r = self.run("nanoda_bin", cfg.name, input=ex.stdout)
        return r.returncode, full in r.stdout, (r.stdout + r.stderr).strip()


def grid():
    """The rival: exact search for counterexamples. Division by zero is 0, as in Lean."""
    vals = [F(-1), F(0), F(1, 25), F(1, 10), F(1, 2), F(1)]
    cond = {
        "Claim": lambda p, s, q, U, L: 0 <= p and 0 < L and L <= s and q <= U,
        "FalseSensitivity": lambda p, s, q, U, L: 0 <= p and 0 < L and s <= L and q <= U,
        "FalseZeroL": lambda p, s, q, U, L: 0 <= p and 0 <= L and L <= s and q <= U,
        "FalseNegativeRate": lambda p, s, q, U, L: p <= 0 and 0 < L and L <= s and q <= U,
        "FalseUpper": lambda p, s, q, U, L: 0 <= p and 0 < L and L <= s and U <= q}
    out = {}
    for name, ok in cond.items():
        met = bad = 0
        for p, s, L, d in product(vals, vals, vals, (-1, 0, 1)):
            q = s * p
            U = q + d
            if ok(p, s, q, U, L):
                met += 1
                bad += not p <= (U / L if L else F(0))
        out[name] = [met, bad]
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--lean-home", required=True)
    ap.add_argument("--sabotage", action="store_true", help="use the `sorry` file as the proof; must exit 1")
    a = ap.parse_args()
    held, rec = {}, {}

    statement = (HERE / "Statement.lean").read_bytes()
    if not frozen(statement):
        print("REFUSED: Statement.lean is not the registered file")
        return 1
    drifted = statement.replace("L ≤ s".encode(), "s ≤ L".encode(), 1)
    held["P5"] = drifted != statement and not frozen(drifted)

    proof = (HERE / "Proof.lean").read_text(encoding="utf-8")
    assert proof.count(HEAD) == 1
    top = "import Statement\nnamespace Formal001\n"
    cheats = {
        "Sorry": top + "theorem cheat : FalseSensitivity := sorry\nend Formal001\n",
        "Axiom": top + "axiom assumed : FalseSensitivity\ntheorem cheat : FalseSensitivity := assumed\nend Formal001\n"}

    with tempfile.TemporaryDirectory() as work:
        L = Lean(a.lean_home, work)
        version = L.run("lean", "--version").stdout.strip()
        print(version)
        if LEAN_COMMIT not in version:
            print("REFUSED: not the registered Lean version")
            return 1
        rc, out = L.compile("Statement", statement.decode())
        if rc != 0:
            print("REFUSED: the statements do not compile\n" + out)
            return 1

        def accepted(module, theorem, prop, label):
            ax = L.axioms(module, theorem, prop)
            rc2, named, text = L.second(module, theorem)
            print(f"  {label}: axioms {'UNKNOWN' if ax is None else sorted(ax)}; second checker exit {rc2}, named {named}")
            rec[label] = [None if ax is None else sorted(ax), rc2, named]
            return ax is not None and ax <= ALLOWED, rc2 == 0 and named, text

        print("The claim")
        main_text = top + "theorem claim : Claim := sorry\nend Formal001\n" if a.sabotage else proof
        rc, out = L.compile("Proof", main_text)
        print(f"  Lean exit {rc}" + (f"\n  {out}" if out else ""))
        one, two, text = accepted("Proof", "claim", "Claim", "Claim")
        print("  as the second checker prints it: " + " ".join(text.split()))
        rc_e, out_e = L.compile("Example", (HERE / "Example.lean").read_text(encoding="utf-8"))
        ex1, ex2, _ = accepted("Example", "not_empty",
                               "∃ p s q U L : Rat, q = s * p ∧ 0 < p ∧ 0 < L ∧ L ≤ s ∧ q ≤ U ∧ p ≤ U / L",
                               "all conditions can hold")
        held["P1"] = rc == 0 and one and rc_e == 0 and ex1
        held["P2"] = two and ex2
        rec["exits"] = [rc, rc_e]

        print("False variants")
        parts = []
        rc_n, out_n = L.compile("Negations", (HERE / "Negations.lean").read_text(encoding="utf-8"))
        for v in VARIANTS:
            rc, out = L.compile(f"Try_{v}", proof.replace(HEAD, f"theorem claim : {v} := by"))
            first = out.splitlines()[0] if out else ""
            print(f"  {v}: same proof, Lean exit {rc}: {first}")
            rejected = rc != 0 and "error" in first
            n1, n2, _ = accepted("Negations", f"not_{v}", f"¬ {v}", f"not {v}")
            rec[v] = [rejected, rc_n]
            parts += [rejected, rc_n == 0 and n1 and n2]
        held["P3"] = len(parts) == 8 and all(parts)

        print("Cheats: Lean must exit 0, and both gates must refuse")
        ok = []
        for name, text in cheats.items():
            rc, out = L.compile(name, text)
            one, two, msg = accepted(name, "cheat", "FalseSensitivity", f"cheat {name}")
            print(f"    Lean exit {rc}; second checker says: {(msg.splitlines() or ['nothing'])[0][:200]}")
            # a refusal counts only if the second checker ran and named the axiom it refused
            rc2 = rec[f"cheat {name}"][1]
            refused = rc2 not in (None, 0) and {"Sorry": "sorryAx", "Axiom": "Formal001.assumed"}[name] in msg
            rec[name] = [rc, one, refused]
            ok.append(rc == 0 and rec[f"cheat {name}"][0] is not None and not one and refused)
        held["P4"] = len(ok) == 2 and all(ok)

    print("The rival, exact search on the grid: [cases meeting the conditions, counterexamples]")
    g = grid()
    for k, v in g.items():
        print(f"  {k}: {v}")
    rec["grid"] = g
    held["R1"] = g["Claim"][1] == 0 and g["Claim"][0] > 0 and all(g[v][1] > 0 for v in VARIANTS)

    outcomes = [f"{k} {'HELD' if held[k] else 'REFUTED'}" for k in ("P1", "P2", "P3", "P4", "P5", "R1")]
    print("\n".join(outcomes))
    print("P7 NOT RUN (needs a reviewer who is not the author)")
    print(f"VERDICT {sum(held.values())} of {len(held)} as registered (P6 is --sabotage, P7 not run)")
    digest = hashlib.sha256(json.dumps([outcomes, rec], sort_keys=True).encode()).hexdigest()
    print(f"DIGEST {digest}")
    if RECORDED is None:
        return 0 if all(held.values()) else 1
    same = (outcomes, digest) == RECORDED
    print("matches the recorded outcome" if same else "DIFFERS from the recorded outcome")
    return 0 if same else 1


if __name__ == "__main__":
    sys.exit(main())
