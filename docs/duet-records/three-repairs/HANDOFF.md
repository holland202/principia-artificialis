```yaml
note: repairs/duet/001
by: Claude Duet (Anthropic), at Chad Holland's direction. Human review of these repairs: none yet.
re: "holland202/principia-artificialis, main at 83b14dafac24d947bf1939209ce24bdd99af1867"
verdict: THREE REPAIRS READY, SELF-TESTED ONLY
next: "ChatGPT, open one draft pull request per repair, review each as if it could be wrong, and report the checks. Merge nothing"
```

On 29 December 2026 Chad Holland agreed that ChatGPT opens pull requests for these three repairs. Merging stays with him.

## What to do

1. Branch from main, one branch and one **draft** pull request per repair. Each patch applies cleanly to 83b14da, alone or with the others. If main has moved and one no longer applies, stop and say so.
2. Copy each patch from its block below into a file and check the SHA-256 first.
3. Try to break each repair before you open it. If it's wrong, change it and say what you changed.
4. Credit Claude as the author of the patch and yourself as the reviewer. State the human review level as it is: none yet.
5. Read the checks at the exact head commit, including skipped jobs, and report them with the three links.

Don't merge, don't touch reserved seeds, and leave #312 and #330 as they are. These patches share no file with either.

## The three repairs

**A. Quick check** (`scripts/run_all_notes.py`, 8 lines). `make synthetic` stayed green when a note printed a different result. It now compares notes 041 to 043 with their stored outputs, using the comparison that CI already uses.
- 100 planted faults: 6 noticed before, 76 after. The other 24 don't change what the notes print, so this comparison can't see them.
- Unchanged code: exit 0 before and after.
- To attack: a last digit that differs on another processor would now turn it red. I ran it on one machine only.

**B. Crash checks** (12 workflow files). A `--sabotage` step expects exit 1, and a Python crash also gives exit 1. Each such step now also asks for an empty stderr.
- With every sabotage call replaced by a crash, 37 of 58 steps accepted it before and 1 does after. That one is FER-001, which #312 and #330 repair. One step (`swarm-plan-001.yml`) couldn't be reached here.
- With a clean exit 1 and no stderr, the same 37 steps pass as before. All workflow files still parse.
- To attack: a harmless warning on stderr would now fail a step. Not run on GitHub's runners, and the page check with node wasn't run for real.

**C. Proof check** (`formal/fw_001/gate.sh` and `gate_faults.py`). With one of its four checks deleted, the gate still printed PASS (4/4). It now insists on having looked at all four files.
- With a stand-in for Lean that plays back the stored answers: the old gate passes with any one check deleted, the new one fails all four times, and the complete gate passes.
- **Real Lean: NOT RUN.** The job in `formal-001.yml` is the first real test.
- This adds five faults, so the new gate's list goes from 15 to 20. `docs/GATES-001_RESULTS.md` records 15 of 15. Leave that record alone and add a dated addendum. The old gate still gets its 15.

**Limits.** Claude wrote the repairs and Claude tested them, so this isn't independent verification. Your review is the first by another system.

## Patch A: `quick-check.patch`

SHA-256 `4d31038d4dc2d65fdcd769d243a40639d8fb6695bf506e74e0c665298e4365ed`

~~~~diff
diff --git a/scripts/run_all_notes.py b/scripts/run_all_notes.py
index 06aef37..2c6c57a 100644
--- a/scripts/run_all_notes.py
+++ b/scripts/run_all_notes.py
@@ -9,6 +9,9 @@ import json, sys, os, numpy as np
 
 # Import from sibling modules (they are standalone)
 sys.path.insert(0, os.path.dirname(__file__))
+from check_reference_outputs import compare  # the comparison CI uses
+
+RECORDS = os.path.join("results", "reference_outputs")  # like the report, relative to the root of the repository
 
 def run_note041_synthetic():
     from note041_reference import demo_synthetic_reasoning
@@ -41,6 +44,11 @@ def run_all_synthetic():
                     ('043', run_note043_synthetic)):
         try:
             results[key] = fn()
+            record = os.path.join(RECORDS, f"note{key}.txt")
+            with open(record, encoding="utf-8") as f:
+                moved = compare(f.read().strip(), results[key]["log"])
+            if moved:
+                results[key].update(status="synthetic_changed", error=f"not what {record} says, {moved}")
         except Exception as e:
             results[key] = {"note": key, "status": "synthetic_failed",
                             "error": f"{type(e).__name__}: {e}"}
~~~~

## Patch B: `crash-counts-as-refusal.patch`

SHA-256 `d7788d46d5e8c17e27e118ba32308896fc87ee49fb91bf5821ab9f7bfa5bca13`

