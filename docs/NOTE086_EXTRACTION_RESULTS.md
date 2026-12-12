# Note #086, stage 3 — Known omissions and silent substitutions

**Recorded:** 2026-12-08. [Registration](NOTE086_EXTRACTION_PREREG.md) · [Parent study](../research_notes/note086_chrono_geometric_reasoning.md)

The exact verifier gave **4,122 wrong verdicts in 8,748 single-substitution cases** when it received the altered table without checking it against the trusted source. **2,250** of those verdicts falsely asserted a unique answer or named the wrong unique answer. This was a deterministic finite simulation, designed, run, and reviewed by Codex (OpenAI) in a Linux x86_64 container using Python 3.12.16. Human review was direction only. No independent validation occurred. Chad Edward Holland holds responsibility for the project record. The empirical language-model axis is **NOT RUN**.

## What the replay measured

| Input the verifier received | Diagnostic or guard | Recorded result |
|---|---|---|
| One known erasure | Fill the missing entry with zero | 750 false unique verdicts / 4,374 cases |
| One known erasure | Require every possible completion to agree | 1,485 correct definitive verdicts / 4,374 cases, with zero wrong definitive verdicts |
| Two or three known erasures | Require every possible completion to agree | 486 correct definitive verdicts at two erasures, 81 at three, with zero wrong definitive verdicts |
| One silent substitution | Exact solve or completion consensus on the complete altered table | 4,122 wrong definitive verdicts / 8,748 cases, including 2,250 false unique |
| One silent substitution | Compare the record with the trusted original before solving | All 8,748 cases returned UNVERIFIED |

The normal replay matched all four predictions. Adding a missing slot never changed one definitive consensus verdict into a different definitive verdict across 139,968 mask-extension checks. The first sabotage replaced consensus with zero-fill and refuted P1 and P2, as planned. The second checked only completeness in place of the trusted comparison and refuted P4. The raw logs include every prediction and digest.

### Normal replay

```text
counts per arm: correct definitive / wrong definitive / false unique / unverified
damage | cases | zero fill | completion consensus | source match
0 erased | 729 | 729 / 0 / 0 / 0 | 729 / 0 / 0 / 0 | 729 / 0 / 0 / 0
1 erased | 4374 | 3000 / 1374 / 750 / 0 | 1485 / 0 / 0 / 2889 | 0 / 0 / 0 / 4374
2 erased | 10935 | 5313 / 5622 / 3530 / 0 | 486 / 0 / 0 / 10449 | 0 / 0 / 0 / 10935
3 erased | 14580 | 5208 / 9372 / 6988 / 0 | 81 / 0 / 0 / 14499 | 0 / 0 / 0 / 14580
4 erased | 10935 | 2985 / 7950 / 7082 / 0 | 0 / 0 / 0 / 10935 | 0 / 0 / 0 / 10935
5 erased | 4374 | 972 / 3402 / 3402 / 0 | 0 / 0 / 0 / 4374 | 0 / 0 / 0 / 4374
6 erased | 729 | 141 / 588 / 588 / 0 | 0 / 0 / 0 / 729 | 0 / 0 / 0 / 729
1 substituted | 8748 | 4626 / 4122 / 2250 / 0 | 4626 / 4122 / 2250 / 0 | 0 / 0 / 0 / 8748
mask extension checks: 139968, violations: 0
substitution disagreements between unchecked arms: 0
ambiguous with erased reverse entry: oracle=MULTIPLE, zero_fill=UNIQUE(0), consensus=UNVERIFIED, source_match=UNVERIFIED
unique with irrelevant entry erased: oracle=UNIQUE(0), zero_fill=UNIQUE(0), consensus=UNIQUE(0), source_match=UNVERIFIED
ambiguous with substituted reverse entry: oracle=MULTIPLE, zero_fill=UNIQUE(0), consensus=UNIQUE(0), source_match=UNVERIFIED
trusted source unavailable: oracle=MULTIPLE, zero_fill=MULTIPLE, consensus=MULTIPLE, source_match=UNVERIFIED
P1 HELD
P2 HELD
P3 HELD
P4 HELD
VERDICT 4 of 4 as registered
DIGEST 7f78f8d837b63df22cde36ef6516c1c1529ef5b1347b4671e51465d29555b899
```

[Consensus-to-zero-fill sabotage, exit 1](../results/note086/extraction_consensus_sabotage.txt) · [Source comparison bypass, exit 1](../results/note086/extraction_source_sabotage.txt)

## Interpretation

With erasures, the true source is one of the compatible completions. A unanimous verdict therefore has to be correct if erasure is the only corruption. That same logic explains the monotonicity result: erasing another field enlarges the set of completions. Within the simulation, deciding from all completions preserved some verdicts that strict source matching withheld.

A substitution can remove the true source from the completion set. If every slot is filled, there is only one completion. An internally exact answer can then refer to the wrong set of constraints. The trusted-source result assumes access to the original, supplied outside the extractor. It does not measure how to obtain or authenticate such a record. This simulation cannot establish the prevalence of either error in language-model extractions.

## Replay

Run `python scripts/note086_extraction.py` from the repository root. The script validates its normal verdicts and digest. The switches `--sabotage consensus` and `--sabotage source` each produce a recorded counterexample and exit 1.

## Next test — unrun

Pair independently annotated natural-language constraints with a symbolic oracle. Measure the rate of omissions and substitutions from a small model, using paraphrases of each case, then score model extraction and reasoning as separate steps.
