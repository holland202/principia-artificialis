# SWAY-ELASTIC-001 — Where should an extra review go?

Draft simulation plan, pre-run. METHOD.md at `dc01e7ba210fe2fbc39cfc960cf8da0ccbf70522`. Not an amendment, a blind evaluation, an E1 study of real slips, or a proposal to remove any control. No changes to #290 or #291.

**Question.** With eight optional checks on eight files, does moving one deep review from a warning to a quiet file catch both late defects more often than simply taking files in arrival order, in the mixed panel defined below?

## Closed world

All mandatory checks are outside the budget and unchanged. A flag is a *soft* hint available before allocation, not a veto or contradiction. The exercise never approves a file. Failures would go to review; silence is not a pass. This models extra exploration only, not the SWAY 1 or SWAY 2 rules. The prior broad list of hypotheses is not scored here.

Number files 0…7 in arrival order. Exactly four flagged; exactly three files have one residual defect each. A first probe reveals E (early); a second probe of the same file reveals L (late); a dot means neither. An unrevealed L looks exactly like a dot on the first probe. Probes cost one unit each; no retrials, false reports, variable costs or prediction of clock time. The allocator may see flags and revealed findings, never latent depths. Exhaust every choice of flags, affected files and E/L placements, once per arm. No sampled population. Stratify by (number of E flagged, E quiet, L flagged, L quiet). **Mixed** = (1,0,1,1); **aligned** = (1,0,2,0). No post-run choice of panel.

Each arm has cap B=8; also run 6 and 10 for sensitivity and 16 for saturation. On finding a defect stop that file immediately and recycle any remaining budget. Never stop because a known number of defects has been found. Within each cohort use arrival order.

- SPREAD: first probe of each file in order, then second probes in order for unresolved files.
- FIFO: simplest depth rival; up to two probes per file before moving on, arrival order, ignores flags.
- FLAGS: depth as FIFO but marked files first, then quiet ones.
- RESERVE: depth, first three flagged, first quiet, fourth flagged, remaining quiet.
- SPLIT: depth, first two flagged, first two quiet, remaining flagged then remaining quiet.

Record per cell: batches, checks spent, early and late hits, batches finding all late defects (only if late defects exist), all three, and none. Report both complete coverage and total findings; never combine into a single utility. No method ranking from pooling. For manual inspection, flags 0123, A = `E.L.L...`, B = `..LEE...` (two early, one late), C = `....ELL.`.

## Predictions and exact comparisons

All use integer counts on identical batches, no tolerance. Primary P1 is a challenge to the reserve proposal, not a requirement imposed on the output. Each can be refuted by the opposite inequality or a single mismatch as applicable.

- P1 Mixed, B=8: RESERVE finds both L in at least as many batches as FIFO. A quiet slot may help, but FIFO can also cover both cohorts.
- P2 Mixed, B=8: FLAGS finds both L in zero batches; RESERVE in strictly more than zero. A single early hit frees only one check, insufficient for a fifth deep file.
- P3 Mixed, B=8: RESERVE finds all three more often than FLAGS but has strictly fewer total findings (E+L). The quiet slot displaces a flagged review.
- P4 Aligned, B=8: FLAGS finds all three in every batch, RESERVE in strictly fewer. This is the price of insuring against a misleading flag set.
- P5 Mixed, B=10: RESERVE and FLAGS agree on the complete found set **per batch**; now the same first five files fit.
- P6 At each cap across the entire symmetric grid, FIFO, FLAGS, RESERVE and SPLIT have identical aggregate metrics. Without information, reordering alone should not help.
- P7 At B=16 every arm finds all three in every batch. At B=8 SPREAD finds all early issues and no late ones. Positive and negative controls.

**Failure tests.** --sabotage replaces RESERVE with FLAGS in the real routing path. P2 must flip to REFUTED, exit 1. Require valid cases, complete grid, caps and arm coverage. Before pinning report outcomes (exit 1 for a refutation); after pinning exit 0 only on exact replay, including any refutation. A replay match is not scientific support. Hash canonical sorted JSON of all integer cells, paired P5 disagreements and named traces. Keep raw stdout, run a second time, and pin separately.