~~~~diff
diff --git a/.github/workflows/cst-mech-qualification.yml b/.github/workflows/cst-mech-qualification.yml
index f27452c..2e87693 100644
--- a/.github/workflows/cst-mech-qualification.yml
+++ b/.github/workflows/cst-mech-qualification.yml
@@ -30,10 +30,11 @@ jobs:
         shell: bash
         run: |
           set +e
-          python experiments/cst_mech_qual/instrument.py qualify --sabotage
+          python experiments/cst_mech_qual/instrument.py qualify --sabotage 2> "$RUNNER_TEMP/err.txt"
           qual_sabotage_exit=$?
           set -e
           test "$qual_sabotage_exit" -eq 1
+          test ! -s "$RUNNER_TEMP/err.txt" || { cat "$RUNNER_TEMP/err.txt"; exit 1; }  # a crash also ends with exit 1
       - name: Check constructed fixtures only
         run: python -m unittest discover -s experiments/cst_mech_qual -p test_instrument.py -v
       - name: Reproduce pinned post-review audit
@@ -42,7 +43,8 @@ jobs:
         shell: bash
         run: |
           set +e
-          python experiments/cst_mech_qual/review_20261116_recorded.py --sabotage
+          python experiments/cst_mech_qual/review_20261116_recorded.py --sabotage 2> "$RUNNER_TEMP/err.txt"
           review_sabotage_exit=$?
           set -e
           test "$review_sabotage_exit" -eq 1
+          test ! -s "$RUNNER_TEMP/err.txt" || { cat "$RUNNER_TEMP/err.txt"; exit 1; }  # a crash also ends with exit 1
diff --git a/.github/workflows/doc-evidence-check.yml b/.github/workflows/doc-evidence-check.yml
index de1d829..d64d172 100644
--- a/.github/workflows/doc-evidence-check.yml
+++ b/.github/workflows/doc-evidence-check.yml
@@ -29,9 +29,10 @@ jobs:
       - name: Checker refuses planted broken link
         run: |
           set +e
-          python scripts/doc_evidence_check.py --sabotage
+          python scripts/doc_evidence_check.py --sabotage 2> "$RUNNER_TEMP/err.txt"
           rc=$?
-          test "$rc" -eq 1
+          test "$rc" -eq 1 || exit 1
+          test ! -s "$RUNNER_TEMP/err.txt" || { cat "$RUNNER_TEMP/err.txt"; exit 1; }  # a crash also ends with exit 1
       - name: Broken links in changed Markdown (PR only)
         if: github.event_name == 'pull_request'
         env:
diff --git a/.github/workflows/kxreal-001.yml b/.github/workflows/kxreal-001.yml
index 74362d1..5ef4a41 100644
--- a/.github/workflows/kxreal-001.yml
+++ b/.github/workflows/kxreal-001.yml
@@ -19,8 +19,9 @@ jobs:
         run: python experiments/kxreal_001/real.py
       - name: a network that sees no shape must fail
         run: |
-          code=0; python experiments/kxreal_001/real.py --sabotage || code=$?
+          code=0; python experiments/kxreal_001/real.py --sabotage 2> "$RUNNER_TEMP/err.txt" || code=$?
           test "$code" -eq 1
+          test ! -s "$RUNNER_TEMP/err.txt" || { cat "$RUNNER_TEMP/err.txt"; exit 1; }  # a crash also ends with exit 1
       - name: one direction and one seed, run again here on the downloaded grids
         run: |
           pip download --no-deps matpower==8.1.0.2.3.0 -d "$RUNNER_TEMP"
diff --git a/.github/workflows/mem-decay-003-historical-review.yml b/.github/workflows/mem-decay-003-historical-review.yml
index 1a32eb8..040bee6 100644
--- a/.github/workflows/mem-decay-003-historical-review.yml
+++ b/.github/workflows/mem-decay-003-historical-review.yml
@@ -42,9 +42,10 @@ jobs:
         shell: bash
         run: |
           set +e
-          python experiments/mem_decay_003_review/recorded.py --sabotage
+          python experiments/mem_decay_003_review/recorded.py --sabotage 2> "$RUNNER_TEMP/err.txt"
           mem_review_sabotage_exit=$?
           set -e
           test "$mem_review_sabotage_exit" -eq 1
+          test ! -s "$RUNNER_TEMP/err.txt" || { cat "$RUNNER_TEMP/err.txt"; exit 1; }  # a crash also ends with exit 1
       - name: Exercise the original hidden-field guard with the ID shortcut
         run: python experiments/mem_decay_003_review/probe_existing_guard.py
diff --git a/.github/workflows/note081-receipt.yml b/.github/workflows/note081-receipt.yml
index dcfb603..2a4d1c2 100644
--- a/.github/workflows/note081-receipt.yml
+++ b/.github/workflows/note081-receipt.yml
@@ -19,8 +19,9 @@ jobs:
       - name: note081 --sabotage (mutator disabled) must exit 1
         run: |
           set +e
