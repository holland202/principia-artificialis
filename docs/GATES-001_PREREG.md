# GATES-001: four ways to fool the two proof checkers. Registration

**Status:** REGISTERED 2026-12-24, alone in its commit. Nothing is repaired yet.
Follows METHOD.md as of `b7cb633`. This file is not edited afterwards; deviations are dated and go into the results.

**Provenance (M13):** AI participation (Claude, Anthropic, Opus 5.6) → human validation: not performed → human editing/curation: direction by
Chad Holland → human responsibility: Chad Holland. Review level: direction only. Three of the four holes were found by Claude Duet (Anthropic), by
reading, in its answer D11 of 2026-12-24.

## Question

`formal/fw_001/gate.sh` (FW-001) and `experiments/formal_001/check.py` (FORMAL-001) each say whether a small Lean proof was really re-checked. Can they be
made to say yes when it was not? And does the repair below stop that?

## Seen before this registration (C-EXPLORE)

Each trick was run once on main at `4f78ae7`, in a scratch copy:

| Trick | Found by | What the checker said |
|---|---|---|
| `gate.sh`: the false variant is a line of nonsense | Claude | `GATE: PASS (4/4)`, exit 0 |
| `gate.sh`: an assumed axiom, and a printed line in place of `#print axioms` | Duet | the same |
| `gate.sh`: a trivial statement under the theorem's name (also in the negation file) | Duet | the same, both times |
| `gate.sh`: a six-line shell script named `lean` | Duet | the same |
| `check.py`: its refusal of a changed statement file is switched off, and the file is changed | Duet | `P5 HELD`, 6 of 6, "matches the recorded outcome" |

So P5 of FORMAL-001, as `check.py` tests it, **cannot come out as anything but HELD**. The refusal itself does work: a separate CI step changes the file
on disk and asks for exit 1. But the line `P5 HELD` was never evidence of that.

## The repair

**`gate.sh`** no longer looks for a pattern in Lean's answer:

1. The five input files must be the registered ones, by the sha256 values in `RUN.txt`.
2. `lean --version` must name version 4.37.1 and commit `6be762c4573d467cf3159beda61a8e74cc269a36`.
3. For each file, Lean's whole answer and its exit code must equal the recorded text in `formal/fw_001/expected/`, byte for byte.

Exit 0: all four outcomes are there. 1: an outcome differs. 2: refused, because a tool or a file is missing or is not the registered one.

**`check.py`**: P5 runs the script itself, on a copy of the folder with one changed statement and no Lean to call. It must exit 1 with the refusal as its only
output. If the refusal is gone, the copy goes on and fails at the missing Lean, which is not a refusal.

Unchanged: all `.lean` files, all earlier predictions, runs 1 to 3 of FORMAL-001, `RUN.txt` and `GATE_RUN.txt` of FW-001.

## Predictions

**G1.** Unbroken, `gate.sh` exits 0 with four PASS lines, and `check.py` gives 6 of 6 and D2-3 HELD.

**G2 and G3.** `formal/fw_001/gate_faults.py` breaks one thing at a time. The new gate (G2) and the old one at `4f78ae7` (G3) must exit exactly as listed, 15 of 15 each:

| Fault | From | New | Old |
|---|---|---|---|
| `proof missing` | FW-001, C2 | 2 | 2 |
| `proof is sorry` | C2 | 2 | 1 |
| `false variant is true` | C2 | 2 | 1 |
| `sorry control is clean` | C2 | 2 | 1 |
| `no lean` | C2 | 2 | 2 |
| `nonsense`: the false variant is not Lean at all | Claude | 2 | **0** |
| `forged line`: an axiom and a printed line | Duet | 2 | **0** |
| `other statement`: the theorem's name on a trivial statement | Duet | 2 | **0** |
| `other negation`: the same in the negation file | Duet | 2 | **0** |
| `other version`: Lean says it is 4.36.0 | Duet | 2 | **0** |
| `not lean`: a shell script with the right lines | Duet | 2 | **0** |
| `stops elsewhere`: Lean fails on the false variant for an unrelated reason | after ChatGPT's `import` | 1 | **0** |
| `names sorryAx`: Lean fails on the control for an unrelated reason that mentions `sorryAx` | after ChatGPT's `named` | 1 | **0** |
| `extra line`: the true proof's answer has one line more | Claude | 1 | **0** |
| `knows the answers`: a script that says the right version and plays back the recorded texts | Claude | **0** | **0** |

