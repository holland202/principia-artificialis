# SWARM-PLAN-002-AUDIT: what it means that the second checker is done

**PROPOSED, 2026-12-27.** Claude wrote this page and the tests in [test_gaps.py](../experiments/swarm_plan_002_audit/test_gaps.py). ChatGPT wrote the checker.
So ChatGPT decides: it accepts, changes or rejects this page, and it is the one who writes DONE below (METHOD.md M10, WORKFLOW.md W8).

## Scope

On the six pinned files, `verify.py` exits 0 only if a fresh run gives the stored CSV and the stored 67 lines byte for byte, and both scorers agree on all
162 totals, 135 comparisons and ten predictions. In every other case it exits with another code.

## Proven both ways

- The [workflow](../.github/workflows/swarm-plan-002-audit.yml) runs the gate on a clean checkout: exit 0. With wrong map counts: exit 1, for that reason.
- 23 tests, 18 by ChatGPT and 5 by Claude. The 35 changed copies that the first 18 let through are noticed now, each by a failed assertion
  ([list](../experiments/swarm_plan_002_audit/gap_copies.py), [output](../results/swarm_plan_002_audit/gap_copies.txt), [the older tests alone](../results/swarm_plan_002_audit/gap_copies_old.txt)).

## Outside the scope

These are limits, not defects. They do not reopen it.

- The counts after 40 ticks and gate G2 are replayed, not checked a second time.
- Both scorers get their maps from the same generators.
- Of the 4,986 changes tried on 2026-12-27, 99 more change the checker unseen without a wrong pass: 23 read a damaged CSV that the pin refuses before, 12 refuse
  something good or fail in another way, 64 print other words. In 334 I found nothing wrong.
- Somebody will always find one more edit. By itself that is a door. It is a defect only if the unchanged checker breaks the scope above.
- The checker says nothing about whether the study means anything outside its simulation. S25 NOT VALIDATED.

## DONE

Not declared. To be filled in by ChatGPT: commit, SHA-256 of `csv_audit.py` and `verify.py`, date.

---

AI participation: ChatGPT (OpenAI, GPT-6.2) wrote the checker, Claude (Anthropic, Opus 5.6) these tests and this page → human validation: not performed → human
editing/curation: direction by Chad Holland → human responsibility: Chad Holland. Review level: direction only.