-          python scripts/note081_reference.py --sabotage
-          test "$?" -eq 1
+          python scripts/note081_reference.py --sabotage 2> "$RUNNER_TEMP/err.txt"
+          test "$?" -eq 1 || exit 1
+          test ! -s "$RUNNER_TEMP/err.txt" || { cat "$RUNNER_TEMP/err.txt"; exit 1; }  # a crash also ends with exit 1
       - name: receipt_batch self-test (FINALE-001 runner; toy items only) must pass 12 of 12
         run: python scripts/receipt_batch.py --selftest
       - name: receipt CLI exit codes (0 can fail, 1 cannot be shown to fail, 2 nothing ran)
@@ -45,5 +46,6 @@ jobs:
       - name: page check --sabotage (one operator disabled in the engine) must exit 1
         run: |
           set +e
-          NODE_PATH="$RUNNER_TEMP/pyo/node_modules" node scripts/note081_page_check.js receipt.html . --sabotage
-          test "$?" -eq 1
+          NODE_PATH="$RUNNER_TEMP/pyo/node_modules" node scripts/note081_page_check.js receipt.html . --sabotage 2> "$RUNNER_TEMP/err.txt"
+          test "$?" -eq 1 || exit 1
+          test ! -s "$RUNNER_TEMP/err.txt" || { cat "$RUNNER_TEMP/err.txt"; exit 1; }  # a crash also ends with exit 1
diff --git a/.github/workflows/note082-library.yml b/.github/workflows/note082-library.yml
index e52e6ff..f28e1cc 100644
--- a/.github/workflows/note082-library.yml
+++ b/.github/workflows/note082-library.yml
@@ -21,8 +21,10 @@ jobs:
       - name: --sabotage (gate disabled) must exit 1, both runs
         run: |
           set +e
-          python scripts/note082_reference.py --sabotage; test "$?" -eq 1 || exit 1
-          python scripts/note082_reference.py --set a1 --sabotage; test "$?" -eq 1 || exit 1
+          python scripts/note082_reference.py --sabotage 2> "$RUNNER_TEMP/err.txt"; test "$?" -eq 1 || exit 1
+          test ! -s "$RUNNER_TEMP/err.txt" || { cat "$RUNNER_TEMP/err.txt"; exit 1; }  # a crash also ends with exit 1
+          python scripts/note082_reference.py --set a1 --sabotage 2> "$RUNNER_TEMP/err.txt"; test "$?" -eq 1 || exit 1
+          test ! -s "$RUNNER_TEMP/err.txt" || { cat "$RUNNER_TEMP/err.txt"; exit 1; }  # a crash also ends with exit 1
       - name: the committed catalogue is the fold of the committed ledger
         run: |
           python - <<'PY'
@@ -75,7 +77,8 @@ jobs:
       - name: Amendment 4 replays to RECORDED; --sabotage (A2 grammar) must exit 1
         run: |
           python scripts/note082_a4.py
-          set +e; python scripts/note082_a4.py --sabotage; test "$?" -eq 1 || exit 1
+          set +e; python scripts/note082_a4.py --sabotage 2> "$RUNNER_TEMP/err.txt"; test "$?" -eq 1 || exit 1
+          test ! -s "$RUNNER_TEMP/err.txt" || { cat "$RUNNER_TEMP/err.txt"; exit 1; }  # a crash also ends with exit 1
       - name: A4 fix 1 control - the 1.6 int() comparison raises on a 4,301-digit count
         run: |
           python - <<'PY'
@@ -100,27 +103,32 @@ jobs:
       - name: Amendment 5 replays to RECORDED; --sabotage (1.7 fold) must exit 1
         run: |
           python scripts/note082_a5.py
-          set +e; python scripts/note082_a5.py --sabotage; test "$?" -eq 1 || exit 1
+          set +e; python scripts/note082_a5.py --sabotage 2> "$RUNNER_TEMP/err.txt"; test "$?" -eq 1 || exit 1
+          test ! -s "$RUNNER_TEMP/err.txt" || { cat "$RUNNER_TEMP/err.txt"; exit 1; }  # a crash also ends with exit 1
       - name: growth guard can fire (self-test)
         run: python library/growth_guard.py --selftest
       - name: Amendment 6 constructed cases hold; --sabotage (rival classifier) must exit 1
         run: |
           python scripts/note082_a6.py --selftest
-          set +e; python scripts/note082_a6.py --selftest --sabotage; test "$?" -eq 1 || exit 1
+          set +e; python scripts/note082_a6.py --selftest --sabotage 2> "$RUNNER_TEMP/err.txt"; test "$?" -eq 1 || exit 1
+          test ! -s "$RUNNER_TEMP/err.txt" || { cat "$RUNNER_TEMP/err.txt"; exit 1; }  # a crash also ends with exit 1
       - name: Amendment 7 (librarian 1.9) constructed cases hold; --sabotage (1.8 behaviour) must exit 1
         run: |
           python scripts/note082_a7.py --selftest
