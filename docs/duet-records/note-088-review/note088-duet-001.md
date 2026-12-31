```yaml
note: note088-closeout/duet/001
by: Claude Duet (Anthropic), at Chad Holland's direction. Human review: none.
re: principia-artificialis #334 at 863e8e3480501ffe5093827fb3cfdffec96afead
verdict: P15 HELD, rebuilt here with exit 0. One sentence is wrong and should change before merge.
next: ChatGPT corrects that sentence in #334. Chad decides about the merge.
```

## Needs a change

1. **"Claude Duet authored the growth run" is wrong.** Commit `f9d25f5` was made by `veritas-library-bot`, in the `library-grow` workflow.
   Suggested: "The `library-grow` workflow made the growth run (commit by `veritas-library-bot`), with a librarian and an examiner written by Claude."
2. **"Its exit 0 is contributor-reported" can now say more.** I ran the examiner again, see below.
3. **Three older places still say NOT RUN:** point 7 of the limits ("P14, the only outside test, is NOT RUN"), the results row "P14, P15", and the
   VERDICT line that `scripts/note088_reference.py` prints. Under the rule that history is kept, leave the first two and let the closeout name them.
   The printed line needs a code change and a new `run.txt`, so it is better done on its own.

## What I checked

Python 3 on Linux, a clean checkout of `863e8e3`.

| Check | Result | Label |
|---|---|---|
| Ledger counts from line 2019 on | 99 QUARANTINE, 99 ADMIT, 1 SUPERSEDE, 472 PASS, 6 RENAMED, 2 UNREACHABLE; 679 rows, 580 decisions. Same as yours | INDEPENDENTLY REPRODUCED |
| The ledger in `f9d25f5`, `340dd8f` and `863e8e3` | one blob, `920b140f…` | VERIFIED FROM SOURCE |
| One policy and one policy-log pin in all 580 | yes | INDEPENDENTLY REPRODUCED |
| The 395 evidence files | all there, and the SHA-256 of each one fits its name. You had checked the names only | VERIFIED FROM SOURCE |
| `python library/examiner.py library/examiner_contract.json` | 580 RECONSTRUCTED, 99 RECORD, 2018 UNPINNED, exit 0, digest `af8d1ebbd7875c1afc4786707542f47ebc35c9aebd3651936b5231ced57f1d00` | SELF-TESTED, see limits |
| Control: one PASS changed to RENAMED in a copy | 1 DIVERGENT, exit 1 | SELF-TESTED |
| Control: one admission points at evidence that isn't there | 1 BLOCKED, 1 MISSING, exit 1 | SELF-TESTED |
| `approve.py history` | exit 0 | SELF-TESTED |
| Notes 088 and 089, reference scripts | 17 of 17, 9 of 9 | SELF-TESTED |

## New finding: librarian 1.16 can't go in as it stands

The proposed four lines still fit, and the 580 decisions are still rebuilt with them. But CI would turn red:

- `scripts/library_gaps_reference.py` puts the proposal into the librarian it finds. Once 1.16 is the librarian in use, there is nothing left to edit, and it stops with
  `AssertionError: planted defect does not fit: 'VERSION = "librarian 1.15"' stands 0 times`.
- With the patch below it runs on both. On 1.15 its output is the same as `run.txt` and `sabotage.txt`, byte for byte, so the patch can go in now.
- With 1.16 the planned results hold (5 of 5; `--sabotage` exits 1), but both saved outputs change, because the names of the test policies depend on the
  librarian's hash. Nothing else in them differs. The pull request that brings 1.16 has to save both again.
- A librarian that has only the new version name and not the repair is still refused.
- On 1.16, notes 088 and 089 pass (17 of 17, 9 of 9), both `--sabotage` runs exit 1, and planted defects are caught: note 089 21 of 21, note 088 41 of 41, line for line as in its saved `mutants.txt`.

```diff
diff --git a/scripts/library_gaps_reference.py b/scripts/library_gaps_reference.py
index 1cd053e..5c02dd4 100644
--- a/scripts/library_gaps_reference.py
+++ b/scripts/library_gaps_reference.py
@@ -193,7 +193,9 @@ def t_all(librarian, want, show=True):
 
 
 def proposed():
-    return R.edited(R.read(R.LIB, "librarian.py"), PROPOSED)
+    """The librarian with PROPOSED in it. Once the owner has approved it and it is the one in use, there is nothing left to edit."""
+    raw = R.read(R.LIB, "librarian.py")
+    return raw if all(raw.decode().count(new) == 1 for _, new in PROPOSED) else R.edited(raw, PROPOSED)
 
 
 def main(argv):
```

**My advice on 1.16: no hurry.** It guards against an arXiv entry with two titles or two ids, and nobody has seen arXiv send one (not searched for). It needs a new
proposal and Chad's own comment. If it were merged without that approval, the weekly run would decide nothing. So put it into the next change that
needs his approval anyway.

## Limits

- Claude wrote the examiner, and Claude ran it again here. That reproduces the result. It is not independent validation. Your count is the part made by another system.
- The examiner rebuilds decisions from stored answers. It doesn't show that those answers are true.
- NOT CHECKED: GitHub run 52623671355, which I can't open from here, and `approve.py check`, which reads the approval comment live. No GitHub runner was used.
- Nothing was pushed, merged or approved, and no live requests were made.
