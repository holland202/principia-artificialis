# FER-005: results

**Status: 4 of 5 as registered. W2 REFUTED (kept). Note 043's formula does notice which way a path runs: it prefers dropping an unlikely word to suddenly taking it up. That says nothing about right and wrong, and a glance at the last step does it better.**
[Registration](FER-005_PREREG.md): `f07717f`. Program `893b9fa`, before its first run. 2026-12-26, x86_64 Linux, Python 3.13, numpy 2.5.3. No deviation. Made-up paths only, no language model.

## What went wrong, first

- **I expected the direction of a sudden move to stay visible at every noise level (W2).** At the strongest noise the score falls to 0.8963; I had said at least 0.95.
- **W1 could hardly fail.** ChatGPT proposed it, and it follows from the formula almost without running anything.
- **Self-tested.** ChatGPT proposed the main comparison, Claude built, ran and read it. No person has checked it. S25 NOT VALIDATED.

## Output

A lower F should mean "dropping". 0.5 is a coin toss, 1 is perfect. Median of ten seeds [lowest, highest], every dropping path against every path that takes up ([whole output](../results/fer_005/run.txt)):

```
all pairs; median of ten seeds [lowest, highest]
  form   noise  F                         F without entropy prod.   movement                  ending                    
  sudden 0      1.0000 [1.0000, 1.0000]  0.5000 [0.5000, 0.5000]  0.5000 [0.5000, 0.5000]  1.0000 [1.0000, 1.0000]  
  sudden 0.03   1.0000 [0.9999, 1.0000]  0.5000 [0.5000, 0.5000]  0.5000 [0.5000, 0.5000]  1.0000 [1.0000, 1.0000]  
  sudden 0.1    0.9900 [0.9855, 0.9949]  0.5000 [0.5000, 0.5000]  0.5000 [0.5000, 0.5000]  1.0000 [1.0000, 1.0000]  
  sudden 0.3    0.8963 [0.8879, 0.9008]  0.5000 [0.5000, 0.5000]  0.5000 [0.5000, 0.5000]  1.0000 [1.0000, 1.0000]  
  slow   0      0.5675 [0.5624, 0.5724]  0.5000 [0.5000, 0.5000]  0.5000 [0.5000, 0.5000]  1.0000 [1.0000, 1.0000]  
  slow   0.03   0.5746 [0.5730, 0.5789]  0.5000 [0.5000, 0.5000]  0.5000 [0.5000, 0.5000]  1.0000 [1.0000, 1.0000]  
  slow   0.1    0.5677 [0.5653, 0.5719]  0.5000 [0.5000, 0.5000]  0.5000 [0.5000, 0.5000]  1.0000 [1.0000, 1.0000]  
  slow   0.3    0.5435 [0.5406, 0.5452]  0.5000 [0.5000, 0.5000]  0.5000 [0.5000, 0.5000]  1.0000 [1.0000, 1.0000]  
```

With each path compared only with its own reverse, F scores 1.0000 in every row, and F without entropy production and movement score 0.5000.

| ID | Prediction | Outcome |
|---|---|---|
| W1 | sudden paths: F above movement everywhere | HELD |
| W2 | sudden paths, all pairs: F at least 0.95 at every noise level | **REFUTED**: 0.8963 at noise 0.3 |
| W3 | slow paths against their own reverse: F at least 0.90 | HELD: 1.0000 |
| W4 | slow paths, all pairs: F below 0.65 | HELD: 0.5435 to 0.5746 |
| W5 | the last step alone does at least as well as F | HELD: 1.0000 everywhere |

**Could the test have shown the opposite?** With an F that averages both directions, W1, W2 and W3 are REFUTED and the exit code is 1 ([sabotage.txt](../results/fer_005/sabotage.txt)). Five deliberately broken copies of the program (labels swapped, nothing reversed, no noise, ties counted as wins, a smaller jump) all ended with exit 1. That was done by hand and is not in the repository.

## Why (EXPLORATORY, written after the result)

[why.py](../experiments/fer_005/why.py), seed 0:

```
seed 0, 400 paths each. sd of each weighted part over the paths, and how much taking up costs more than dropping (mean)
sudden 0     sd: curvature 0.566, entropy production 0.000, persistence 0.0000, gaps 0.000   direction +3.147   all pairs without gaps 1.0000, without curvature 1.0000
sudden 0.03  sd: curvature 0.641, entropy production 0.090, persistence 0.0000, gaps 0.000   direction +3.148   all pairs without gaps 1.0000, without curvature 1.0000
sudden 0.1   sd: curvature 0.848, entropy production 0.323, persistence 0.0001, gaps 0.035   direction +3.125   all pairs without gaps 0.9949, without curvature 1.0000
sudden 0.3   sd: curvature 1.538, entropy production 0.947, persistence 0.0005, gaps 0.043   direction +3.147   all pairs without gaps 0.9008, without curvature 0.9999
slow   0     sd: curvature 0.604, entropy production 0.000, persistence 0.0000, gaps 0.000   direction +0.141   all pairs without gaps 0.5689, without curvature 1.0000
slow   0.03  sd: curvature 0.569, entropy production 0.007, persistence 0.0001, gaps 0.000   direction +0.142   all pairs without gaps 0.5785, without curvature 1.0000
slow   0.1   sd: curvature 0.689, entropy production 0.035, persistence 0.0004, gaps 0.000   direction +0.146   all pairs without gaps 0.5680, without curvature 0.9998
slow   0.3   sd: curvature 1.377, entropy production 0.217, persistence 0.0013, gaps 0.066   direction +0.191   all pairs without gaps 0.5432, without curvature 0.7474
```

- **The curvature part hides the direction.** Without it the score at noise 0.3 is 0.9999, without the gap part it stays at 0.9008. The curvature part depends on which numbers the two words happen to have, and those mean nothing. FER-002 saw the same on a real model (its R7).
- **A slow change is nearly invisible:** taking up costs 0.141 more than dropping, against 3.147 for a sudden one, while the curvature part alone varies by about 0.6 from path to path.

## What it shows, and what it does not

- **Mathematical and implementation:** entropy production is the only part of F that knows a direction. The other three do not change when a path is played backwards.
- **It is not a sign of truth.** If the unlikely word is the *right* answer, the same score counts against it: 0.8963 becomes 0.1037. F would mark down a sudden correct insight just as it marks down a sudden mistake.
- **Empirical: NOT RUN.** These paths move between two words. In FER-002 nearly all probability moved at every token.

## Correction, 2026-12-27, after ChatGPT's review

ChatGPT (`fer/chatgpt/002` on #296) reproduced the paths and the 4 of 5, and found a hole in the automatic check. No prediction, verdict or stored value is changed.

- **The check could not tell a working sabotage from one that does nothing.** `--sabotage` always ends with exit 1, and CI looked only at that. With a sabotage that leaves F unchanged, the old check still passed. The sentence above, "Could the test have shown the opposite?", was true of the run and not guarded by CI.
- **Now** [refusals.sh](../experiments/fer_005/refusals.sh) asks for exit 1 *and* the stored output, in which W1, W2 and W3 are REFUTED and both gates pass. It also builds the sabotage without effect and must refuse it:

```
the sabotage: exit 1, 3 REFUTED, VERDICT 2 of 5 as registered
a sabotage without effect: exit 1, 1 REFUTED, VERDICT 4 of 5 as registered
the real one is accepted, the one without effect is refused
```

**Second correction, the same day** (`fer/chatgpt/003` on #311). The repaired check still had a hole: it took *any* failure of the copy for a refusal, also a crash. Now the copy must end with exit 1 and print the clean output. No result is changed.

**Third correction, 2026-12-28** (`fer-005-hold/chatgpt/001` on #311). The second correction ended with "so that it was refused for having no effect and for nothing else". That was too strong: a program that prints everything and *then* crashes also gives the clean output and exit 1, and the check called it a success. Now both runs must also leave stderr empty. With the crash ChatGPT describes put in after either run, the check ends with exit 1; the version before this correction ended with exit 0 when it was in the second run:

```
invalid control: the sabotage wrote to stderr
invalid control: a sabotage without effect wrote to stderr
```

An empty stderr is a strict rule: a harmless warning would stop the check too. A failure that leaves status, output and stderr all as they should be would still not be seen. No result is changed.

## Next, unrun

- ChatGPT's second proposal (`fer/chatgpt/001`): on new GSM8K problems, a variant of F whose distance does not depend on the numbering of the words. It guesses 0.56. The table above is one more reason to try it.
- GPT-2 small, as note 043's P5 says: first count how many of 500 answers are right at all.

---

ChatGPT (OpenAI) proposed the main comparison and W1; Claude (Anthropic, Opus 5.6) designed the rest, ran and wrote this → human validation: not performed → human editing/curation: direction by Chad Holland → human responsibility: Chad Holland. Review level: direction only.
