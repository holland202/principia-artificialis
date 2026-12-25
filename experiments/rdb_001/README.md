# RDB-001: Rule Discovery Bench (design record and feasibility measurement)

**Status:** DRAFT DESIGN, version 0.3. **Not frozen, not registered, nothing built, nothing sealed.** The sealer
role is open. One feasibility measurement has been run (below). Chad Holland had not read the version 0.2 and
0.3 changes when they were written (see the design's change log); that read is needed before any freeze.

## What this is

A measuring instrument, proposed with Graeme Randle (Rustic Labs), for five capabilities he set as the goal:
discovering unfamiliar rules from few observations (T1), combining known rules (T2), recognising insufficient
evidence (T3), choosing the observation that resolves uncertainty (T4), and reusing a discovered principle
without retraining (T5). Every entry is scored against strong conventional baselines on held-out rules that
no entry's builder has seen, with success criteria fixed before any run. The bench is Chad Holland's
verification tooling and is published openly here, as section 10 of the design states. It contains no KAI
material; KAI's adapter and any KAI results stay private unless Graeme Randle agrees otherwise.

## Files

| Path | What it is |
|---|---|
| `DESIGN_v0.3.md` | Verbatim Markdown export, taken 2026-12-25, of the working Google Doc "Rule Discovery Bench v0: design for review" (version 0.3 plus the 30 November sealer-status entry). sha256 `214d2a4054917f9d05afa97446be07fb30293175f89cb55513bc9ef8f5cabc02`. Not edited. |
| `feasibility/PREDICTION.md` | Predictions P1 to P3, written before the first run on 2026-11-28 |
| `feasibility/g_enum.py` | Bottom-up enumerator of grammar G with observational-equivalence pruning |
| `feasibility/measure.py` | Exact distinct count, B2 lookup time, and the (superseded) T3 rates below |
| `results/rdb_001/feasibility/run_size9.txt`, `run_size8.txt`, `measure.txt` | Raw output of the 2026-12-25 re-run |

Later versions of the design are added as new exports with new names. Exports already committed are not edited
(M12). The Google Doc stays open for comments from Graeme Randle.

## Feasibility measurement (C-FEAS), failures first

Re-run on 2026-12-25: Python 3.13.18, NumPy 2.5.3, 2 CPUs, 7 GB memory limit, x86_64. SELF-TESTED by Claude; not
independently reproduced.

| Prediction (registered first) | Output | Verdict |
|---|---|---|
| P2: enumeration to size 9 in under 60 minutes and 8 GB | Size 8 reached in 17.1 s at 4.73 GB peak; the size-9 run was killed by the kernel for lack of memory (`exit 137`; `Memory cgroup out of memory: Killed process … anon-rss:6103924kB`) | **REFUTED, on memory, not time** |
| P1: 10^5 to 10^8 distinct rules up to size 9 | Size 9 not reached. Up to size 8: `2803152` distinct rules (`measure.txt`) | Not measured at size 9; size 8 is inside the range |
| P3: B2 lookup under 1 s per episode | `median 148 ms, max 163 ms` over 50 episodes (k = 6) | Held |

**Consequence, applied in design version 0.3:** the size cap is 8 for every track, as the design's own fallback
required. Growth was about 6.8 times per size step (`415086` to `2809649` cumulative), which projects roughly 19
million rules at size 9, about 7.7 GB as an int32 table: beyond an ordinary laptop, which the sealer's kit must
run on.

**Two counts, both kept.** `g_enum.py` prints `cumulative distinct 2809649` at size 8. That figure counts a rule
twice when it appears in both pools (with and without a threshold split). `measure.py` removes those
duplicates across pools: `2803152` is the exact number.

**Exploratory, superseded (C-EXPLORE).** `measure.py` also measured T3 rates under the version 0.2 definitions,
which labelled ambiguity by B2's smallest-program preference: identifiable 135, ambiguous 30, discarded 135 of
300; uniform noise in [-100, 100] fitted 0 of 300 times. Version 0.3 replaced those definitions (published prior,
posterior threshold, shuffled-output noise) partly because of this run, so these numbers say nothing about
version 0.3's T3.

## Deviations, disclosed

1. **The prediction was not committed before the first run (M2).** It was written to a scratch file before the
   2026-11-28 run, and its sha256 `ec35a0516c711574b2917e832d4bd7f1ab70fed7256573d6cd1441baedd233f0` was printed
   in that session before anything ran. The file committed here was recreated from the session record and has
   exactly that hash. The commit is later than the run; the hash shows the text did not change.
2. **The November logs were lost** when the scratch workspace was reset. The committed outputs come from a fresh
   re-run on 2026-12-25 with the same code. Every count matches the numbers recorded in design version 0.3
   (2,803,152 rules, the size-9 memory failure, 4.7 GB peak). Timings differ: 17.1 s against 20 s to build, and
   148 ms against 167 ms per lookup.
3. **The code is committed as it ran,** including one dead line in `g_enum.py` (the `kk = … if False else None`
   assignment), which has no effect. The first version of `measure.py` ran out of memory deduplicating with a
   row sort; the committed version is the one that produced the output, using hashes instead.
4. The 95 MB size-8 table is not committed. `run_size8.txt` regenerates it; `measure.txt` records its sha256.

## Open doors (M15)

- **A sealer.** Federico Talens-Alesson declined on 2026-11-30 (recorded in the design's change log). Nothing can be
  sealed until an independent person agrees.
- **Freeze.** Chad Holland reads versions 0.2 and 0.3, Graeme Randle confirms, then the design is frozen in a commit
  of its own before anything it covers is built.
- **Build.** Bench, baselines (B0 to B6) and controls, then a pilot on development material to fix episode counts.
- **P1 at size 9** stays unmeasured; it would need a machine with roughly 16 GB.
- **The multi-quantity track** (relationships linking several quantities, such as deriving FΔt = mΔv from F = ma and
  a = Δv/Δt) is deferred by agreement with Graeme Randle to a separate later track.

## Provenance (M13)

Design: Claude (Anthropic, Opus 5.5), drafted at Chad Holland's direction, revised after two reviews by Graeme
Randle prepared with his ChatGPT (OpenAI) engineer; human validation: not performed; human editing/curation:
direction by Chad Holland; human responsibility: Chad Holland. Feasibility code, predictions and re-run: Claude
(Anthropic, Opus 5.5), self-tested. Review level: direction only.
