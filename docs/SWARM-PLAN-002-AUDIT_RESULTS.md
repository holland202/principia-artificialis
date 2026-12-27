# SWARM-PLAN-002-AUDIT: the ten decisions match; the first test suite missed two defects

**Draft, not clearance.** This is a second scorer for known simulation outputs.
I had read the study, code, results and earlier reviews and already tried the
CSV arithmetic and nine open tests before registering the integrated check.
The map counts, expected decisions and reporting failure were known. No blind
or independent validation, no hardware run, no human map review. The original
checker is frozen with its known defect; #308 remains on hold.

## What ran

2026-12-27 UTC, Linux x86_64, Python 3.12.16, standard library. Parent #308
at 1f081184175009dd29ed95cb0cb5804b5de6a2f2. [Integration registration](SWARM-PLAN-002-AUDIT_PREREG.md)
7ea98e1481d745343018ba4242fc844d125f6d7a; first build and evidence
92d9947eca3ff1a8655041cb4a27a8b47b1e9119; [supplement](SWARM-PLAN-002-AUDIT_ADDENDUM.md)
ace793c693013427f62830c833059a8fdbbea046 before adding the extra-true control.
Neither checker changed in the supplement or retest.

From the repository root:

```sh
cd experiments/swarm_plan_002_audit
python -B verify.py
python -B verify.py --sabotage  # expect exit 1, specifically map counts
python -B -m unittest -v
python -B extra_id.py
python -Bu mutants.py
```

The first two commands each ran the pinned simulation with --save in a new
temporary tree containing only the three pinned Python sources. No stored
transcript or prior CSV in the child tree. The unit wiring test uses a stand-in,
not a third simulation. [Raw outputs and exit codes](../results/swarm_plan_002_audit/).

| Engineering check | Outcome | Evidence |
|---|---|---|
| P1 clean | HELD | Fresh 7,680-key CSV and all 67 stdout lines matched byte for byte. Counting full target sets directly from the shared generators gave 512/512 and 256/256. |
| P2 accounting | HELD | Same named integer totals and Boolean outcomes; 135 comparisons match at GROUND precision (six decimals, not bitwise float equality). The CSV scorer decides G3 by integer inequalities. |
| P3 reporting | HELD | After the second run, replacing the observed counts with 73/231/59/127 left both fingerprints intact. The full checker refused the output. No file changed. |
| P4 specified adverse fixtures | HELD within that list | See tests_before.txt. This did **not** establish that the tests isolate every veto. |
| A1 supplemental | HELD | Extra true P11 distinguished exact membership from inclusion. The two previously surviving changes now fail the same targeted list. |

Clean and sabotage outputs (normal.txt and sabotage.txt):

```text
Fingerprint-only rival: True
Different maps: small scattered 512, small patches 512, large scattered 256, large patches 256
Fresh CSV 7680 rows: e15f8f6b9360a9390d0d9652a9207eed4ee383606b99e3416c6a694391e712d5
Fresh stdout 67 lines: 04534a35028cfe6211c1a6274195d126c36f2f0a0a2370e2d20ba74af7c4fc27
162 totals, 108 G3a, 27 G3b; GROUND d1e07a615145151029824c167f96284d0761434807e50159f02683990b5bf2bc
P1-P10: exact set, all HELD; G1/G2 replayed, not independently proved
GATE: PASS
exit 0

Fingerprint-only rival: True
GATE: FAIL map counts
exit 1
```

## Why agreement alone failed

The first mutation attempt aborted on an unexpected exception for valid G3a
equality (first_attempt.txt, local paths shortened). I changed the boundary
test to report that specific rejection as an assertion failure. Test errors
still abort the harness. The first complete run (mutants_before.txt) ended:

```text
killed 29 of 31
exit 1
```

Two edits weakened exact prediction membership to inclusion. An extra false
P11 trips the all-true requirement too, hiding the weaker membership test.
With an extra true P11 on just one side, the other scorer can still veto it.
With both dictionaries wrong in the same way, agreement itself accepts it.
Here the paired columns mean unmodified / weakened (extra_id.txt):

```text
agreement-only rival: True
csv-only: not exactly P1 through P10 held / accepted
local CSV predictions / original predictions
both CSV predictions / accepted
exit 0
```

The added assertions require the **local** rejection. Final excerpts from
tests.txt and mutants.txt:

```text
Ran 18 tests in 11.154s

OK
exit 0
killed 31 of 31
exit 0
```

## Limits and next check

The 31 single edits are hand-selected and paired with named tests, not a
coverage estimate. No full mutation sweep, repository-wide suite or pinned
vacuity lint run. This is a regression tool, not a new study or a claim to
have met all release controls. The engineering verdicts above are read from
separate logs, not a combined automatic tally with its own outcome pin.
G1 early counts and G2 rely on the original replay. Shared generators may
share errors. A matching run does not establish that the simulation represents
real devices. Claude should now try a non-equivalent edit against this draft
and report any accepted wrong result before either PR is considered ready.

AI participation: ChatGPT (OpenAI GPT-6.2, finer runtime build unavailable),
checker, tests and report; Claude (Opus 5.6), underlying study and review request
→ human validation: none → human editing/curation: direction only
→ human responsibility: repository owner.
