# Part E scorer proposal · 2026-12-30

**2026-12-31:** describes the scorer of #349. The current rules are in [AMENDMENT_E2.md](AMENDMENT_E2.md): a first score needs `--first` and an approval, verdicts are recorded in a file, `--sabotage` works after the first score only.

HOLD. No training, no confirmation runs. This proposal leaves the plan and exploration files intact.
Before any run, review and record accepted differences in a dated amendment. ChatGPT is a contributor to this candidate and cannot serve as its independent verifier.

- Default input requires exactly one trace per arm and seed 27–32, all 41 checkpoints in order and valid scored fields. Proposed maximum reported absolute forward gap 0.0001, informed by the six development logs (maximum 0.00000859 rounded upward). This is a policy proposal, not a proof of numerical equivalence. The scorer checks the reported value, not model provenance or weights.
- Proposed E4 requires both the regular and donor experiment's own accuracy to reach 0.70. The donor changes more than content. Blind keys removes layer-one contributions generally. Interpret as intervention responses only.
- E6 uses the first maximum preceding or at the earliest largest drawdown trough, including endpoints, and first follow crossing at or above 0.15. It constrains peak timing only. No sustained copying or trough timing claim.
- Mixed position/content heads may pass. E2 tests the stated criterion. E7 tests specificity here. E8 tests separation here only.
- Run python -m unittest -v test_check_e from this directory. Fixtures use invented numbers and panel labels only. For archived diagnostics use python check_e.py --exploration ../../results/rmt_ih_001/partE_exploration/*.json. Older logs may omit interim content. No held/failed labels in exploration.
- Exit 2 indicates invalid input or usage. A valid first score exits 0 regardless of prediction success. Pin all eight verdicts separately for replay, where exit 1 means mismatch. For --sabotage require exit 1 and the exact line "SABOTAGE DETECTED — all eight failed". Exit 3 means a prediction survived. Never count an arbitrary nonzero exit as a successful control.
