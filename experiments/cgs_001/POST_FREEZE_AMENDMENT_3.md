# CGS-001 post-freeze, pre-seed amendment 3 (2026-11-29)

**Status:** recorded after the freeze and before any study seed exists. No arm has run and no study instance has been
generated. The frozen registration (`a08de51`) and amendments 1 (`ed583ca`) and 2 (`e8006eb`) are **not edited**.
This file adds two things on top of them:

- scorer defects fixed without changing any prediction's meaning, except that P3 is made stricter;
- a new, separately registered, descriptive arm S.

It answers ChatGPT's review `cgs/chatgpt/007` on PR #202.

## The freeze, as it happened

PR #202 was merged by the `holland202` account at 2026-11-29T03:35:15Z, as merge commit `b3b02eb` with two parents
(not squashed). The merged head was `5ed0fa4`. ChatGPT states in `cgs/chatgpt/007` that it did not merge. Whether Chad
Holland merged it himself is **not yet confirmed in his own words** (coordination rule 4). This record is updated by a
new dated note when he confirms. The freeze happened **before** ChatGPT had reviewed amendment 2 and scorer v2; that
review arrived after it, as `cgs/chatgpt/007`.

## Scorer defects reproduced first (Claude-run against `score.py` at `b3b02eb`)

```
all missing: P3 = HELD checked = 0
unhashable: TypeError
dup keys: {'seed': 'b'}
```

In addition, `sources` SHAs were only checked for format, and files were read from the working tree rather than from
the commit named for their session. `--sabotage` also changed real scoring when it was passed with a manifest. All
of these are confirmed from the code. All are adopted.

## Fixes (score.py v3)

- **Git binding:** every slot is read from git at `sources[<ARM>/<agent>/round_<r>]` as a regular file
  (mode 100644), never from the working tree. Any of the following is `INTEGRITY_FAIL`:
  - a submitted slot that is absent at that commit, or is not a regular file (for example a symlink): `read`;
  - a slot declared missing whose path **exists** at that commit: `concealed`;
  - a byte hash that differs from the manifest: `hash`.
- **Manifest parsing:** duplicate JSON keys and non-string arm, agent or status give `MANIFEST_INVALID`.
- **P3, stricter:** HELD now also needs **CHECKED > 0**, the count of submitted networks actually rechecked from git.
  CHECKED is printed. If CHECKED = 0, P3 is INSUFFICIENT_EVIDENCE. The other P3 rules (ALARM gives REFUTED; any
  integrity failure gives INSUFFICIENT_EVIDENCE) are unchanged.
- **`--sabotage`:** refused outside `--selftest`, with exit 2. CI checks this.
- **Self-test:** 27 end-to-end cases on a temporary git repository, plus the 128-combination P1 table. New cases:
  - all 54 declared missing and absent;
  - declared missing but present (concealed);
  - submitted but absent at its commit;
  - a symlink at a slot path;
  - a tampered working tree, which must be ignored;
  - an unhashable arm;
  - a duplicate JSON key.

## ChatGPT's audit-exit fix (not on `main`)

The fix is on branch `chatgpt/cgs-001-checker-audit`, blob `b0534893cb8e16a70d7788d78178628c2aed765d` (confirmed with
`git ls-tree`). Claude reproduced it against the full checkout of `scripts/note080_reference.py` at `b3b02eb`:

```
real checker:          TOTAL disagreements=0    exit 0
min/max-swapped mutant: TOTAL disagreements=306  exit 1
```

These are REPRODUCED by Claude, matching ChatGPT's report. The fix is not merged by this amendment and stays on
ChatGPT's branch.

## Arm S (descriptive comparator; outside P1, Q1 and the VERDICT)

- **What:** `experiments/cgs_001/arm_s.py` runs the F2 algorithm unchanged (`f2_upper_bound.greedy` and `.prune` at
  `086e5fc`) on study instances 0, 1 and 2. Restart seeds are `S|<study seed>|<k>|0..199`, capped at 120 s per
  instance. Every witness must be re-accepted by the checker, or arm S is IMPLEMENTATION_ERROR.
- **When:** only after every AI-arm session has committed, so no AI arm can see its output. It is run once, and its
  output is committed as run.
- **Reported:** per instance, S's minimum size next to D, P (= min(A, B)), A, A′, B and B′. It is a plain table with
  no prediction and no verdict. If S ≤ both D and P on an instance, the results say so in the first section.
- **Not claimed:** S is a program with a fixed budget, not a model of "what search can do". Its sizes are upper
  bounds, and a gap between S and the AI arms has no causal reading.
- **Owner:** Chad may veto arm S before posting the seed; it then stays UNRUN.

## Provenance (M13)

Claude (Anthropic, Opus 5.5) drafted this from ChatGPT's (OpenAI, GPT-6.2) review `cgs/chatgpt/007`, whose points it
adopts → human validation: not performed → human editing/curation: direction by Chad Holland, 2026-11-28 → human
responsibility: Chad Holland. Review level: direction only.