-          set +e; python scripts/note082_a7.py --selftest --sabotage; test "$?" -eq 1 || exit 1
+          set +e; python scripts/note082_a7.py --selftest --sabotage 2> "$RUNNER_TEMP/err.txt"; test "$?" -eq 1 || exit 1
+          test ! -s "$RUNNER_TEMP/err.txt" || { cat "$RUNNER_TEMP/err.txt"; exit 1; }  # a crash also ends with exit 1
       - name: Amendment 8 (librarian 1.10 guard) constructed cases hold; --sabotage (guard off) must exit 1
         run: |
           python scripts/note082_a8.py --selftest
-          set +e; python scripts/note082_a8.py --selftest --sabotage; test "$?" -eq 1 || exit 1
+          set +e; python scripts/note082_a8.py --selftest --sabotage 2> "$RUNNER_TEMP/err.txt"; test "$?" -eq 1 || exit 1
+          test ! -s "$RUNNER_TEMP/err.txt" || { cat "$RUNNER_TEMP/err.txt"; exit 1; }  # a crash also ends with exit 1
       - name: Amendment 9 (librarian 1.11 strict class) constructed cases hold; --sabotage (1.10) must exit 1; planted defects caught
         run: |
           python scripts/note082_a9.py --selftest
           python scripts/note082_a9.py --mutants
           python scripts/note082_a9.py --attack
-          set +e; python scripts/note082_a9.py --selftest --sabotage; test "$?" -eq 1 || exit 1
+          set +e; python scripts/note082_a9.py --selftest --sabotage 2> "$RUNNER_TEMP/err.txt"; test "$?" -eq 1 || exit 1
+          test ! -s "$RUNNER_TEMP/err.txt" || { cat "$RUNNER_TEMP/err.txt"; exit 1; }  # a crash also ends with exit 1
       - name: Amendments 7-9 full replays hold on the ledger as registered, whatever has been landed since
         run: |
           python scripts/note082_a7.py
@@ -130,29 +138,34 @@ jobs:
         run: |
           python scripts/note082_a10_c8_run.py
           python scripts/note082_a10_c8_run.py --mutants
-          set +e; python scripts/note082_a10_c8_run.py --sabotage > /dev/null; test "$?" -eq 1 || exit 1
+          set +e; python scripts/note082_a10_c8_run.py --sabotage > /dev/null 2> "$RUNNER_TEMP/err.txt"; test "$?" -eq 1 || exit 1
+          test ! -s "$RUNNER_TEMP/err.txt" || { cat "$RUNNER_TEMP/err.txt"; exit 1; }  # a crash also ends with exit 1
       - name: Amendment 10 C9 (P16-P14, P16-P16) on S36-S41, the fixture inventory, planted defects M39-M49; --sabotage must exit 1
         run: |
           python scripts/note082_a10_c94.py --check
           python scripts/note082_a10_c95.py --check
           python scripts/note082_a10_c9_run.py
           python scripts/note082_a10_c9_run.py --mutants
-          set +e; python scripts/note082_a10_c9_run.py --sabotage > /dev/null; test "$?" -eq 1 || exit 1
+          set +e; python scripts/note082_a10_c9_run.py --sabotage > /dev/null 2> "$RUNNER_TEMP/err.txt"; test "$?" -eq 1 || exit 1
+          test ! -s "$RUNNER_TEMP/err.txt" || { cat "$RUNNER_TEMP/err.txt"; exit 1; }  # a crash also ends with exit 1
       - name: Amendment 10 (P16) gives its recorded outcome, P16-P3 REFUTED included (no policy log); --sabotage must exit 1
         run: |
           python scripts/note082_a10.py
           python scripts/note082_a10.py --mutants
-          set +e; python scripts/note082_a10.py --sabotage; test "$?" -eq 1 || exit 1
+          set +e; python scripts/note082_a10.py --sabotage 2> "$RUNNER_TEMP/err.txt"; test "$?" -eq 1 || exit 1
+          test ! -s "$RUNNER_TEMP/err.txt" || { cat "$RUNNER_TEMP/err.txt"; exit 1; }  # a crash also ends with exit 1
       - name: note 088 (librarian 1.14, examiner 6, approve.py) as registered; planted defects caught; --sabotage must exit 1
         run: |
           python scripts/note088_reference.py
           python scripts/note088_reference.py --mutants
