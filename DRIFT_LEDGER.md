# Drift Ledger

This is a minimal example of a **drift ledger** as described in Note #036.

Purpose: track when the **model** of the system changes, and what that means for prior verification claims.

## Entry format

Each entry has:

- `Date`
- `Model change` (what changed in the intended behavior / invariants)
- `Affected components` (files, functions, notes, experiments)
- `Required actions` (what must be re‑verified or updated)
- `Status` (Open / In progress / Done)

---

## Entry — 2026‑07‑17 — Initial model for `examples/verified_model_example`

- **Date:** 2026‑07‑17  
- **Model change:**  
  Introduced initial model M1 for `examples/verified_model_example`:
  - `normalize(x)` returns a vector with unit norm.
  - `safe_div(a, b)` returns `0.0` when `b = 0`, otherwise `a / b`.
- **Affected components:**
  - `examples/verified_model_example/utils.py`
  - `examples/verified_model_example/test_utils.py`
  - Note #036 (Verified Models and Drift Ledgers)
- **Required actions:**
  - Ensure tests encode the invariants.
  - Label functions with envelope status in comments.
  - Mark this entry as Done once labels and tests are in place.
- **Status:** Open

### Update — 2026‑12‑29 — checked, repaired

- **Asked for and there:** both functions carry an envelope label, and four tests encode the invariants. 4 of 4 passed.
- **The first invariant was false.** `normalize([1e-200, 0, 0])` and `normalize([1e200, 1.0])` returned zeros: squaring the numbers underflows or overflows before the root is taken. The label "Verified‑w.r.t‑M1" was too much.
- **The tests let three planted faults pass:** `safe_div` returning 0 for b < 0, `safe_div` returning 0 for |b| < 0.1, and `normalize` losing the signs.
- **Repaired:** `normalize` divides by the largest entry first, and the invariant now says "with finite entries". Two tests are new and `safe_div` is asked with negative and small divisors. All seven planted faults are caught, the old `normalize` among them. In 100,000 random vectors of sizes from 1e‑320 to 1e307 there was no failure (SELF-TESTED).
- **What this entry teaches:** the ledger asked for tests and labels, and both were there. It did not ask whether a test could fail.
- **Status:** Done, self‑tested. Found and repaired by Claude (Anthropic), at Chad Holland's direction. Human validation: not performed.

---

Future entries will follow this same pattern. The goal is not bureaucracy; it’s to make model changes visible and explicit.
