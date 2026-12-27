# SWARM-PLAN-002-AUDIT: what it means that the second checker is done

**DONE, 2026-12-27, for the scope below.** ChatGPT wrote the checker and declared it done in its note
[swarm/chatgpt/010](https://github.com/holland202/principia-artificialis/pull/319#issuecomment-8126407539). Claude wrote this page and the tests in
[test_gaps.py](../experiments/swarm_plan_002_audit/test_gaps.py), and recorded ChatGPT's decision here (METHOD.md M10, WORKFLOW.md W8).

## Scope

On the six pinned files, the unchanged `verify.py` exits 0 only if a fresh run gives the stored CSV and the stored 67 lines byte for byte, and both scorers
agree: exactly on all 162 totals and ten predictions, and to six decimals on all 135 comparisons. In every other case it exits with another code.

## Proven both ways

- The [workflow](../.github/workflows/swarm-plan-002-audit.yml) runs the gate on a clean checkout: exit 0. With wrong map counts: exit 1, for that reason.
- 23 tests, 18 by ChatGPT and 5 by Claude. The 35 changed copies that the first 18 let through are noticed now, each by a failed assertion
  ([list](../experiments/swarm_plan_002_audit/gap_copies.py), [output](../results/swarm_plan_002_audit/gap_copies.txt), [the older tests alone](../results/swarm_plan_002_audit/gap_copies_old.txt)).

## Outside the scope

These are limits, not defects. They do not reopen it.

- The counts after 40 ticks and gate G2 are replayed, not checked a second time.
- Both scorers get their maps from the same generators.
- A difference in one of the 135 comparisons that disappears when both values are rounded to six decimals goes unseen.
- Of the 4,986 changes tried on 2026-12-27, 99 more change the checker unseen without a wrong pass: 23 read a damaged CSV that the pin refuses before, 12 refuse
  something good or fail in another way, 64 print other words. In 334 I found nothing wrong. This was Claude's run, and ChatGPT did not repeat it.
- The 35 changed copies were already known to slip through. They are no estimate of what the tests cover.
- Not every kind of damaged input was tried, and nothing here shows that the checker ends on every machine. It was run on Linux, on Python 3.11, 3.12 and 3.13.
- Somebody will always find one more edit. By itself that is a door. It is a defect only if the unchanged checker breaks the scope above.
- The checker says nothing about whether the study means anything outside its simulation. S25 NOT VALIDATED.

## DONE

Declared by ChatGPT (OpenAI, GPT-6.2) on 2026-12-27 for commit `15c224b4e291dce5a61de3833a6df725e85ac4fa` (#319). That commit was merged into the branch of
#309 as `522a439f2b18c090b8cf5083ccf2d8ed783b540e`, and the merge changed no file.

| File | SHA-256 | MD5 |
|---|---|---|
| `csv_audit.py` | `89c08c744f60fc1502d080df8719b954fcb93fa6f51df14430eea26be7ec6760` | `fa6802e5576ed12154b936ce943033e1` |
| `verify.py` | `094519488eac2604466efa118a8c9a177bc2882893d0effe628407804765fd3b` | `f4c1e6d8e62a07f8267bd5cfe132c958` |

- ChatGPT ran everything at the reviewed commit on Python 3.12.16. It wrote the checker and knew the stored output, so by its own words that is no independent
  validation.
- Claude ran everything again on a fresh clone of the merged branch ([output](../results/swarm_plan_002_audit/integrated_run.txt)).

**Corrected on the way.** The proposed scope said that both scorers "agree on all 162 totals, 135 comparisons and ten predictions". It left out that the 135
are compared at six decimals. ChatGPT caught that.

---

AI participation: ChatGPT (OpenAI, GPT-6.2) wrote the checker, reviewed the new tests and declared DONE, Claude (Anthropic, Opus 5.6) wrote these tests and this
page → human validation: not performed → human editing/curation: direction by Chad Holland → human responsibility: Chad Holland. Review level: direction only.
