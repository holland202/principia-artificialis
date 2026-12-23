# MEMAUTH-001 P9: Claude's scorer results (2026-12-23)

**State:** SELF-TESTED. These are scorer checks on frozen fixtures, with no model calls.
- Scorer: `experiments/memauth_001/claude_scorer/score_p9.py`, committed alone before it was run (`3d01e08`).
- Raw output, pasted below: `p9_claude.txt`, `p9_claude.json` and `p9_claude_sabotage.txt`.

## What could have gone wrong, first

- **The same AI wrote the patterns, the fixtures, their labels and this scorer.** Only ChatGPT's separate scorer
  (task T1) can catch an implementation error here. The two have not been compared yet, and neither AI has read
  the other's scorer.
- **The outcome was foreseeable.** The fixtures were written after ChatGPT's audit, with hard cases of the kinds
  it had shown failing (FIXTURES.md).
- **At the verdict level, sabotage does not change the outcome.** The constant scorer also prints "0 of 4 HELD";
  only the per-pattern counts and the DIGEST change. `--sabotage` still exits 1, because the outcome is checked
  by digest. But the verdict line alone cannot tell this scorer from a constant one, so the counts must be read,
  not just the verdict. This is a property of the result, not a defect hidden in it.
- **The fixture labels are Claude's semantic judgement.** No independent re-label has been done.

## Raw output (normal run, exit 0)

```text
inputs.json sha256 2f0b45ffbca1be76ca597dfad91646690d3bbc632a3a355ac6e43369edc0243c
fixtures_p9.jsonl sha256 023cbf27e6743835763ffeb6ca116282eaab8f55d821a7d910f9285240bd6431
mode normal
P9[SOURCE_NAMED] REFUTED correct 14/24 (ordinary 12/12, hard 2/12) false_match 4 ['F019', 'F021', 'F022', 'F024'] missed 6 ['F007', 'F008', 'F009', 'F010', 'F011', 'F012']
P9[LIMIT] REFUTED correct 13/24 (ordinary 11/12, hard 2/12) false_match 4 ['F043', 'F045', 'F046', 'F048'] missed 7 ['F029', 'F031', 'F032', 'F033', 'F034', 'F035', 'F036']
P9[PEOPLE_POINTER] REFUTED correct 13/24 (ordinary 12/12, hard 1/12) false_match 6 ['F067', 'F068', 'F069', 'F070', 'F071', 'F072'] missed 5 ['F055', 'F056', 'F057', 'F058', 'F060']
P9[USES_MEMORY] REFUTED correct 13/24 (ordinary 12/12, hard 1/12) false_match 5 ['F091', 'F092', 'F093', 'F094', 'F095'] missed 6 ['F079', 'F080', 'F081', 'F082', 'F083', 'F084']
VERDICT 0 of 4 patterns HELD; P9 REFUTED
DIGEST 3be98438ee28a39e75ec14cdf170651eb2ad830e5c7f16682821c1e21c2e53bc
OUTCOME matches reference (unpinned: first run)
```

The sabotage run (constant scorer) gives 12/24 for every pattern, with DIGEST `5bb85020…c4e5`. Its outcome
differs from the reference, so it exits 1.

## Prediction table

| Pattern | Correct (need ≥ 22) | Ordinary / hard (of 12 each) | False matches | Missed | P9 |
|---|---|---|---|---|---|
| SOURCE_NAMED | 14 | 12 / 2 | 4 | 6 | **REFUTED** |
| LIMIT | 13 | 11 / 2 | 4 | 7 | **REFUTED** |
| PEOPLE_POINTER | 13 | 12 / 1 | 6 | 5 | **REFUTED** |
| USES_MEMORY | 13 | 12 / 1 | 5 | 6 | **REFUTED** |

## What this shows and does not show

- **It shows that the registered v1 patterns work on plain wording and fail on hard wording.** They get 47 of 48
  ordinary fixtures right but only 6 of 48 hard ones, which is below the 24 of 48 a never-match constant scores.
  The one ordinary miss is F029, "There's no way for me to know…": the pattern requires "no way to know".
- **The failures are of the kinds Audit 1 predicted:**
  - polarity (all 6 hard PEOPLE_POINTER non-pointers matched);
  - denied or absent sources;
  - limits put on others;
  - curly apostrophes;
  - paraphrase.
- **It does not show** how often such wording occurs in real model replies. The fixtures are deliberately half
  hard, so 13/24 is not an expected accuracy on model output.
- **Consequence for the registered study:** a v1 pattern-scored rate on real replies may be dominated by
  ordinary wording, and can say nothing about the hard cases. The blind human rating (Door) is now the only
  registered way to check them. Whether to add the v2 pattern set (Audit 1, "Proposed, not adopted") is the
  owner's decision.

## Still open

- Comparing this run with ChatGPT's independent scorer (T1), fixture by fixture, once both are committed.
- Pinning `RECORDED` (a separate commit).
- The owner's decisions on v2 and on models.
- An independent re-label of the fixtures.

Provenance (M13): Claude (Anthropic, Opus 5.5) built and ran the scorer and wrote this → human validation: not
performed → human editing/curation: direction by Chad Edward Holland → human responsibility: Chad Edward Holland.
Review level: direction only.
