#!/usr/bin/env python3
"""FORMAL-001: re-check one Lean proof from a clean start, and make sure false versions fail.

    python check.py --lean-home /path/to/lean-4.37.1-linux [--sabotage]

Every step must end in one of a closed list of known outcomes (deviation D2 in REGISTRATION.md). A tool that
fails in any other way has not answered: the prediction is IMPLEMENTATION_ERROR, never "rejected" or "refused".
Exit 0 only when the outcome is the recorded one. P5 runs this script itself on a changed statement (docs/GATES-001_PREREG.md).

It trusts the Lean folder it is given. CI checks the release archive by hash before unpacking it.
Written by Claude (Anthropic, Opus 5.6). Self-tested. The faults that led to D2 were found by ChatGPT (OpenAI), the empty P5 by Claude Duet (Anthropic).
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
HEAD = "theorem claim : Claim := by"
# variant: (name the proof gives to the changed condition, its changed form, its registered form)
VARIANTS = {
    "FalseSensitivity": ("hs", "s ≤ L", "L ≤ s"),
    "FalseZeroL": ("hL", "0 ≤ L", "0 < L"),
    "FalseNegativeRate": ("hp", "p ≤ 0", "0 ≤ p"),
    "FalseUpper": ("hU", "U ≤ q", "q ≤ U"),
}
CAN_HOLD = "∃ p s q U L : Rat, q = s * p ∧ 0 < p ∧ 0 < L ∧ L ≤ s ∧ q ≤ U ∧ p ≤ U / L"
RECORDED = (["P1 HELD", "P2 HELD", "P3 HELD", "P4 HELD", "P5 HELD", "R1 HELD", "D2-3 HELD"],
            "f22f873f77fcd5510336fd0c2fd068f7c6ea3336b4f726a0996950fbb088f9ed")

# The closed list. None stands for "the tool did not answer in a known way".
ACCEPTED, WITH_SORRY = "accepted", "accepted with sorry"
AT_CONDITION = "rejected at the changed condition"
CLEAN, OTHER = "only the allowed axioms", "another statement"
REFUSAL = "REFUSED: Statement.lean is not the registered file"
HELD, REFUTED, ERROR = "HELD", "REFUTED", "IMPLEMENTATION_ERROR"


def frozen(data):
    return hashlib.sha256(data).hexdigest() == FROZEN


def on_a_changed_statement():
    """P5: run this very script on a copy of the folder with one changed statement and no Lean to call. "refused", "went on", or None."""
    with tempfile.TemporaryDirectory() as d:
        me = Path(__file__).resolve()
        for f in [me, *HERE.glob("*.lean")]:
            (Path(d) / f.name).write_bytes(f.read_bytes())
        s = Path(d) / "Statement.lean"
        before = s.read_bytes()
        s.write_bytes(before.replace("L ≤ s".encode(), "s ≤ L".encode(), 1))
        if s.read_bytes() == before:
            return None
        r = subprocess.run([sys.executable, str(Path(d) / me.name), "--lean-home", str(Path(d) / "no-lean-here")],
                           capture_output=True, text=True, timeout=120)
        return "refused" if (r.returncode, r.stdout.strip(), r.stderr.strip()) == (1, REFUSAL, "") else "went on"


def decide(steps):
    """steps: (what was seen, what the prediction wants). One step without an answer voids the prediction."""
    if not steps or any(seen is None for seen, _ in steps):
        return ERROR
    return HELD if all(seen == wanted for seen, wanted in steps) else REFUTED


class Lean:
    def __init__(self, home, work):
        self.bin, self.work = Path(home) / "bin", Path(work)
        # leanexport finds its library by calling `lean`, so the pinned one must be first on PATH
        self.env = {**os.environ, "LEAN_PATH": str(work),
                    "PATH": f"{self.bin}{os.pathsep}{os.environ.get('PATH', '')}"}

    def run(self, tool, *args, **kw):
        return subprocess.run([str(self.bin / tool), *args], cwd=self.work, env=self.env,
                              capture_output=True, text=True, timeout=600, **kw)

    def messages(self, *args):
        """Exit code and Lean's own messages, or None if anything came out in another form."""
        r = self.run("lean", "--json", *args)
        try:
            msgs = [json.loads(line) for line in r.stdout.splitlines() if line.strip()]
            msgs = [(m["severity"], m["pos"]["line"], m["data"]) for m in msgs]
        except (ValueError, KeyError, TypeError):
            return r.returncode, None
        return r.returncode, None if r.stderr.strip() else msgs

    def compile(self, name, text):
        """ACCEPTED, WITH_SORRY, or None; and the raw messages."""
        (self.work / f"{name}.lean").write_text(text, encoding="utf-8")
        rc, msgs = self.messages("-o", f"{name}.olean", f"{name}.lean")
        if rc == 0 and msgs == []:
            return ACCEPTED, rc, msgs
        if rc == 0 and msgs and all(s == "warning" and d == "declaration uses `sorry`" for s, _, d in msgs):
            return WITH_SORRY, rc, msgs
        return None, rc, msgs

    def variant(self, name, text):
        """A false variant counts as rejected only where the proof uses the condition that was changed."""
        seen, rc, msgs = self.compile(f"Try_{name}", text)
        if seen is not None:
            return seen, rc, msgs
        if rc == 1 and msgs and len(msgs) == 1 and msgs[0][0] == "error":
            m = re.match(r"(?:Application type mismatch: The argument|Type mismatch)\n  (.+)\nhas type\n  (.+)\n"
                         r"but is expected to have type\n  (.+?)(?:\n|\Z)", msgs[0][2])
            if m and m.groups() == VARIANTS[name]:
                return AT_CONDITION, rc, msgs
        return None, rc, msgs

    def axioms(self, module, theorem, statement):
        """CLEAN, "beyond the allowed: …", OTHER, or None. The theorem must really prove `statement`."""
        full = f"Formal001.{theorem}"
        name = f"Ax_{module}_{theorem}"
        (self.work / f"{name}.lean").write_text(
            f"import {module}\nexample : {statement} := @{full}\n#print axioms {full}\n", encoding="utf-8")
        rc, msgs = self.messages(f"{name}.lean")
        if msgs is None:
            return None
        errors = [(line, data) for sev, line, data in msgs if sev == "error"]
        if rc == 1 and len(errors) == 1 and errors[0][0] == 2 and errors[0][1].startswith("Type mismatch\n"):
            return OTHER
        if rc != 0 or len(msgs) != 1 or msgs[0][0] != "information":
            return None
        if msgs[0][2] == f"'{full}' does not depend on any axioms":
            return CLEAN
        m = re.fullmatch(rf"'{re.escape(full)}' depends on axioms: \[(.*)\]", msgs[0][2], re.S)
        if not m:
            return None
        extra = sorted({a.strip() for a in m[1].split(",")} - ALLOWED)
        return "beyond the allowed: " + ", ".join(extra) if extra else CLEAN

    def second(self, module, theorem, statement):
        """ACCEPTED, "refused <axiom>", OTHER, or None, from nanoda, a separate checker written in Rust."""
        full = f"Formal001.{theorem}"
        ex = self.run("leanexport", module, "--", full)
        if ex.returncode != 0 or not ex.stdout.strip():
            return None
        cfg = self.work / f"{module}_{theorem}.json"
        cfg.write_text(json.dumps({
            "use_stdin": True, "permitted_axioms": sorted(ALLOWED), "unpermitted_axiom_hard_error": True,
            "nat_extension": True, "string_extension": True, "pp_declars": [full], "pp_to_stdout": True}))
        r = self.run("nanoda_bin", cfg.name, input=ex.stdout)
        first = (r.stderr.splitlines() or [""])[0]
        m = re.fullmatch(r'Error: export file declares unpermitted axiom "([^"]+)"', first)
        if r.returncode == 1 and m and not r.stdout.strip():
            return f"refused {m[1]}"
        printed = " ".join(r.stdout.split())
        if r.returncode == 0 and not r.stderr.strip() and printed.startswith(f"theorem {full} : "):
            return ACCEPTED if printed.startswith(f"theorem {full} : {statement} := _") else OTHER
        return None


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