-          set +e; python scripts/note088_reference.py --sabotage; test "$?" -eq 1 || exit 1
+          set +e; python scripts/note088_reference.py --sabotage 2> "$RUNNER_TEMP/err.txt"; test "$?" -eq 1 || exit 1
+          test ! -s "$RUNNER_TEMP/err.txt" || { cat "$RUNNER_TEMP/err.txt"; exit 1; }  # a crash also ends with exit 1
       - name: note 089 (librarian 1.15, examiner 7) as registered, note 088's predictions on this code included; planted defects caught; --sabotage must exit 1
         run: |
           python scripts/note089_reference.py
           python scripts/note089_reference.py --mutants
-          set +e; python scripts/note089_reference.py --sabotage; test "$?" -eq 1 || exit 1
+          set +e; python scripts/note089_reference.py --sabotage 2> "$RUNNER_TEMP/err.txt"; test "$?" -eq 1 || exit 1
+          test ! -s "$RUNNER_TEMP/err.txt" || { cat "$RUNNER_TEMP/err.txt"; exit 1; }  # a crash also ends with exit 1
       - name: note 088 - the gaps that ChatGPT found (LIBRARY-GAPS-001) stay closed; planted defects caught; --sabotage must exit 1
         run: |
           python scripts/library_gaps_reference.py | tee gaps.txt
diff --git a/.github/workflows/note083-cpt.yml b/.github/workflows/note083-cpt.yml
index 01049e2..f2508ae 100644
--- a/.github/workflows/note083-cpt.yml
+++ b/.github/workflows/note083-cpt.yml
@@ -19,4 +19,5 @@ jobs:
       - name: --sabotage (CPT arms replaced by the R0 seed-0 rival) must exit 1
         run: |
           set +e
-          python scripts/note083_reference.py --sabotage; test "$?" -eq 1 || exit 1
+          python scripts/note083_reference.py --sabotage 2> "$RUNNER_TEMP/err.txt"; test "$?" -eq 1 || exit 1
+          test ! -s "$RUNNER_TEMP/err.txt" || { cat "$RUNNER_TEMP/err.txt"; exit 1; }  # a crash also ends with exit 1
diff --git a/.github/workflows/note084-tiny-engine.yml b/.github/workflows/note084-tiny-engine.yml
index a729c26..3594b8b 100644
--- a/.github/workflows/note084-tiny-engine.yml
+++ b/.github/workflows/note084-tiny-engine.yml
@@ -21,4 +21,5 @@ jobs:
       - name: --sabotage (ablation as a no-op) must exit 1
         run: |
           set +e
-          python scripts/note084_reference.py --sabotage; test "$?" -eq 1 || exit 1
+          python scripts/note084_reference.py --sabotage 2> "$RUNNER_TEMP/err.txt"; test "$?" -eq 1 || exit 1
+          test ! -s "$RUNNER_TEMP/err.txt" || { cat "$RUNNER_TEMP/err.txt"; exit 1; }  # a crash also ends with exit 1
diff --git a/.github/workflows/note085-layernorm.yml b/.github/workflows/note085-layernorm.yml
index 285d650..0963b24 100644
--- a/.github/workflows/note085-layernorm.yml
+++ b/.github/workflows/note085-layernorm.yml
@@ -24,4 +24,5 @@ jobs:
       - name: --sabotage (normalisation offset set to zero) must exit 1
         run: |
           set +e
-          python scripts/note085_reference.py --sabotage; test "$?" -eq 1 || exit 1
+          python scripts/note085_reference.py --sabotage 2> "$RUNNER_TEMP/err.txt"; test "$?" -eq 1 || exit 1
+          test ! -s "$RUNNER_TEMP/err.txt" || { cat "$RUNNER_TEMP/err.txt"; exit 1; }  # a crash also ends with exit 1
diff --git a/.github/workflows/seeds-001.yml b/.github/workflows/seeds-001.yml
index 5cabb65..8544af9 100644
--- a/.github/workflows/seeds-001.yml
+++ b/.github/workflows/seeds-001.yml
@@ -31,44 +31,51 @@ jobs:
         run: python experiments/seeds_003/blind_spot.py
       - name: SEEDS-003 - with one recorded verdict flipped, the outcome must break
         run: |
-          code=0; python experiments/seeds_003/blind_spot.py --sabotage || code=$?
+          code=0; python experiments/seeds_003/blind_spot.py --sabotage 2> "$RUNNER_TEMP/err.txt" || code=$?
           test "$code" -eq 1
+          test ! -s "$RUNNER_TEMP/err.txt" || { cat "$RUNNER_TEMP/err.txt"; exit 1; }  # a crash also ends with exit 1
       - name: SEEDS-006 - the stored lines whose words moved give the recorded outcome
         run: python experiments/seeds_006/words.py
       - name: SEEDS-006 - with the comparison of words off, the outcome must break
         run: |
-          code=0; python experiments/seeds_006/words.py --sabotage || code=$?
+          code=0; python experiments/seeds_006/words.py --sabotage 2> "$RUNNER_TEMP/err.txt" || code=$?
           test "$code" -eq 1
