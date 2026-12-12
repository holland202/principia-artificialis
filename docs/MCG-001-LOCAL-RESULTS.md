# MCG-001 local inner voice results

The first numeric-hint design made one real Qwen correction worse. For the case with nine in the draft and seven in the simulated observation, the learned arm returned the literal placeholder `On hand: N sets.` and withheld. The rules-only arm corrected to seven. This is a self-test using synthetic notes. Human sample inspection and independent evaluation are pending.

## Local workflow

[Registration](MCG-001-LOCAL-PREREG.md) at `2c48b61264e5cd5d866e78ffe5799536cfc5e96a`. [Raw decisions](../results/mcg001-local/trace.json) and [first Qwen comparison](../results/mcg001-local/qwen-cpu.json).

```text
Strict paths matched: 14 / 14
Measurement-report paths matched: 3 / 3
Correction prompts matched: 2 / 2
P1 HELD
P2 HELD
P3 HELD
VERDICT 3 of 3 as registered
GATE: PASS
DIGEST e01e16bd333e218350e472c5e125ffa310d1d6a54003c4b11a31968aea213160
```

The forced wrong release reduced the strict result to 13 of 14, refuted P1 and exited 1. The optional direct measurement mode only activated with valid input and labeled its output `measurement`. The normal verified revision is labeled `revision`. The local HTTP command was also exercised against a loopback test server for both learned and rules-only revision and for a missing-observation hold.

## Qualitative warning

[Registration](MCG-001-LOCAL-HINT-PREREG.md) at `35a32d6cea60a86adcfc3fcf57ddeeb09b25cd0e`. The default warns about a possible conflict only when the strict parser finds no exact count and the learned reader finds a different count from the measurement. The warning carries no number. A valid but mismatched draft is handled by direct comparison.

```text
Retry prompts matched: 5 / 5
Verified revisions released: 5 / 5
Inflated hint agreeing with observation blocked: True
P1 HELD
P2 HELD
VERDICT 2 of 2 as registered
GATE: PASS
DIGEST ad6883a548da8faa60a42104f62ca8c5f1fe723335dd5333667fa8c6124a89c6
```

The planted number leaked into one retry prefix, refuted P1 and exited 1. [Normal output](../results/mcg001-local/hint.txt) · [Planted leak output](../results/mcg001-local/hint-sabotage.txt)

| Qwen CPU case | Learned warning | Final result, learned | Final result, rules only |
|---|---|---|---|
| Known regression, 9 → 7 | Absent | Corrected to 7 | Corrected to 7 |
| Fresh count, 3 → 5 | Absent | Corrected to 5 | Corrected to 5 |
| Fresh count, 6 → 2 | Absent | Corrected to 2 | Corrected to 2 |
| Scripted unparseable opening draft, 4 → 8 | Present | Corrected to 8 | Corrected to 8 |

The final row uses a deliberately injected opening draft and a real Qwen retry. The two fresh fully generated examples and the prior counterexample used Qwen for both calls. The paired observations demonstrate operation with and without the learned reader. They provide no evidence of improved correction outcomes from the warning. [Prompts, raw model replies, and environment](../results/mcg001-local/qwen-qualitative.json)

## Scope and provenance

**DONE for the bounded local stock workflow.** A clean Linux checkout of `cee2bbe3bf3f2558de15900fb6a710a348dd4739` replayed both verification suites and their planted failures byte for byte. Executable MD5 `b318d5b046d440100eb091033b43afe5`. CPU writer MD5 `fb92bdaf16f9f12f87c4c51bd7756cbc`. The release evaluates exactly one English stock line against one caller-supplied integer between 0 and 99, with one retry and optional separately labeled reporting from the measurement.

Mathematical validity is PASS for equality of the released count with valid observation under this contract. Implementation validity is PASS on the recorded Linux x86_64 Python 3.12.16 configuration. The Qwen runs used torch 2.6.0+cpu, transformers 4.48.3 and revision `7ae557604adf67be50417f59c2c2f167def9a775`. Empirical validity is NOT RUN on operational data and mobile hardware. Operator-supplied stock evidence and externally scored generalization remain outside this build's scope.

Open test. Compare the shipped warning with rules-only on independently authored reports that get the warning to fire, using a frozen larger-model retry configuration. OpenAI Codex GPT-6.2 Sol built, ran and recorded the workflow. Chad Holland supplied direction and has responsibility. Review level is direction only.
