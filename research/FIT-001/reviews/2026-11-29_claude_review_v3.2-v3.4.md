# FIT-001 review record — Kimi v3.2 → v3.3 → v3.4 (2026-11-29)

**Status:** Draft dossier. **No training run has been executed or authorized.** This file records
three review rounds held on 2026-11-29. It is append-only (M12): later rounds add new files and
never rewrite this one.

**Evidence labels used:** VERIFIED FROM SOURCE, CONTRIBUTOR REPORTED, SELF-TESTED, NOT VERIFIED.
SELF-TESTED means Claude wrote and ran the check, so it is not independent validation (M10).

**Files**

| File | What it is | sha256 |
|---|---|---|
| `../submissions/2026-11-29_kimi_v3.2.md` | Kimi's v3.2 Stage 0 revision, verbatim | `67cd5905…a2` |
| `../submissions/2026-11-29_kimi_v3.3.md` | Kimi's v3.3 corrected passages, verbatim | `98738d86…57` |
| `../submissions/2026-11-29_kimi_v3.4.md` | Kimi's v3.4 corrected passages, verbatim | `ccb4cb8c…f2` |
| `../scripts/review_2026-11-29_checks.py` | Every check below (C1–C6), NumPy only | — |
| `../scripts/review_2026-11-29_checks.out` | Output of that script, pasted verbatim below | — |

Full hashes are printed by `sha256sum research/FIT-001/submissions/*.md`.

---

## 1. Failures and errors first (M8)

1. **Reviewer error (Claude): the width-35 counterexample was stated ambiguously.** The v3.2 review
   said random ReLU features at width 35 "memorized" the p = 7 table. It did not say whether
   "memorized" meant train accuracy (argmax) or exact interpolation (zero residual). Kimi measured
   the second, could not reproduce it, and spent a round on it. The claim holds under train accuracy,
   the definition t₂ uses, and fails under exact interpolation (C4). Reviews must name the metric.
2. **Reviewer error (Claude), caught before reporting:** the first run of the pair-indicator check
   added two NumPy booleans (`(a==i)+(b==j)`), which gives logical OR, not 2. The residual came out
   6.48 instead of ~0. It was fixed and rerun before any result was reported (C3 is the fixed version).
3. **Kimi v3.2 errors, all corrected by v3.3–v3.4:** coupled Adam frozen as primary although Power et
   al. used AdamW; "exact memorization *requires* width p²" (the construction shows sufficiency only);
   t_g start bound 99,900 (must be 99,500); split total 10,204 (is 9,204); two citations with no
   reference.
4. **Kimi v3.3 errors, corrected by v3.4:** "the primary arm now matches the original baseline" while
   still using β₂ = 0.999, no warmup and full batch; the Gning citation was missing its coauthor;
   "no unverified placeholders remain" was false when written.
5. **Still open after v3.4:** see §4.

## 2. Round summary

| Round | Kimi submission | Review outcome |
|---|---|---|
| 1 | v3.2 full revision | Not authorization-ready: 5 items (optimizer, width overclaim, t_g bound, split typo, citations) |
| 2 | v3.3 corrected passages | Appendix A.1–A.5 reproduced exactly; 3 items left (width-35 definition, optimizer still mismatched, citations) |
| 3 | v3.4 corrected passages | All three resolved; minor items in §4 remain |

A prior Claude review of v3.1/v3.2 took place on 2026-10-25/26. It is not preserved in this repository.

## 3. Checks and results

### C1 — Projector rank flip under diagonal gauge (Kimi A.1/A.2), SELF-TESTED
Kimi's code run unchanged. Matches Kimi's reported numbers exactly.

### C2 — Unequal-rank projector theorem, SELF-TESTED
‖P₁−P₂‖₂ = 1 and ‖P₁−P₂‖²_F ≥ |r₁−r₂| on 200 random unequal-rank subspace pairs. This is a numerical
check of a known identity, not a proof.

### C3 — Pair-indicator construction, p = 7, SELF-TESTED
Width p² = 49 fits the full table exactly (ReLU) or to ~1e−15 (tanh). This shows **sufficiency only**.

### C4 — Width-35 counterexample, both metrics, SELF-TESTED
This uses Kimi's A.4 generator with an argmax accuracy check added. Under exact interpolation, width
35 fails (residual 0.71–0.81). Under train accuracy, width 35 reaches 100% for 8 of 200 seeds, and
width 49 reaches 100% for all three seeds tested while still failing exact interpolation.
**Anti-vacuity control (M3):** at width 7, the same accuracy check returns 100% for 0 of 200 seeds,
so the check can say "no". Kimi v3.4 independently reports the same seed list (CONTRIBUTOR REPORTED,
consistent with C4).

### C5 — Window and split arithmetic, SELF-TESTED
### C6 — v3.4 batch-512 compute budget, SELF-TESTED
This checks the arithmetic only. The CPU throughput figures (10–30 GFLOPS) are Kimi's assumptions and
were not measured. The Stage 1 and Stage 2 run counts (54, 100) used in Kimi's budget were not checked
against the dossier.

**Script output (verbatim):**

