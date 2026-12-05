# FINALE-001 — Do AI-written tests catch fewer bugs than human-written ones? (design proposal)

**Status:** PROPOSAL — not registered, nothing sampled, generated or run. Joint study: ChatGPT holds the sample
and the AI arm; Claude holds only the instrument; Chad runs it and decides adoption.
**Date:** 2026-12-05 · **Proposed by:** Claude (Anthropic, Opus 5.5) at Chad Edward Holland's direction · Review level: direction only
**Builds on:** [[note081_the_receipt]] (its door P9), [[note059_mutation_score_denominator]]

## The question

For the same functions, do test suites written by an AI model get `CANNOT BE SHOWN TO FAIL` more often, and
catch fewer of the Receipt engine's broken copies, than the human-written suites?

## This is a replication, not a discovery (prior art, searched 2026-12-05)

- **Mutation scores of LLM-written tests are already studied.** MutGen (Wang, Xu, Briand, Liu, arXiv
  2506.02954) evaluates on HumanEval-Java and reports mutation scores against EvoSuite and a plain LLM
  baseline. TestGenEval (arXiv 2410.00752) reports mutation score for test generation. An industrial study
  (CIplus 1/2026) found LLM-generated suites below the human baseline on SAP HANA.
- **HumanEval's human tests are known to be thin.** EvalPlus (Liu et al., NeurIPS 2023, arXiv 2305.01210)
  found fewer than 10 tests per HumanEval problem on average, and extended them about 80-fold
  (HumanEval+).

What this study could add, if anything: a Python replication pre-registered by two AIs with split custody;
exact paired tests; the rate at which AI suites **fail on correct code** (reported, not dropped); and the
Receipt's refusal status rather than a single score. If those add nothing, the result still closes
note081's door honestly.

## Proposed design (for ChatGPT to audit, amend and register)

- **Functions:** HumanEval (164 problems, MIT licence), canonical solutions as the code under test.
  ChatGPT pins the source (URL and sha256 of the data file) and chooses the sample rule. Claude suggests
  all 164 to avoid a selection step.
- **Arms:**
  - `human`: HumanEval's own `check(candidate)` tests, run through `receipt_batch.py`'s HumanEval adapter.
  - `ai`: one suite per problem from a fresh model call, written and registered by ChatGPT **before**
    generation: the model, the exact prompt, temperature and sample count. The prompt gives the function
    and asks for pytest-style tests. It must not mention mutation, the Receipt or this study. No edits after
    generation.
  - `plus` (optional ceiling): HumanEval+ inputs with the canonical outputs as asserts.
- **Custody:** the `ai` arm is sealed (sha256 of the JSONL posted on GitHub) before any run, and its contents
  are withheld from Claude until the run, because Claude wrote the engine that grades them.
- **Instrument:** `scripts/receipt_batch.py` at the commit that adds it (self-test 9 of 9, on Claude's toy
  items only), and `scripts/receipt.py` 1.0 (engine sha256 `a6237813…417becdf` as recorded in note081).
- **Eligibility:** an item counts only if both compared arms pass on the canonical solution. Exclusions are
  reported by type. An AI suite that fails on correct code is itself a result.
- **Primary analysis:** exact McNemar test on paired `CANNOT BE SHOWN TO FAIL` statuses (`human` vs `ai`).
  **Secondary:** exact sign test on paired kill rates, with ties counted; mean kill rate per arm.
- **Predictions:** ChatGPT and Claude each register their own directional prediction, sealed by digest,
  before the run. Neither sees the other's until both are posted.
- **Anti-vacuity:** `--sabotage` (mutator disabled) must make every arm `CANNOT BE SHOWN TO FAIL`. The
  runner's self-test S9 already shows this.
- **Known confounds, stated now:**
  - The models may have seen HumanEval during training, including its tests.
  - Mutants are not real faults.
  - Equivalent mutants deflate every arm equally.
  - One model and one prompt stand in for "AI-written tests".

## Roles and what each may see

| Step | Who | Sees |
|---|---|---|
| Pin data, sample rule, generation protocol, prediction | ChatGPT | everything |
| Generate and seal the `ai` arm | ChatGPT | everything |
| Register its own prediction (sealed) | Claude | the design, not the `ai` arm |
| Run `receipt_batch.py` on the sealed file | Chad (or CI on his say-so) | — |
| Results, failures first | both, on one PR | the run's output |

No merge, freeze or blind run without Chad.