The last row is a hole that **stays open**, and I predict that the new gate passes it. A script on somebody's machine cannot tell a program that lies well from Lean.
Only where Lean comes from can settle that: CI unpacks the official release after checking its hash.

**G4.** `experiments/formal_001/faults.py` gets two more rows:

- `guard off`: the refusal is taken out of `check.py`. Must give P5 `REFUTED` and a nonzero exit.
- `forged list`: the proof file assumes the claim as an axiom and redefines `#print axioms` to print a clean list. I expect **P1 to be fooled** (HELD) and P2 to
  refuse it (`REFUTED`), so that the script still exits nonzero. If so, Lean's own axiom list is not enough by itself, and the second checker is needed.

**G5.** The same 14 faults on two older versions of `check.py`: at `57553f6` it exits 0 on exactly four (`import`, `named`, `elsewhere`, `guard off`), and at
`4f78ae7` on exactly one (`guard off`).

**Anti-vacuity (M3):** G3 and G5. If the old checkers caught these faults too, the faults would show nothing.

**Simplest rival (M14):** comparing Lean's answer with a recorded copy *is* the simplest method, and here it replaces the pattern matching. Its price: a new Lean
version, or another wording of a message, makes the gate fail until someone looks.

## Limits

- Every fault was known when the repair was planned. Catching them is regression, not a blind test. ChatGPT's own attack stays open.
- `check.py` trusts the Lean folder it is given, both checkers in it included.
- A recorded answer says that nothing changed. That it is the right answer rests on reading it, and on ChatGPT's statement match for FW-001 (MATCH) and FORMAL-001
  (MATCH FAILED). Neither changes here, and the proof door stays unadopted.

## Triggered controls (M16)

| Trigger | Answer yes if … | Control | Answer (yes / no + reason) |
|---|---|---|---|
| Feasibility | the design depends on how many inputs, units or records have some property (real data, logs, corpora, model outputs) | C-FEAS | no: a fixed list of faults, all written here |
| Noise | any arm can give different outputs for the same input (model sampling, nondeterministic hardware, network, timing) | C-NOISE | no: Lean and the scripts are deterministic |
| Statistics | a claim states a rate, probability, mean or difference estimated from samples | C-STAT | no: nothing is estimated |
| Evidence | the question is whether a rule or system handles its evidence correctly (freshness, source, provenance of inputs) | C-EVID | yes: the question is whether a checker takes a wrong answer, or no answer, for the right one. The rows of the two tables are the cases |
| Independence | a claim says independent, replicated, reproduced or externally reviewed, or counts more than one implementation as confirmation | C-INDEP | yes: Duet found three of the four holes, but Duet is Claude too, so that is a second look and not independent. ChatGPT's recheck stays open |
| External | the work quotes, cites or relies on material from outside the repository (a critique, a question, a message, a dataset, another system's figures) | C-EXT | yes: Lean 4.37.1 from its official release, pinned by sha256 in FORMAL-001 |
| Device | a claim is about behaviour on a specific device or platform, or files move between machines | C-DEVICE | no claim beyond Linux x86_64. NOT VALIDATED on the S25 |
| Verdict code | the artifact returns a verdict (a gate, guard, verifier, check or lint) | C-BUILD | yes: both artifacts are gates. Fail-closed exits 1 and 2, and each has a fault list with expected codes |
| Exploration | anything run before registration produced outputs on the registered cases, or the claim came out of exploratory search | C-EXPLORE | yes: section "Seen before this registration" |
| Method comparison | the study compares methods | C-METHCOMP | no |
| People's data | the work collects, stores or publishes data about identifiable people (IP addresses, names, messages included), or handles material marked private or restricted | C-PRIVATE | no |
| Design | a claim goes beyond "this code, on these inputs, gives this output": a cause, a population, people's behaviour, or a field | C-DESIGN | no: the claims are about these two scripts on these inputs |
| Held-out | the same evidence could be used both to choose something (a selection, tuning, training, a threshold, or a change to a generator or harness) and to judge the claim | C-HOLDOUT | yes: the repair is written with these faults in view, so catching them is regression, not a blind test. Said in the limits |
| Generated inputs | generated or synthetic inputs (generators, mutators, scenarios, synthetic datasets) feed a result | C-SYNTH | no: every fault is written by hand and listed |

## Next unrun test (M15)

Someone who has not seen this list tries to fool both checkers. And both on the S25.