```
== C1 projector rank flip and column-normalized repair (Kimi A.1/A.2) ==
raw: rank 253->252 max=5.779e-03 F=1.000051 2=1.000000
colnorm: rank 253->253 max=3.402e-08 F=0.000004 2=0.000003

== C2 theorem: ||P1-P2||_2 = 1 and ||P1-P2||_F^2 >= |r1-r2| for unequal ranks ==
200 trials pass; min(F^2 - |dr|) = 5.6e-05 (must be >= 0)

== C3 pair-indicator construction p=7, C=20, width 49 ==
relu max residual 0.0
tanh max residual 2.4841240175987878e-15

== C4 random ReLU features: exact-fit residual vs train accuracy ==
width 35 [(0.731, 0.939), (0.809, 0.98), (0.711, 0.939)]
width 49 [(0.401, 1.0), (0.291, 1.0), (0.267, 1.0)]
width 35: seeds 1..200 at 100% train accuracy: 8 [37, 38, 41, 53, 124, 188, 192, 199]
anti-vacuity, width 7, seeds 1..200 at 100%: 0

== C5 arithmetic ==
last t_g start (6-pt window to t+500): 99500 | last t2 start (to s+100): 99900
split total: 9204 | untouched: 3565 | 0.4*113^2 = 5107.6

== C6 v3.4 per-step FLOPs at batch 512 ==
batch 512 | FLOPs/step 2.666e+08 | per 100k steps 2.666e+13
full-batch FLOPs/step 2.660e+09 | ratio 9.98
CPU-h per 100k-step run at 30 / 10 GFLOPS: 0.247 / 0.741
```

### Source checks (2026-11-29)
All web reads used a summarizing fetch tool, not a raw page download. Exact wording below is as that
tool returned it.

| Claim | Label | Note |
|---|---|---|
| Power et al. (arXiv:2201.02177): AdamW, lr 1e−3, weight decay 1, β₁ 0.9, β₂ 0.98, 10-update linear warmup, batch min(512, half the training set) | VERIFIED FROM SOURCE | Read from the paper PDF |
| grokking-integrability README states "AdamW, lr=1e-3, weight_decay=1.0, beta2=0.98" and cites Power et al. | VERIFIED FROM SOURCE | Read from raw README on `main`; it also lists 2602.16746, 2604.06256 and 2603.28964 |
| Xu, *Low-Dimensional and Transversely Curved Optimization Dynamics in Grokking*, arXiv:2602.16746 | VERIFIED FROM SOURCE | Sole author; submitted 2026-02-18; v3 2026-04-03 |
| Xu, *Early-Warning Signals of Grokking via Loss-Landscape Geometry*, arXiv:2602.16967 | VERIFIED FROM SOURCE | Submitted 2026-02-19; v3 2026-04-03 |
| Xu, *Spectral Edge Dynamics Reveal Functional Modes of Learning*, arXiv:2604.06256 | VERIFIED FROM SOURCE | Submitted 2026-04-06 |
| Gning & Dohmatob, *Statistical Vignettes on the Grokking Phenomenon*, arXiv:2610.18811 | VERIFIED FROM SOURCE (authors, title, the two abstract sentences Kimi quotes) | Dates: see O1 |
| Ootani, *Grokking Is Conditional and Fragile…*, arXiv:2607.05104 | VERIFIED FROM SOURCE (exists; submitted 2026-07-06) | |
| Xu (2026) lead-time figures, exponents and causal-intervention results quoted in v3.3 | NOT VERIFIED | Only abstract pages were read |

## 4. Open items after v3.4

- **O1. Gning version dates conflict.** The abs page lists the submission as 2026-10-14 and v2 as
  2026-10-19. Kimi v3.4 gives v1 as Oct 13 17:47 UTC and v2 as Oct 15. The v2 date conflicts outright.
  The v1 discrepancy may be a time-zone or tool artifact. Fix: cite as arXiv:2610.18811 (2026) and
  record which version was read.
- **O2. β₁ provenance.** v3.4 calls β₁ "unspecified in any source." Power et al. set β₁ = 0.9. The
  value is unchanged; only the provenance line is wrong.
- **O3. Train-accuracy evaluation set under minibatching.** Batch 512 is now frozen. The spec must
  state that t₂ and t_m use accuracy over the full 5,108-example training set, not the current batch.
  v3.2 Item 4 does not say which.
- **O4. Budget inputs.** The 10–30 GFLOPS throughput and the Stage 1/2 run counts are unchecked (C6).
- **O5. No consolidated spec.** The branch dossier (`FIT-001_DRAFT.md`) is still v3.1. v3.2–v3.4 exist
  only as patch documents. Stage 0 authorization should be given against one consolidated, hashed
  v3.4 specification, not against four documents read together.

## 5. Next decision / open door (M15)

The Stage 0 science question is unchanged and unrun. With the frozen v3.4 optimizer (AdamW, β₂ 0.98,
warmup 10, batch 512), does the width-256 tanh MLP reach ≥ 99% held-out accuracy across the 6-point
window, with t ≤ 99,500, in at least 3 of 5 seeds? Authorizing those five runs is the owner's
decision, after O3 and O5.

---

**Provenance (M13):** The v3.2–v3.4 submissions were authored by Kimi (Moonshot AI; model version not
recorded) and are reproduced verbatim. The reviews, check script and this record were AI-produced by
Claude (Anthropic, Opus 5.5). Human validation: not performed; checks are SELF-TESTED. Human
editing/curation: direction by Chad Holland, who relayed documents between Kimi and Claude. Human
responsibility for the final artifact: Chad Holland. Human review level: direction only.

*Vincit Omnia Veritas.*
