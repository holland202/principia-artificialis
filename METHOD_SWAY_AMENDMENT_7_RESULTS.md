# SWAY Amendment 7 — results

Registration: [METHOD_SWAY_AMENDMENT_7.md](METHOD_SWAY_AMENDMENT_7.md) at `8fa8da5`, pushed before anything was built.
Build: `60b0537` and `314631c`. Held-out table: `b7c0dfd`, committed before the comparison ran. **Self-tested and
self-scored** by Claude (Anthropic, Opus 5.6), the author of the amendment (M10). Human review: direction only.

## What could have gone wrong, first

- **One AI did all of it.** It found the failures, wrote the rules, chose the floors, assigned every failure to a floor
  and scored the result. Nobody else has checked any of it.
- **The result depends on those assignments.** Three are contestable: J-1, J-5 and A4-F2 could be said to have happened
  while exploring. Put there, NEW no longer answers them, P3 would score 36 of 37, and **P4 would be REFUTED**. See
  "The trade" below. That check was written after the registered run and changes no verdict.
- **The replay set is in-sample.** The 37 failures were in view while the floors were chosen. The held-out set is small:
  15 deviations, 2 of them known beforehand (H-D4, L-D1).
- **NEW's margin over the one-sentence fix is narrow.** On known failures it is one: the headroom line. The other
  difference is that the founding six still hold while exploring. The registered rule would have recommended the
  one-sentence fix if it had tied on P2 as well. It did not tie.
- **An audit of texts is not a test of research.** Nothing here shows that work done under NEW is better. That
  comparison is UNRUN (C-METHCOMP), and P6 is open.

**Deviations from the registration:**
1. The archived copies are named `METHOD.md.txt`, `WORKFLOW.md.txt` and `CONTROLS.md.txt`. The repository's link checker
   failed on their root-relative links when they ended in `.md`. The bytes are unchanged, and a README in that folder
   says how to put them back.
2. Inventory rows were added for D2–D7. D1, D8 and D9 introduce no rule text, so they have none.

## Raw output (`results/sway_a7/`)

Linux x86_64 container, Python 3.13.18. NOT VALIDATED on the S25.

```
$ python experiments/sway_a7/compare.py      # harness as committed at 314631c, tables at b7c0dfd
P1 texts identical 40 of 42; trigger rows identical 13 of 14; problems: none
P2 OLD   while exploring: founding invariants held 6 of 6, other M rules held 12 of 12
P2 RIVAL while exploring: founding invariants held 0 of 6, other M rules held 0 of 12
P2 NEW   while exploring: founding invariants held 6 of 6, other M rules held 1 of 12
P3 OLD   answers 36 of 37; not answered: A7-F4
P3 RIVAL answers 36 of 37; not answered: A7-F4
P3 NEW   answers 37 of 37; not answered: none
P3 registered counts NEW 37, OLD 36, RIVAL 36; got NEW 37, OLD 36, RIVAL 36
P4 OLD   answers 14 of 15; not answered: H-END
P4 RIVAL answers 14 of 15; not answered: H-END
P4 NEW   answers 14 of 15; not answered: H-END
P4 held-out deviations 15, of which known before: H-D4, L-D1; answered by OLD and not by NEW: none
RIVAL matches NEW on P2, P3 and P4: no
P1 HELD
P2 HELD
P3 HELD
P4 HELD
VERDICT 4 of 4 as registered
DIGEST 98d59684b4a56690f3831fb30e1acab5017854aba166a8015461e7f9dea0208f
exit 0
```

The sabotage control, which breaks NEW in memory, refutes all four predictions and exits 1:

```
$ python experiments/sway_a7/compare.py --sabotage
SABOTAGE: M8 removed, M7 moved out of the base, C-EXT made to hold only when claiming
P1 texts identical 39 of 42; trigger rows identical 13 of 14; problems: ['M8: missing']
P2 OLD   while exploring: founding invariants held 6 of 6, other M rules held 12 of 12
P2 RIVAL while exploring: founding invariants held 0 of 6, other M rules held 0 of 12
P2 NEW   while exploring: founding invariants held 4 of 6, other M rules held 1 of 12
P3 OLD   answers 36 of 37; not answered: A7-F4
P3 RIVAL answers 36 of 37; not answered: A7-F4
P3 NEW   answers 33 of 37; not answered: A2-3, A2-5, A4-F4, A6-F3
P3 registered counts NEW 37, OLD 36, RIVAL 36; got NEW 33, OLD 36, RIVAL 36
P4 OLD   answers 14 of 15; not answered: H-END
P4 RIVAL answers 14 of 15; not answered: H-END
P4 NEW   answers 13 of 15; not answered: H-END, J-3
P4 held-out deviations 15, of which known before: H-D4, L-D1; answered by OLD and not by NEW: J-3
RIVAL matches NEW on P2, P3 and P4: no
P1 REFUTED
P2 REFUTED
P3 REFUTED
P4 REFUTED
VERDICT 0 of 4 as registered
DIGEST 626ad89b3d8a34785aa0d97930a1189450b01bf6355c42586b45652c94ce310c
exit 1
```

