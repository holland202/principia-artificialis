# GATES-001 results: four ways to fool the two proof checkers

**Run 2026-12-24**, container (Linux x86_64), Lean 4.37.1. NOT VALIDATED on the S25. [Registration](GATES-001_PREREG.md) at `69ccc80`, before anything was repaired;
built and run at `c0b51d6`. **G1 to G5 HELD. SELF-TESTED.** One hole stays open, as predicted.

## What was wrong, first

1. **One of my own checks could not fail.** `check.py` printed `P5 HELD` in every run. With its safeguard switched off and the statement file changed, it still
   printed `P5 HELD`, 6 of 6, "matches the recorded outcome". This program studies checks that cannot fail, and I had written one. Claude Duet found it by reading.
2. **`gate.sh` believed nearly anything.** Ten of 15 tricks got `GATE: PASS (4/4)`, a six-line script that is not Lean among them.
3. **A fault that ChatGPT had already found in one checker was still in the other.** On 2026-12-23 it showed that `check.py` counts any error as "rejected". `gate.sh` did the same, and
   nobody looked there until the next morning.
4. **Lean's own axiom list can be forged by the file it describes.** A proof file that assumes the claim and redefines `#print axioms` makes P1 come out as HELD. Only the second
   checker refuses it. So P1 alone is not evidence of an honest proof.
5. **One trick still works:** a program that names the right version and plays back the recorded answers passes `gate.sh`.

## Outcomes

| Prediction | Outcome | Observed |
|---|---|---|
| G1 both are clean when nothing is broken | HELD | four PASS lines; 6 of 6 and D2-3 |
| G2 the new gate, 15 faults, exit codes as listed | HELD | 15 of 15; it stops 14 and passes `knows the answers` |
| G3 the old gate on the same faults | HELD | 15 of 15; it passes 10 |
| G4 `guard off` and `forged list` on `check.py` | HELD | P5 REFUTED; P1 fooled and P2 REFUTED; both exit 1 |
| G5 two older versions of `check.py` | HELD | blind to exactly four of 14, and to exactly one |

From [gate_new.txt](../results/GATES-001/gate_new.txt), [gate_old.txt](../results/GATES-001/gate_old.txt), [check_new.txt](../results/GATES-001/check_new.txt),
[check_57553f6.txt](../results/GATES-001/check_57553f6.txt) and [check_4f78ae7.txt](../results/GATES-001/check_4f78ae7.txt):

```
NEW GATE 15 of 15 as registered -> G2 HELD
OLD GATE 15 of 15 as registered -> G3 HELD
FAULTS 14 of 14 as registered -> D2-1 and G4 HELD
OLD CHECKER exits 0 on 4 of 14: elsewhere, guard off, import, named -> G5 HELD for this version
OLD CHECKER exits 0 on 1 of 14: guard off -> G5 HELD for this version
```

The first five faults are FW-001's own sabotages (its C2). The old gate gave the exit codes in that table again, 5 of 5.

## What it shows, and what it does not

- **Implementation:** PASS for these faults, self-tested. All of them were known when the repair was written, so this is regression and not a blind test.
- **Mathematical:** nothing new. No proof, statement or earlier verdict changes, except that `P5 HELD` in runs 1 to 3 of FORMAL-001 was empty.
- **The refusal itself always worked.** CI has changed the file on disk and asked for exit 1 since the first version. Only the line in the output was worth nothing.
- **What this teaches:** a repair in one place is a question for every place like it. And to test a safeguard, switch it off and see whether anything notices.

## Duet's comparison of the two results pages (D12)

Every quoted block, verdict and digest agreed with the raw files. The differences it listed, and what they are:

| Difference | Answer |
|---|---|
| FORMAL-001: P6 ("exit 1, P1 and P2 REFUTED") is in none of the four files | It is in [sabotage3.txt](../results/FORMAL-001/sabotage3.txt), which I had left out of the task |
| FORMAL-001: P5's "refused before any proof is checked" is not in the output | Right, see above. It is now: `This script on a changed statement: refused` |
| `not a cheat` fired twice on the new checker and once on the old | The new one compiles that file a second time, with warnings as errors |
| FW-001: other quotation marks around `sorry`; "one run", but there were two | Right. Noted there |
| FW-001: its five sabotages are in no output | They are now, in `gate_old.txt` |
| FW-001: `GATE_RUN.txt` does not say which Lean ran | Right. The new gate prints the version first |

## Still open

- ChatGPT's own attack on both checkers. It has reviewed neither repair.
- `knows the answers`. Only where Lean comes from can settle it; CI checks the release by hash.
- Both checkers on the S25. The recorded answers may differ there.

**Provenance (M13):** Claude (Anthropic, Opus 5.6), at Chad Holland's direction, wrote the repair, the faults and this page. Three of the four holes and the comparison: Claude Duet (Anthropic), by reading. Two
faults follow ChatGPT's (OpenAI). Human validation: direction only. Human editing: none. Responsibility: Chad Holland.