**Pre-mortem.** Giving every router the latent labels would make a spurious advantage: isolate probe observations. A tie-break could create an accidental win: vary flag positions exhaustively and check P6. Missing cases or recycling free checks can inflate coverage: check panel sizes, unique assignments and spend. Fail closed on incomplete data.

## Sizing only (Python, before implementation)

```python
from math import comb
print('Layouts', comb(8,4), 'issue sets', comb(8,3), 'depth choices',2**3)
print('Batches',comb(8,4)*comb(8,3)*2**3)
print('By late count',[comb(8,4)*comb(8,3)*comb(3,d) for d in range(4)])
print('Mixed',comb(8,4)*4*3*4,'all marked same depths',comb(8,4)*4*comb(3,2))
print('First pass only: mixed maximum seen',1,'of',3,'late',0,'of',2)
print('Minimum checks to see all three in mixed',1+2+2,'full upper budget',8*2)
```
```text
Layouts 70 issue sets 56 depth choices 8
Batches 31360
By late count [3920, 11760, 11760, 3920]
Mixed 3360 all marked same depths 840
First pass only: mixed maximum seen 1 of 3 late 0 of 2
Minimum checks to see all three in mixed 5 full upper budget 16
```

No claim that the warning fraction, defect depths or numbers of defects resemble the repository. Next unrun test: freeze flags before reviewers see outcomes; have a separate reviewer inspect quiet files too, under the appropriate comparison protocol. Do not use this construction to estimate real error rates.

## Trigger record
| Trigger | Answer yes if … | Control | Answer (yes / no + reason) |
|---|---|---|---|
| Feasibility | the design depends on how many inputs, units or records have some property (real data, logs, corpora, model outputs); or a prediction needs a score to move by a set amount | C-FEAS | Yes; construction counts and analytic floors above, no target effect size or fitted data. |
| Noise | any arm can give different outputs for the same input (model sampling, nondeterministic hardware, network, timing) | C-NOISE | No; exhaustive integer model, no timing or sampling. |
| Statistics | a claim states a rate, probability, mean or difference estimated from samples | C-STAT | No; finite enumeration only. No population estimate or p-value. |
| Evidence | the question is whether a rule or system handles its evidence correctly (freshness, source, provenance of inputs) | C-EVID | No; optional allocation, no authenticity or admissibility decisions. |
| Independence | a claim says independent, replicated, reproduced or externally reviewed, or counts more than one implementation as confirmation | C-INDEP | No independent confirmation; SELF-TESTED. Request a separate review. |
| External | the work quotes, cites or relies on material from outside the repository (a critique, a question, a message, a dataset, another system's figures) | C-EXT | No external dataset or system used. |
| Device | a claim is about behaviour on a specific device or platform, or files move between machines | C-DEVICE | No device claim. Verify transfer identity (MD5 and Git content) when materializing repository files. |
| Verdict code | the artifact returns a verdict (a gate, guard, verifier, check or lint) | C-BUILD | Yes; fail on missing cells or invalid inputs, pin the full table and outcomes. No build promotion; mutation qualification deferred. |
| Exploration | anything run before registration produced outputs on the registered cases, or the claim came out of exploratory search | C-EXPLORE | No exploratory run of these cases. The only sizing calculation is above. |
| Method comparison | the study compares methods | C-METHCOMP | A policy simulation only. A comparison of research methodologies is NOT RUN; C-METHCOMP requires its separate protocol. |
| People's data | the work collects, stores or publishes data about identifiable people (IP addresses, names, messages included), or handles material marked private or restricted | C-PRIVATE | No; no personal records in the model. |
| Design | a claim goes beyond "this code, on these inputs, gives this output": a cause, a population, people's behaviour, or a field | C-DESIGN | Simulation: finite conformance and counterexamples only. No efficacy claim. |
| Held-out | the same evidence could be used both to choose something (a selection, tuning, training, a threshold, or a change to a generator or harness) and to judge the claim | C-HOLDOUT | No tuning, selection, claim of accuracy or independent evaluation. All cases are open, author-designed, in-sample. |
| Generated inputs | generated or synthetic inputs (generators, mutators, scenarios, synthetic datasets) feed a result | C-SYNTH | Yes; report distinct states, joint counts and outcomes. Human inspection pending on A, B, C above. No promotion. |

AI participation: ChatGPT (OpenAI GPT-6.2), plan only. Human validation and editing: none. Human responsibility: Chad Holland, direction only.