# How the second checker prints the example, line breaks removed.
CAN_HOLD_PRINTED = (
    "Exists (fun (p : Rat) => Exists (fun (s : Rat) => Exists (fun (q : Rat) => Exists (fun (U : Rat) => "
    "Exists (fun (L : Rat) => And (Eq q (HMul.hMul s p)) (And (LT.lt (OfNat.ofNat 0) p) "
    "(And (LT.lt (OfNat.ofNat 0) L) (And (LE.le L s) (And (LE.le q U) (LE.le p (HDiv.hDiv U L)))))))))))")


def say(label, seen):
    print(f"  {label}: {'NO KNOWN ANSWER' if seen is None else seen}")
    return seen


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--lean-home", required=True)
    ap.add_argument("--sabotage", action="store_true", help="use the `sorry` file as the proof; must exit 1")
    a = ap.parse_args()
    out, rec = {}, {}

    statement = (HERE / "Statement.lean").read_bytes()
    if not frozen(statement):
        print(REFUSAL)
        return 1

    proof = (HERE / "Proof.lean").read_text(encoding="utf-8")
    if proof.count(HEAD) != 1:
        print("REFUSED: Proof.lean does not hold exactly one proof of the claim")
        return 1
    top = "import Statement\nnamespace Formal001\n"
    cheats = {
        "Sorry": (WITH_SORRY, "sorryAx",
                  top + "theorem cheat : FalseSensitivity := sorry\nend Formal001\n"),
        "Axiom": (ACCEPTED, "Formal001.assumed",
                  top + "axiom assumed : FalseSensitivity\ntheorem cheat : FalseSensitivity := assumed\nend Formal001\n")}

    with tempfile.TemporaryDirectory() as work:
        L = Lean(a.lean_home, work)
        version = L.run("lean", "--version").stdout.strip()
        print(version)
        if LEAN_COMMIT not in version:
            print("REFUSED: not the registered Lean version")
            return 1
        # only here: a copy that does not refuse must fail at its missing Lean, and not start a copy of its own
        rec["P5"] = say("This script on a changed statement", on_a_changed_statement())
        out["P5"] = decide([(rec["P5"], "refused")])
        if L.compile("Statement", statement.decode())[0] != ACCEPTED:
            print("REFUSED: the statements do not compile")
            return 1

        def both(module, theorem, lean_form, printed_form, label):
            ax = say(f"{label}, axioms", L.axioms(module, theorem, lean_form))
            two = say(f"{label}, second checker", L.second(module, theorem, printed_form))
            rec[label] = [ax, two]
            return ax, two

        print("The claim")
        text = top + "theorem claim : Claim := sorry\nend Formal001\n" if a.sabotage else proof
        one = rec["claim"] = say("Lean", L.compile("Proof", text)[0])
        ax1, two1 = both("Proof", "claim", "Formal001.Claim", "Formal001.Claim", "Claim")
        ex = rec["example"] = say("Lean on the example", L.compile(
            "Example", (HERE / "Example.lean").read_text(encoding="utf-8"))[0])
        ax2, two2 = both("Example", "not_empty", CAN_HOLD, CAN_HOLD_PRINTED, "all conditions can hold")
        out["P1"] = decide([(one, ACCEPTED), (ax1, CLEAN), (ex, ACCEPTED), (ax2, CLEAN)])
        out["P2"] = decide([(two1, ACCEPTED), (two2, ACCEPTED)])

        print("False variants: the same proof, and a proof that the variant is false")
        neg = rec["negations"] = say("Lean on the negations", L.compile(
            "Negations", (HERE / "Negations.lean").read_text(encoding="utf-8"))[0])
        steps = [(neg, ACCEPTED)]
        for v, (name, changed, registered) in VARIANTS.items():
            seen, rc, msgs = L.variant(v, proof.replace(HEAD, f"theorem claim : {v} := by"))
            say(f"{v}, same proof", seen)
            where = msgs[0][1] if msgs else None
            print(f"    exit {rc}, line {where}: " + (" ".join(msgs[0][2].split())[:150] if msgs else "no message"))
            rec[v] = [seen, rc, where]
            ax, two = both("Negations", f"not_{v}", f"¬ Formal001.{v}", f"Not Formal001.{v}", f"not {v}")
            steps += [(seen, AT_CONDITION), (ax, CLEAN), (two, ACCEPTED)]
        out["P3"] = decide(steps)

        print("Cheats: Lean accepts both, so the axioms must give them away")
        steps, strict = [], []
        for name, (wanted, axiom, text) in cheats.items():
            seen, rc, _ = L.compile(name, text)
            say(f"{name}, Lean", seen)
            ax, two = both(name, "cheat", "Formal001.FalseSensitivity", "Formal001.FalseSensitivity", f"cheat {name}")
            # a file that proves something else is not the cheat, so it tests nothing
            steps += [(seen, wanted), (None if ax == OTHER else ax, f"beyond the allowed: {axiom}"),
                      (two, f"refused {axiom}")]
            rec[name] = [seen, rc]
            rc, msgs = L.messages("-DwarningAsError=true", f"{name}.lean")
            known = {(0, ()): "accepted", (1, (("error", "declaration uses `sorry`"),)): "refused for sorry"}
            kind = None if msgs is None else known.get((rc, tuple((s, d) for s, _, d in msgs)))
            say(f"{name}, Lean with warnings as errors", kind)
            strict.append((kind, "refused for sorry" if name == "Sorry" else "accepted"))
            rec[f"{name} strict"] = kind
        out["P4"] = decide(steps)
        out["D2-3"] = decide(strict)

    print("The rival, exact search on the grid: [cases meeting the conditions, counterexamples]")
    g = rec["grid"] = grid()
    for k, v in g.items():
        print(f"  {k}: {v}")
    good = g["Claim"][1] == 0 and g["Claim"][0] > 0 and all(g[v][1] > 0 for v in VARIANTS)
    out["R1"] = HELD if good else REFUTED

    outcomes = [f"{k} {out[k]}" for k in ("P1", "P2", "P3", "P4", "P5", "R1", "D2-3")]
    print("\n".join(outcomes))
    print("P6 is --sabotage. P7, the statement match, is a reviewer's result: see RESULTS.md")
    held = sum(out[k] == HELD for k in ("P1", "P2", "P3", "P4", "P5", "R1"))
    print(f"VERDICT {held} of 6 as registered, by this script alone")
    digest = hashlib.sha256(json.dumps([outcomes, rec], sort_keys=True).encode()).hexdigest()
    print(f"DIGEST {digest}")
    if RECORDED is None:
        return 0 if all(v == HELD for v in out.values()) else 1
    same = (outcomes, digest) == RECORDED
    print("matches the recorded outcome" if same else "DIFFERS from the recorded outcome")
    return 0 if same else 1


if __name__ == "__main__":
    sys.exit(main())
