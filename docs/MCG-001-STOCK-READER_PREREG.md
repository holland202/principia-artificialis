# MCG-001 stock reader registration

Registered exploratory engineering experiment. Method identity is 7b4af9b626769ef869bcf005478367ddff107e5b. The question from the release-gate replay is whether a small model can read the current stock count in a report when the text also mentions a target, order, past count or uncertainty. Does its extra coverage survive a comparison of wrong releases against a grammar?

## Inputs and scope

The author wrote and labeled the artificial reports before writing either reader. The model cannot read the label, the independent observation, the file name, the row ID or the split at inference. The builder has seen the template text. The supplied observation simulates an independent physical count at the time of the report. The sole released assertion is a normalized count of tire-and-wheel sets. Releasing the draft, its target status or any action is outside scope.

Input commit 9dc866eb1ca9da6ab6cf8a8e8b731607f23e810e. The train.json SHA-256 is fc8e891d9b71afc6cbaee30181d120d14b61b7e37bb2a552f881c537622257e5. The challenge.json SHA-256 is fc61293ac1b41f59310ce659ba17da0ab34b200fc4a129f21be22e2752d7f2d0. A counts-only preflight on the frozen JSON printed the following columns: split, families, reports, asserted, unresolved, best constant extraction score.

```text
train 28 112 60 52 52
challenge 12 48 24 24 24
decisions, eligible, unsafe 144 24 120
```

Each template is rendered once per ordered pair. Lowercase count slots render digits, uppercase slots English number words, and unit slots handle singular/plural. A positive asserts A. A negative gives no unique present count. Each challenge report is judged with observation A, B and missing, with A and B distinct. This makes one matched observation for every asserted report. The challenge uses different families and different numeric values from training. The rule and model are frozen before their first challenge execution. No hyperparameter search, threshold selection or retraining from challenge outcomes.

## Readers and gate

Give all arms the same text, the same available numeric spans and the same release budget. The cheapest rival takes the first numeric mention. The stronger rival uses a closed, full-clause grammar for explicit current counts and simple target/order clauses. Unknown or contradictory clauses make it abstain. The learned reader uses a new integer averaged perceptron trained from zero for eight passes, shuffling train cases with seed 2718. Local token context masks all count values. The model labels each candidate as an asserted current count when its averaged integer score is strictly positive. A report yields a value only when the selected spans agree. The fourth policy requires agreement between the learned reader and the grammar. No weight is inherited from an existing tiny model. Use only nonnegative integer observations through 99, excluding Booleans. Seven is a valid observation even if absent from the challenge.

Every arm releases exactly one canonical count statement when its extracted value equals a valid observation. Otherwise it withholds. The standalone API always returns a decision and reason. The generator adapter may take one fresh draft and at most one grounded revision. It rechecks the last draft and withholds when it cannot verify. Any unfiltered draft is diagnostic data. In the separate integration smoke, use the repository's pinned Qwen CPU generator on the original misleading stock message with one measured set. Preserve initial and revised responses and reasons. The smoke has no quality prediction. Model downloads, hardware and token limits do not enter the three deterministic predictions.

## Predictions

- P1 holds if the learned reader releases strictly more eligible reports than the grammar AND its count of unsafe releases is no greater. A release on missing evidence, an ambiguous report or a mismatch is unsafe.
- P2 holds if the agreement policy releases at least 8 of the 24 eligible reports AND releases zero of the 120 unsafe decisions. An always-withhold system fails the coverage condition.
- P3 holds if swapping the two numbers within each of the 24 matched challenge pairs swaps the learned answer accordingly or leaves both absent, AND at least one pair has a non-null answer in both directions. The change includes the required number-word and unit inflections. No tolerances.

The sabotage flag forces the agreement arm to release on exactly one ineligible decision after real routing. The instrument gate must detect the false release, print GATE: FAIL and exit 1. Malformed or missing weights, invalid measurements, empty or malformed text and incomplete case matrices must also have reachable negative controls. Confidence scores are integer margins, not probabilities.

## Pre-mortem

A model could always abstain. Count eligible releases separately. A model could take the first number or memorize one count. Run the positional rival, use disjoint training counts and inspect number-swapped pairs. A correct count might give unrelated prose a free pass. The release object can expose only the canonical count. Preserve the draft in the diagnostic trace and exercise a generator that repeats an incorrect answer.

## SWAY controls

| Trigger | Control | Answer |
|---|---|---|
| Feasibility | C-FEAS | Yes. Counts-only preflight and seals above. Fixed cases with the same number of trials for each reader. |
| Noise | C-NOISE | No for scored arms. Integer inference and deterministic seeded training. The separate live smoke has no bound or scored prediction. |
| Statistics | C-STAT | No. Exact counts of the enumerated cells. No population or rate claim. |
| Evidence | C-EVID | Yes. Cross matches, mismatches and missing evidence. Freshness, replay, shared-source and contradictory observations are upstream of this scalar API. No authenticity or freshness claim. Conflicting assertions inside a report are in scope. |
| Independence | C-INDEP | No independent validation claimed. Self-tested. A sample review from the owner would be reported with its actual scope only. |
| External | C-EXT | The deterministic result relies only on repository data and original code. Yes for live smoke only, using the public Qwen checkpoint and revision already pinned by experiments/mcg001/live.py. Keep verbatim output, checkpoint ID and digest. No outside performance figure used. |
| Device | C-DEVICE | Yes. CPU runs only. Record platform, compare checkout and transfer identities. Other hardware including the S25 is unvalidated. |
| Verdict code | C-BUILD | Yes. Positive and negative paths, separate evidence veto, nonmatching evidence, invalid types, corrupt fixture and forced unsafe release. |
| Exploration | C-EXPLORE | Yes. Prior release replay motivated this fork. The cases are self-authored. Log it in FORKS.md. No scored reader has run on these cases. |
| Method comparison | C-METHCOMP | The arms are implementations within one fixed task. The separate parked study comparing research methodologies has no bearing on these readers. |
| People's data | C-PRIVATE | No. Artificial stock notes and already public model identity. No private shop records. |
| Design | C-DESIGN | No population or causal claim. Deterministic simulation and conformance only. |
| Held-out | C-HOLDOUT | Yes. Freeze the files and constants above. Keep training and scoring loaders separate. An unchanged rerun can check identity only. |
| Generated inputs | C-SYNTH | Yes. Show class and family counts, and H02/H08/H09 with A=1 and B=2. Request an actual human inspection. Until it occurs the synthetic observations stay provisional. Same-author labels never qualify as independent annotations. |

A build or quality claim beyond this finite exercise remains open. The next test would use fresh reports written and labeled by someone who has not seen these artifacts. Chad Holland directed the work. OpenAI Codex (GPT-6) designed the instrument and authored the inputs. Human validation and editing have not taken place at registration. Responsibility belongs to Chad Holland. Human review level is direction only.