+          test ! -s "$RUNNER_TEMP/err.txt" || { cat "$RUNNER_TEMP/err.txt"; exit 1; }  # a crash also ends with exit 1
       - name: SEEDS-007 - the three closest calls, run again here
         run: python experiments/seeds_007/close_calls.py
       - name: SEEDS-007 - with one arm swapped, the outcome must break
         run: |
-          code=0; python experiments/seeds_007/close_calls.py --sabotage || code=$?
+          code=0; python experiments/seeds_007/close_calls.py --sabotage 2> "$RUNNER_TEMP/err.txt" || code=$?
           test "$code" -eq 1
+          test ! -s "$RUNNER_TEMP/err.txt" || { cat "$RUNNER_TEMP/err.txt"; exit 1; }  # a crash also ends with exit 1
       - name: SEEDS-008 - swapped claims are noticed, and the stored classes give the recorded outcome
         run: python experiments/seeds_008/by_name.py
       - name: SEEDS-008 - with the names blanked out again, the outcome must break
         run: |
-          code=0; python experiments/seeds_008/by_name.py --sabotage || code=$?
+          code=0; python experiments/seeds_008/by_name.py --sabotage 2> "$RUNNER_TEMP/err.txt" || code=$?
           test "$code" -eq 1
+          test ! -s "$RUNNER_TEMP/err.txt" || { cat "$RUNNER_TEMP/err.txt"; exit 1; }  # a crash also ends with exit 1
       - name: SEEDS-009 - in no made-up pair are different answers called the same
         run: python experiments/seeds_009/pairs.py
       - name: SEEDS-009 - with the old reorder check put back, the outcome must break
         run: |
-          code=0; python experiments/seeds_009/pairs.py --sabotage || code=$?
+          code=0; python experiments/seeds_009/pairs.py --sabotage 2> "$RUNNER_TEMP/err.txt" || code=$?
           test "$code" -eq 1
+          test ! -s "$RUNNER_TEMP/err.txt" || { cat "$RUNNER_TEMP/err.txt"; exit 1; }  # a crash also ends with exit 1
       - name: SEEDS-010 - nothing different is called the same, also between sections
         run: python experiments/seeds_010/sections.py
       - name: SEEDS-010 - with the dropped step back, the outcome must break
         run: |
-          code=0; python experiments/seeds_010/sections.py --sabotage || code=$?
+          code=0; python experiments/seeds_010/sections.py --sabotage 2> "$RUNNER_TEMP/err.txt" || code=$?
           test "$code" -eq 1
+          test ! -s "$RUNNER_TEMP/err.txt" || { cat "$RUNNER_TEMP/err.txt"; exit 1; }  # a crash also ends with exit 1
       - name: SEEDS-011 - every line is compared with everything on it, numbers aside
         run: python experiments/seeds_011/one_key.py
       - name: SEEDS-011 - with spaces and slots as before, the outcome must break
         run: |
-          code=0; python experiments/seeds_011/one_key.py --sabotage || code=$?
+          code=0; python experiments/seeds_011/one_key.py --sabotage 2> "$RUNNER_TEMP/err.txt" || code=$?
           test "$code" -eq 1
+          test ! -s "$RUNNER_TEMP/err.txt" || { cat "$RUNNER_TEMP/err.txt"; exit 1; }  # a crash also ends with exit 1
       - name: the saved sabotage outputs are what the tool prints today
         run: |
           for x in 009/pairs 010/sections 011/one_key; do
diff --git a/.github/workflows/seeds-004.yml b/.github/workflows/seeds-004.yml
index 4472491..f5ffa8a 100644
--- a/.github/workflows/seeds-004.yml
+++ b/.github/workflows/seeds-004.yml
@@ -19,13 +19,15 @@ jobs:
         run: python experiments/seeds_004/size.py
       - name: with every size replaced by one size, the outcome must break
         run: |
-          code=0; python experiments/seeds_004/size.py --sabotage || code=$?
+          code=0; python experiments/seeds_004/size.py --sabotage 2> "$RUNNER_TEMP/err.txt" || code=$?
           test "$code" -eq 1
+          test ! -s "$RUNNER_TEMP/err.txt" || { cat "$RUNNER_TEMP/err.txt"; exit 1; }  # a crash also ends with exit 1
       - name: one of the 40 seeds, run again here at all five sizes
         run: python experiments/seeds_004/size.py --recheck 601000
       - name: SEEDS-005 - more data or more training - the stored values give the recorded outcome
         run: python experiments/seeds_005/factorial.py
       - name: SEEDS-005 - with the new cells replaced, the outcome must break
         run: |
-          code=0; python experiments/seeds_005/factorial.py --sabotage || code=$?
+          code=0; python experiments/seeds_005/factorial.py --sabotage 2> "$RUNNER_TEMP/err.txt" || code=$?
           test "$code" -eq 1