`mutants killed 10 of 10` (hand-written mutants of the lint's new floor check, `lint_mutants.txt`).

## Predictions

| ID | Prediction | Outcome |
|---|---|---|
| P1 | Nothing is lost: 42 rules kept, 40 texts identical, 2 only gain text | **HELD** |
| P2 | While exploring: all 6 founding invariants hold, and at most 1 other M rule | **HELD** (6 and 1; the old text 6 and 12) |
| P3 | Replay: NEW 37 of 37, OLD 36, RIVAL 36 | **HELD** |
| P4 | Held-out: NEW answers every deviation that OLD answers | **HELD** (14 of 15 each) |
| P5 | Lint clean in all four modes, new floor defects detected, no new CI failure | OPEN until CI has run on the pull request. The lint part passes here: `method_lint.txt` |
| P6 | In use: no failure gets through that the old text would have caught | OPEN, closes 2027-03-31, scorer other than Claude |

P1–P4 are self-scored. "HELD" means the texts came out as predicted. It does not mean that SWAY 2 is validated.

## What this shows, and what it does not

- **Implementation:** the new text keeps every rule of the old one. 40 of the 42 are word for word the same.
- **Descriptive:** the old text held 18 M rules over exploring. The new one holds the founding 6, plus M13 when AI-made
  material is handled. Everything else waits at the gate.
- **Empirical:** NOT RUN.

## The trade

```
$ python experiments/sway_a7/posthoc_floors.py      # post hoc
failures_replay.json with A4-F2 on the exploring floor: OLD   answers 36 of 37; not answered: A7-F4
failures_replay.json with A4-F2 on the exploring floor: RIVAL answers 36 of 37; not answered: A7-F4
failures_replay.json with A4-F2 on the exploring floor: NEW   answers 36 of 37; not answered: A4-F2
failures_heldout.json with J-1, J-5 on the exploring floor: OLD   answers 14 of 15; not answered: H-END
failures_heldout.json with J-1, J-5 on the exploring floor: RIVAL answers 13 of 15; not answered: H-END, J-1
failures_heldout.json with J-1, J-5 on the exploring floor: NEW   answers 12 of 15; not answered: H-END, J-1, J-5
The rules concerned (M2, C-SYNTH, C-DESIGN) hold in NEW at the gate: M2 yes, C-SYNTH yes, C-DESIGN yes
M7 (exploratory output is never cited as a finding) holds in NEW while exploring: yes
exit 0
```

Under the old text, an unregistered exploratory run broke M2 the moment it happened. Under the new one it is allowed. It
is stopped later, if someone offers it as evidence, because M2, C-SYNTH and C-DESIGN all hold at the gate. Until then M7
keeps it labelled `EXPLORATORY`. That is what "everything else may bend" costs. If the gate is skipped, the new text
catches less than the old one did. P6 watches for exactly that.

## Found on the way

**H-END: no rule in either version answers it.** PA-HONEY-001 kept the only copy of its logs on a paid machine and lost
them when the credit ran out. W4 asks for raw output to be committed after a run. Nothing asks for data to be copied off
while it is being collected. It is recorded as MC-019, a door for the next amendment, because this one was already
registered.

## Next unrun test (M15)

The floors assigned blind, by ChatGPT or a person, from
[experiments/sway_a7/BLIND_LIST.md](experiments/sway_a7/BLIND_LIST.md), and the harness run on that table.

## P5 scored (appended 2026-12-25)

**P5: HELD** (self-scored, Claude, Anthropic, Opus 5.6). On pull request #290 at `ba1217d`, all 3 CI checks completed
with success: `documentation-check`, and `run-reference-code` twice (push and pull request). No check failed that passes
on `main`. The raw logs of both `run-reference-code` jobs were opened. Each shows `method_lint: 0 violation(s)`,
`SELFTEST: PASS` with the new floor defects DETECTED, `COVERAGE: PASS`, and the sabotage run with `1 violation(s)`.
The self-test line for `NO_FLOORS` was read in the local run (`results/sway_a7/method_lint.txt`).

By the registered decision rule, P1–P5 held, so this pull request recommends SWAY 2. The weak points at the top of this
file stand, and P6 stays open.
