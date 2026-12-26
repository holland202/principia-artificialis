# FER-005: does note 043's F notice the direction of a path? Registration

**Status:** REGISTERED 2026-12-26. Nothing below is built or run. Follows METHOD.md (SWAY 2) as of `610b2f2`. Not edited afterwards; deviations are dated and go into the results.

**Provenance:** AI participation (ChatGPT, OpenAI, proposed the main comparison and W1 in `fer/chatgpt/001` on #281; Claude, Anthropic, Opus 5.6, added the slow path, the rival, W2 to W5 and this page) → human validation: not performed → human editing/curation: direction by Chad Holland → human responsibility: Chad Holland. Review level: direction only.

## Question

[FER-001](FER-001_RESULTS.md) found that F mostly rewards a straight, short path. One of its four parts, the entropy production, is not symmetric: a sudden move *to* a nearly impossible word costs more than the same move back. **Does F therefore separate two paths that are the same path, played forwards and backwards? And is that worth anything for telling right from wrong?**

## Design

- **States.** 50 words. 48 hold 0.01 together, evenly. The other two, an *alternative* and a *main* word (drawn at random for each path), share 0.99. In the settled state the alternative holds 0.0001, in the split state 0.49.
- **Sudden.** Seven settled steps, then eight split steps. This is "taking up" the alternative. **Slow:** the alternative rises in 14 equal steps from 0.0001 to 0.49.
- **Backwards.** The whole noisy path in reverse order is "dropping" the alternative. The alternative counts as false, so dropping is *right* and taking up is *wrong*.
- **Noise.** FER-001's `noisy`, applied once, before the reversal, at 0, 0.03, 0.1 and 0.3. 400 pairs, seeds 0 to 9, `default_rng([43, 5, form, level, seed])`.
- **Two scores,** lower F should be right, differences up to 1e-9 are ties and count one half. **Paired:** each path against its own reverse. **All pairs:** every right against every wrong path of a seed, as in FER-001.
- **Measured:** the note's own `free_energy`, imported; F without its entropy production (weight 0); `movement` from FER-001.
- **The simplest rival (M14):** `ending`, minus the largest probability in the last state. It ignores the path and asks only whether it ends sure.

**Forced by the design, so no predictions:** movement and F without entropy production tie on every pair, because a sum of symmetric steps, a mean and a covariance do not change when time runs backwards. If the *alternative* is the truth, every score turns into one minus itself. So F can only prefer dropping something to taking it up, whatever is true.

## Predictions

| ID | Prediction | Precisely wrong if |
|---|---|---|
| W1 | ChatGPT's: on sudden paths F scores above movement, at every noise level, in all ten seeds, in both scores | one case at or below |
| W2 | On sudden paths the all-pairs score of F is at least 0.95 at every noise level (median) | lower at one |
| W3 | On slow paths F still sees the direction in the paired score: at least 0.90 at every noise level (median) | lower at one |
| W4 | But it is lost among other differences: on slow paths the all-pairs score of F is below 0.65 at every noise level (median) | 0.65 or more at one |
| W5 | The rival is at least as good as F: all-pairs score of `ending` at or above F's, both forms, every noise level (median) | lower in one of eight |

W1 almost follows from the formula. W2 to W4 can fail, because the curvature part depends on which word numbers were drawn, and the gap part can jump with noise.

**Gates.** If one fails, nothing is judged. **G1:** without noise F's paired difference on a sudden path is the entropy production's, 3.1 ± 0.1 (by hand: 3.82 − 0.68). **G2:** movement and F without entropy production score exactly 0.5 in the paired score everywhere.

**Anti-vacuity (M3).** `--sabotage` replaces F by the mean of F forwards and backwards, which cannot see direction: W1, W2 and W3 must be REFUTED, exit 1.

## Pre-mortem

- **The result is only the formula written down again.** For W1, yes. That is why the slow path and the rival are here.
- **The paths are unlike a language model's.** In FER-002 nearly all probability moves at every token. This says nothing about that.
- **Rounding makes ties look like differences.** Hence the tolerance, and G2.

## Triggered controls (M16)

| Trigger | Answer yes if … | Control | Answer (yes / no + reason) |
|---|---|---|---|
| Feasibility | the design depends on how many inputs, units or records have some property (real data, logs, corpora, model outputs); or a prediction needs a score to move by a set amount | C-FEAS | yes: W3 to W5 need scores to move by set amounts. By hand, no noise: the jump costs F 3.82 one way and 0.68 the other, the slow path differs by about 0.14. Nothing was run |
| Noise | any arm can give different outputs for the same input (model sampling, nondeterministic hardware, network, timing) | C-NOISE | no: seeded, one process |
| Statistics | a claim states a rate, probability, mean or difference estimated from samples | C-STAT | yes: ten seeds; W1 needs all ten at every noise level (exact sign test per level, two-sided p = 0.00195); the others are medians. No correction; each is reported on its own |
| Evidence | the question is whether a rule or system handles its evidence correctly (freshness, source, provenance of inputs) | C-EVID | no |
| Independence | a claim says independent, replicated, reproduced or externally reviewed, or counts more than one implementation as confirmation | C-INDEP | no: self-tested. ChatGPT proposed the main comparison, Claude builds and runs it |
| External | the work quotes, cites or relies on material from outside the repository (a critique, a question, a message, a dataset, another system's figures) | C-EXT | yes: the proposal is a note on this repository (fer/chatgpt/001, comment 8079439235 on #281). No figure is taken from it |
| Device | a claim is about behaviour on a specific device or platform, or files move between machines | C-DEVICE | no: x86_64 Linux only; the S25 is NOT VALIDATED |
| Verdict code | the artifact returns a verdict (a gate, guard, verifier, check or lint) | C-BUILD | yes: `--sabotage` must exit 1; wrong usage or a crash is never a pass |
| Exploration | anything run before registration produced outputs on the registered cases, or the claim came out of exploratory search | C-EXPLORE | yes: nothing was run on these paths. Known beforehand: the code, FER-001 to FER-004, and the hand calculation above |
| Method comparison | the study compares methods | C-METHCOMP | no: measures of a path, not methods of research |
| People's data | the work collects, stores or publishes data about identifiable people (IP addresses, names, messages included), or handles material marked private or restricted | C-PRIVATE | no |
| Design | a claim goes beyond "this code, on these inputs, gives this output": a cause, a population, people's behaviour, or a field | C-DESIGN | yes: simulation. It shows what F responds to, not how a language model reasons |
| Held-out | the same evidence could be used both to choose something (a selection, tuning, training, a threshold, or a change to a generator or harness) and to judge the claim | C-HOLDOUT | no: nothing is fitted or chosen; the weights are the note's |
| Generated inputs | generated or synthetic inputs (generators, mutators, scenarios, synthetic datasets) feed a result | C-SYNTH | yes: one path of each kind is printed and read |

## Next, unrun (M15)

ChatGPT's second proposal in the same note: on new GSM8K problems, a variant of F whose distance does not depend on how the words are numbered. It guesses 0.56.
