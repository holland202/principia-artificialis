# SWARM-002 · The simpler combination won

**Exploratory self-test, not validation.** One author designed, implemented and checked these synthetic walkers. Two of three predictions held, but the proposed switch lost the main comparison. No registration error or change to the thresholds, seeds or arms is known. No independent review, human inspection of the named maps, deployment or field observation. The freeze is a design record for an exploratory draft, not official PA study approval. No full-repository test suite, external lint, CI expansion, full mutation audit or promotion is claimed.

[Design freeze](SWARM-002_PREREG.md) db8648dea70ac3fdb03784dc21de20eb5b806d37 · [Raw panel](../results/swarm_002/raw.csv) · [Runner](../experiments/swarm_002/run.py)

## Observation, 2026-12-26

First execution 920ee6b7a7838e4e6712c44c8fceebb0ed2bf5f3, pin 38463498041c3cc6333fe819321a827abaf03f24. The [stdout](../results/swarm_002/output.txt), [sabotage log](../results/swarm_002/sabotage.txt) and example raw rows from both layouts were opened before interpretation.

```text
controls OK: switch boundary, zero scent, wrap, expiry, shared pickup; 18 pilot matches
layout policy targets/20480 found% mean_cells mean_found40 active changed
uniform: 256 distinct target sets / 256
uniform personal 9738 47.5488 750.258 10.805 0 0
uniform avoid 10688 52.1875 837.453 13.320 0 0
uniform follow 8081 39.4580 614.215 6.891 0 0
uniform combine 10126 49.4434 786.840 11.824 0 0
uniform switch 10564 51.5820 820.465 12.887 39630 12074
uniform switch vs avoid wins/ties/losses 110/18/128
uniform switch vs combine wins/ties/losses 147/15/94
clustered: 256 distinct target sets / 256
clustered personal 9709 47.4072 750.258 11.055 0 0
clustered avoid 10470 51.1230 837.453 13.824 0 0
clustered follow 11780 57.5195 627.859 10.418 0 0
clustered combine 14053 68.6182 784.684 16.516 0 0
clustered switch 12379 60.4443 804.555 15.363 57587 20827
clustered switch vs avoid wins/ties/losses 176/6/74
clustered switch vs combine wins/ties/losses 71/13/172
pooled switch 22943/40960; best fixed combine 24179/40960
P1 HELD: +1909 targets (+9.3213 pp), required >= +410
P2 HELD: -124 targets (-0.6055 pp), required >= -204
P3 REFUTED: -1236 targets (-3.0176 pp), required >= +205
VERDICT 2 of 3 as registered
DIGEST eae55552093b7151bdb52d5d6702aee698aa7d2dd8f676aebd921ca481a948bf
```

| Prediction | Switch minus comparator | Result |
|---|---:|---|
| P1 · ≥2 points over avoidance, clustered | +9.3213 | HELD |
| P2 · lose ≤1 point to avoidance, uniform | −0.6055 | HELD (a loss, not an improvement) |
| P3 · ≥0.5 point over best fixed, pooled | −3.0176 | REFUTED |

2 of 3 as registered. Combine used the same rules as Switch but ranked the surviving neighbors by scent on **every** move. Switch gained 438 targets over Combine on scattered maps but gave up 1,674 on clustered maps. Waiting for the second find might discard useful early information; this experiment does not isolate that explanation. Switch was active 97,217 times, but only 32,901 decisions differed from avoidance at the same state and draw. Those are local counterfactuals, not a whole alternative trajectory.

## Checks and limits

- Mathematical: PASS for the integer totals and the inclusive cutoffs only. These are finite sums; different mixes of maps can reverse a ranking.
- Implementation: PASS for the stated self-tests. A second run returned exit 0 with identical CSV and stdout. One post-run, self-authored [check](../experiments/swarm_002/test_panel.py) directly recomputed all 38,400 choices, including active/changed flags, on the preselected six maps (2000–2002, both layouts, all five policies) without using the incremental scent field for the expected value. [Check log](../results/swarm_002/checks.txt). Sabotage forced Switch off and exited 1: `UNVERIFIED: switch probe: nearby=2 expected=(1, True, True) got=(0, False, False)`.
- Empirical: NOT RUN. Free simultaneous marks, one torus and two generator classes are stand-ins. The switch reacts to local history, not trained intelligence. C-SYNTH human review of the six samples remains open. The next proposal is a test of imperfect distributed memory; no method or architecture change follows from this result.

## Replay from root (Linux x86_64, CPython 3.12.16; no dependencies)

```sh
d=$(mktemp -d)
python -B experiments/swarm_002/run.py --out "$d/raw.csv" >"$d/output.txt"
cmp "$d/raw.csv" results/swarm_002/raw.csv
cmp "$d/output.txt" results/swarm_002/output.txt
python -B experiments/swarm_002/test_panel.py -v
python -B experiments/swarm_002/run.py --sabotage  # expected exit 1
```

ChatGPT (OpenAI, GPT-6.2-based; exact runtime build unavailable) wrote and ran the work, with prior pilot results known. Human review: direction only, no validation or editing claimed. Owner retains responsibility for any adoption.