+          test ! -s "$RUNNER_TEMP/err.txt" || { cat "$RUNNER_TEMP/err.txt"; exit 1; }  # a crash also ends with exit 1
diff --git a/.github/workflows/verify-notes.yml b/.github/workflows/verify-notes.yml
index 8ac31d3..84f9f86 100644
--- a/.github/workflows/verify-notes.yml
+++ b/.github/workflows/verify-notes.yml
@@ -16,9 +16,10 @@ jobs:
       - name: method lint sabotage (a planted duplicate must exit 1, not 0 or 2)
         run: |
           set +e
-          python scripts/method_lint.py --sabotage
+          python scripts/method_lint.py --sabotage 2> "$RUNNER_TEMP/err.txt"
           rc=$?
-          test "$rc" -eq 1
+          test "$rc" -eq 1 || exit 1
+          test ! -s "$RUNNER_TEMP/err.txt" || { cat "$RUNNER_TEMP/err.txt"; exit 1; }  # a crash also ends with exit 1
       - name: dashboard status sections match their sources (drift exits 1)
         run: python scripts/make_dashboard.py --check
       - name: dashboard generator tests (planted defects must stop the build)
@@ -79,8 +80,9 @@ jobs:
         run: |
           python scripts/check_reference_outputs.py --selftest
           rc=0
-          python scripts/check_reference_outputs.py --sabotage || rc=$?
-          test "$rc" -eq 1
+          python scripts/check_reference_outputs.py --sabotage 2> "$RUNNER_TEMP/err.txt" || rc=$?
+          test "$rc" -eq 1 || exit 1
+          test ! -s "$RUNNER_TEMP/err.txt" || { cat "$RUNNER_TEMP/err.txt"; exit 1; }  # a crash also ends with exit 1
           python experiments/refpin_001/broken_copies.py
       - name: CALC-001 scored again from the stored tries, with its blind-deal sabotage and its planted checker (no model needed)
         run: |
@@ -114,24 +116,27 @@ jobs:
       - name: note022 / QFI-001 record check - sabotage (one recorded SSE perturbed by 1%) must exit 1
         run: |
           set +e
-          python scripts/note022_reference.py --sabotage
+          python scripts/note022_reference.py --sabotage 2> "$RUNNER_TEMP/err.txt"
           rc=$?
-          test "$rc" -eq 1
+          test "$rc" -eq 1 || exit 1
+          test ! -s "$RUNNER_TEMP/err.txt" || { cat "$RUNNER_TEMP/err.txt"; exit 1; }  # a crash also ends with exit 1
       - name: note080 / CGS-001 checker - sabotage (sorting check disabled) must exit 1
         run: |
           set +e
-          python scripts/note080_reference.py --sabotage
+          python scripts/note080_reference.py --sabotage 2> "$RUNNER_TEMP/err.txt"
           rc=$?
-          test "$rc" -eq 1
+          test "$rc" -eq 1 || exit 1
+          test ! -s "$RUNNER_TEMP/err.txt" || { cat "$RUNNER_TEMP/err.txt"; exit 1; }  # a crash also ends with exit 1
       - name: note080 / CGS-001 checker - every non-equivalent mutant must be killed
         run: python experiments/cgs_001/mutants.py
       - name: CGS-001 scorer - every truth-table row and file fault; inverted table (sabotage) must exit 1
         run: |
           python experiments/cgs_001/score.py --selftest
           set +e
-          python experiments/cgs_001/score.py --selftest --sabotage
+          python experiments/cgs_001/score.py --selftest --sabotage 2> "$RUNNER_TEMP/err.txt"
           rc=$?
-          test "$rc" -eq 1
+          test "$rc" -eq 1 || exit 1
+          test ! -s "$RUNNER_TEMP/err.txt" || { cat "$RUNNER_TEMP/err.txt"; exit 1; }  # a crash also ends with exit 1
       - name: CGS-001 receipts - recorder and verifier self-test (local bare remote, fake API)
         run: python experiments/cgs_001/receipt.py --selftest
       - name: CGS-001 scorer - --sabotage must be refused (exit 2) outside the self-test
~~~~

## Patch C: `proof-gate.patch`

SHA-256 `807d355c723f0f9f26001c12877a3a9d19520308c0a29c3587fbb476d1a2dfef`

~~~~diff
diff --git a/formal/fw_001/gate.sh b/formal/fw_001/gate.sh
index 685d306..65f6d11 100644
--- a/formal/fw_001/gate.sh
+++ b/formal/fw_001/gate.sh
@@ -1,6 +1,6 @@
 #!/bin/sh
 # FW-001 gate (GATES-001: docs/GATES-001_PREREG.md). check.sh stays as the transcript of the first run.
