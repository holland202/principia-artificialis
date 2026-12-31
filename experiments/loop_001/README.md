# LOOP-001 · What happens to confidence on repeated mistakes?

**Exploratory proposal · study on hold · no test questions scored.** The two shuffle controls in v1 can reject a correct scorer. The [review](LOOP-001-REVIEW.md) gives counterexamples and asks for checks with known outcomes. The owner reported that the CPU probe compiled in Termux. Model loading, tokenization, repeatability, speed and the main result all remain open.

When Dory chooses a wrong letter at both one loop and four loops, does the probability it assigns to its chosen letter go down? Compare the same questions at both depths. If a model switches from one wrong letter to another, it still qualifies. Track those switches separately. The proposed measurement conditions on A through D. Log the total probability on those four letters too.

## Files

- [Original plan](input/LOOP-001-PLAN.md) and [original browser setup](input/TERMUX-STEPS.md) preserve the initial proposal. Read the review before using either. The source is the [fork cited in the model instructions](https://github.com/shan18/llama.cpp/tree/98738892f86939ae07284cf42bee617f5e3fa748). A browser reply alone cannot supply all four scores.
- [CPU probe](LOOP-001-Termux.sh) reads raw option scores before sampling. It only accepts four setup actions and embeds a single arithmetic question. No MMLU runner or upload command is present.
- [Build record](BUILD.md) contains the selected compiler output and the limits of the evidence. [Host test output](dev/RESULTS.txt) is entirely synthetic. [File digests](MANIFEST.sha256) cover this directory except the manifest.
- The separate [LOOP-FLIPS-001 proposal](https://github.com/holland202/principia-artificialis/pull/295) concerns answers that change from right to wrong. Neither project supplies confirmation for the other.

## Reproduce the development checks

From this directory, with Python 3.12, a C++17 compiler and the [pinned source](https://github.com/shan18/llama.cpp/tree/98738892f86939ae07284cf42bee617f5e3fa748) available locally, run these separately. Set `LLAMA_SRC` to the path to that source checkout first.

```bash
sha256sum -c MANIFEST.sha256
bash -n LOOP-001-Termux.sh
python3 dev/test_probe.py "$LLAMA_SRC"
python3 dev/counterexamples.py
```

The C++ test compiles the embedded probe against those headers and links a fake backend. It cannot establish phone or model behavior. The example shuffle seed was chosen deliberately on synthetic data. The example demonstrates a possible failure and provides no estimate of its prevalence.

## On the phone

Inspect the script before use. Keep the private working copy in Termux home. Compare its MD5 transfer check and SHA-256 with [the build record](BUILD.md). Keep the same script path after the build. Use one action at a time. Stop on any error and preserve the original output.

| Action | Effect |
|---|---|
| `bash "$HOME/LOOP-001-Termux.sh" check` | Local inventory only |
| `bash "$HOME/LOOP-001-Termux.sh" build` | Fetch the pinned fork and build a CPU probe |
| `bash "$HOME/LOOP-001-Termux.sh" weights` | Verify the existing checkpoint or download 4.64 GB from NVIDIA and verify it |
| `bash "$HOME/LOOP-001-Termux.sh" smoke` | Use a built-in question at each loop setting three times. A valid log still needs review |

The proposed measurement dataset belongs in a separate release. [Claude’s handoff](../../docs/handoffs/2027-01-01_LOOP-001_CLAUDE.md) maps the materials for the next review. Keep device logs, build artifacts, absolute paths and identifiers in the operator’s private local workspace. Keep checkpoints at their upstream source. No study data are included here.

## Before a study

Request independent review, agree on the endpoint and statistical decision, resolve the controls, freeze a scorer with adverse tests, and obtain explicit approval for a specific registration. Follow the [method](../../METHOD.md), [workflow](../../WORKFLOW.md) and [controls](../../CONTROLS.md) in effect at that time. Record any exploration used in a later claim in the research log. No approval or registration is implied by this directory.

Claude (Anthropic Opus 5.6) prepared the original proposal under Chad Holland’s direction. ChatGPT (OpenAI GPT-6) prepared the review, probe, host tests and this record. Chad Holland ran the build and supplied its output. Human research review level is direction only. Independent validation and human editorial review remain pending. Chad Holland retains responsibility for approval and release.
