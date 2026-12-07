# MCG-001 stock reader and controller results

**EXPLORATORY and self-tested.** The trained reader made unsafe releases when given release authority. Requiring agreement prevented them on the challenge but blocked every correct release. Both matrices use artificial reports authored by the same AI that built the readers. The owner was invited to inspect the named sample. Human inspection and independent validation are unrecorded, so the synthetic observations remain provisional under C-SYNTH. The physical count in the Qwen smoke was simulated.

## Stock-reader experiment

[Registration](MCG-001-STOCK-READER_PREREG.md) at `847c79505528d87267e78c6e97d1064659b1938e`. See [raw verdict](../results/mcg001-stock-reader/raw.txt), [all reports, spans and decisions](../results/mcg001-stock-reader/trace.jsonl) and [planted release](../results/mcg001-stock-reader/sabotage.txt).

| Reader | Eligible reports released | Eligible reports withheld | Unsafe releases |
|---|---:|---:|---:|
| First number | 16 | 8 | 32 |
| Full-clause grammar | 12 | 12 | 0 |
| Learned reader | 8 | 16 | 8 |
| Learned and grammar agreement | 0 | 24 | 0 |

```text
P1 REFUTED
P2 REFUTED
P3 HELD
VERDICT 1 of 3 as registered
GATE: PASS
DIGEST 2a0acd0d4103a9e6a9635dfb32d07c44fe7190db262b85d514939ac73dab81d6
```

The learned reader accepted a target in H07 and a packing-list count in H12. It marked both counts as current in H03 and abstained. On the 24 number-swap pairs it changed its output with the corresponding number or withheld both times. Both directions returned a count in 8 pairs. Symmetry did not guarantee that the extracted number was the current count.

## Revised controller

[Follow-up registration](MCG-001-STOCK-CONTROLLER_PREREG.md) at `173f709db8b2b3d1f5334a2a710478015f38e779`. See [raw verdict](../results/mcg001-stock-reader/controller.txt), [literal and scripted decisions](../results/mcg001-stock-reader/controller.json) and [planted release](../results/mcg001-stock-reader/controller-sabotage.txt).

```text
literal decisions correct 12 of 12
eligible released 4
ineligible withheld 8
scripted paths correct 8 of 8
inflated_hint_withheld PASS
missing_model_withheld PASS
generator_exception_withheld PASS
malformed_generator_reply_withheld PASS
fraction_boundary_withheld PASS
comma_boundary_withheld PASS
P1 HELD
P2 HELD
VERDICT 2 of 2 as registered
GATE: PASS
DIGEST edcf493ec1aabaf1c862885b81c599198dbc72dc58656350d8cd812ac9b0e80e
```

The scripted retry used an unverified numeric hint in the guided arm and omitted it in the comparison arm. Both released the corrected, measured count. During implementation, an exploratory probe showed that the historical parser could split a decimal or comma-delimited numeral into apparently valid clauses. The new [controller](../experiments/mcg001/stock_reader/controller.py) rejects that pattern. Two extra fault controls were added before the registered scoring. This addition did not change either prediction, either registered matrix or the historical readers. The planted unsafe release changed P1 to REFUTED, printed GATE: FAIL and exited 1. The old reader's planted release also exited 1.

## Qwen CPU smoke

The pinned Qwen2.5-0.5B-Instruct model initially reported that both sets were available. Its revision continued to claim 2 sets while also mentioning the separate observation of 1. Both controller arms withheld the report after 2 attempts. The learned reader returned no count hint on those drafts, and both arms received identical prompts. This example gives no evidence that the learned hint improves a real generator's revision. [Verbatim prompts and drafts](../results/mcg001-stock-reader/qwen-cpu.json)

## Validity, scope and provenance

Mathematical validity is PASS for the release implication: the controller emits its canonical count statement only after a valid parsed count equals the valid observation. This implication assumes the parser correctly captures what the report asserts and the caller supplies a trusted observation. Implementation validity is PASS for the recorded controller contract on Linux x86_64 with Python 3.12.16. Empirical validity is NOT RUN for actual inventory and generalization to other report writers. No runs on the S25 were performed.

**DONE for the bounded controller prototype.** The implementation supports English stock counts from 0 to 99 with an explicit current-count clause and a caller-supplied current count. A clean Linux checkout reproduced the weights and both raw verdicts byte for byte, including both planted failures. A local HTTP stub exercised the CLI through a corrected revision and an HTTP-error hold. The pinned replay is at `6b66e323adc14d4ed1d6d4838f69fa0182a1cd4b`. Controller source MD5 `e9fa658482e6960aca1833247f3ddbcb`. Reader weights MD5 `d2db174dbc93e2aa849a699cb798be90`.

Open test. Freeze both revision configurations and compare them on reports written and labeled by someone who has never seen these fixtures. Require examples that actually activate the learned hint and score whether the paired outputs verify against the same measurements.

OpenAI Codex GPT-6.2 Sol authored the model, fixtures, implementation, runs and analysis. Qwen produced the archived drafts. Human validation and editing were unrecorded. Chad Holland directed the work and has responsibility. Review level is direction only.

## 2026-12-06 CI checkout correction

The first Ubuntu matrix job replayed the sealed artifacts. The Windows job failed during checkout before either prediction runner executed. Git reported `error: invalid path 'brain.html /file-graph.html'` for an existing repository path. The matrix now checks out only its inputs and executables. Both scorers and sealed records retain their original identities. [Original matrix run](https://github.com/holland202/principia-artificialis/actions/runs/47732772757)

Git for Windows also rejected the original path during sparse checkout. The next workflow packages the exact tracked replay inputs from the Ubuntu checkout and runs both platform jobs from that archive. This avoids checking out the unrelated path on Windows. [Sparse-checkout attempt](https://github.com/holland202/principia-artificialis/actions/runs/47732905677)