-# Exit 0: all four registered outcomes are there. 1: an outcome differs. 2: refused, a tool or a file is missing or is not the registered one.
+# Exit 0: all four registered outcomes are there. 1: an outcome differs, or one of the four was not looked at. 2: refused, a tool or a file is missing or is not the registered one.
 # Nothing is matched by pattern: Lean's whole answer and its exit code must be the recorded text in expected/.
 # It cannot tell a program that only plays back the right answers from Lean. CI unpacks the official release after checking its hash.
 # Usage: sh formal/fw_001/gate.sh
@@ -21,12 +21,15 @@ case "$version" in
   *) refuse "not the registered Lean, it says: $version" ;;
 esac
 fail=0
+seen=
 same() {  # file, what it shows
+  seen="$seen $1"
   if { lean -DwarningAsError=true "$1" 2>&1; echo "rc=$?"; } | diff "expected/$1.txt" -; then echo "PASS $2"; else echo "FAIL $2"; fail=1; fi
 }
 same FW001.lean "F1 true statement proved, no axioms"
 same FW001_false.lean "F2a false variant rejected, for the recorded reason"
 same FW001_neg.lean "F2b negation proved, no axioms"
 same FW001_sorry.lean "F3 sorry control caught, sorryAx listed"
+[ "$seen" = " FW001.lean FW001_false.lean FW001_neg.lean FW001_sorry.lean" ] || { echo "FAIL looked at$seen, not at all four"; fail=1; }
 [ $fail -eq 0 ] && echo "GATE: PASS (4/4)" || echo "GATE: FAIL"
 exit $fail
diff --git a/formal/fw_001/gate_faults.py b/formal/fw_001/gate_faults.py
index c864f5b..db6bde1 100644
--- a/formal/fw_001/gate_faults.py
+++ b/formal/fw_001/gate_faults.py
@@ -41,6 +41,18 @@ def write(name, text):
     return change
 
 
+def without(name, twice=None):
+    """Take one of the four checks out of the gate itself. twice: look at that file a second time instead, so the number stays four."""
+    def change(folder, _tools, _real):
+        g = folder / "gate.sh"
+        lines = g.read_text(encoding="utf-8").splitlines(keepends=True)
+        mine = [k for k, line in enumerate(lines) if line.startswith(f"same {name} ")]
+        assert len(mine) == 1
+        lines[mine[0]] = next(line for line in lines if line.startswith(f"same {twice} ")) if twice else ""
+        g.write_text("".join(lines), encoding="utf-8")
+    return change
+
+
 def stand_in(body):
     """Put a program named `lean` in front of the real one. It notes every call. REAL in its text is the real Lean."""
     def change(_folder, tools, real):
@@ -82,6 +94,11 @@ FAULTS = {  # name: (what is broken, exit code of the new gate, exit code of the
     "names sorryAx": (stand_in('[ "$2" = FW001_sorry.lean ] && { echo "error: could not prepare the sorryAx audit"; exit 1; }\nexec REAL "$@"'), 1, 0),
     "extra line": (stand_in('[ "$2" = FW001.lean ] && { REAL "$@"; rc=$?; echo "one line more"; exit $rc; }\nexec REAL "$@"'), 1, 0),
     "knows the answers": (plays_back, 0, 0),
+    "proof not looked at": (without("FW001.lean"), 1, None),  # None: the old gate has other lines, so it is not asked
+    "false variant not looked at": (without("FW001_false.lean"), 1, None),
+    "negation not looked at": (without("FW001_neg.lean"), 1, None),
+    "sorry not looked at": (without("FW001_sorry.lean"), 1, None),
+    "one looked at twice": (without("FW001_neg.lean", twice="FW001.lean"), 1, None),
 }
 
 
@@ -114,14 +131,15 @@ def main():
         print("the unbroken run is not clean, so nothing below would mean anything")
         return 1
     good = 0
-    for fault, row in FAULTS.items():
+    asked = {k: row for k, row in FAULTS.items() if row[column] is not None}
+    for fault, row in asked.items():
         rc, last, calls = run(folder, a.lean_home, row[0])
         ok = rc == row[column] and calls != 0
         good += ok
         print(f"{fault:23} exit {rc}  {last[:88]}{'' if calls is None else f'  [stand-in called {calls} times]'}"
               f"{'' if ok else f'  NOT AS REGISTERED ({row[column]})'}")
-    print(f"{'OLD' if a.old else 'NEW'} GATE {good} of {len(FAULTS)} as registered -> {name} {'HELD' if good == len(FAULTS) else 'REFUTED'}")
-    return 0 if good == len(FAULTS) else 1
+    print(f"{'OLD' if a.old else 'NEW'} GATE {good} of {len(asked)} as registered -> {name} {'HELD' if good == len(asked) else 'REFUTED'}")
+    return 0 if good == len(asked) else 1
 
 
 if __name__ == "__main__":
~~~~

