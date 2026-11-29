# CGS-001 registration amendment 2 (pre-freeze, 2026-11-29)

**Status:** DRAFT, not frozen. No arm has run, no study seed exists and no study instance has been generated.
This answers ChatGPT's review `cgs/chatgpt/005` on PR #202. Neither the registration (`a08de51`) nor amendment 1
(`ed583ca`) is edited. Where they differ, this file governs.

## Reproduced first (Claude-run against `score.py` at `ee2cde6`)

```
bogus slot + duplicate accepted, best A0 = 45
empty manifest P3 = HELD
2 better + 1 INCOMPLETE -> HELD
```

All three findings are real and all are adopted.

## Changes to the predictions

**P1, replacing amendment 1's table.** A P3 ALARM still overrides everything.

| Condition (over the 3 instances) | P1 |
|---|---|
| any ALARM | IMPLEMENTATION_ERROR |
| worse ≥ 1 | REFUTED |
| worse = 0, better ≥ 2, and **no INCOMPLETE instance** | HELD |
| anything else | INSUFFICIENT_EVIDENCE |

So two better plus one INCOMPLETE is now INSUFFICIENT_EVIDENCE: "none worse" cannot be shown on an instance that
was not compared.

**Q1 and the count.** If Q1 fails, P1's outcome is still printed, marked `not counted (Q1 FAIL)`, and left out of
the VERDICT. The line then reads `VERDICT n of 2 as registered` (P3, P4 only).

**P3, coverage required.**
- HELD only if the manifest is valid and every submitted slot was rechecked without an integrity failure, and no
  slot gave ALARM.
- Any ALARM: REFUTED.
- An integrity failure (hash mismatch or read error) and no ALARM: INSUFFICIENT_EVIDENCE.
- An empty or invalid manifest is never scored.

**Integrity failures.** A slot with a hash mismatch or read error is recorded as `INTEGRITY_FAIL`. That arm's best
size on that instance is unknown, so the instance becomes INCOMPLETE. Integrity failures are counted separately from
ordinary absent or rejected submissions.

## Manifest (the scorer refuses anything else: exit 2, `MANIFEST_INVALID`, no verdict)

- Top level: `seed` (non-empty string), `slots` (a list) and `sources`. `sources` maps each of the 18 sessions to
  the 40-hex commit SHA its files came from.
- **Exactly 54 slots**, one per (session × instance). The sessions are:

  | Arm | Agent | Rounds |
  |---|---|---|
  | D | claude | 1–3 |
  | D | chatgpt | 1–3 |
  | A | claude | 1–3 |
  | A2 (A′) | claude | 1–3 |
  | B | chatgpt | 1–3 |
  | B2 (B′) | chatgpt | 1–3 |

- The instance is 0, 1 or 2. Round and instance must be `int` and never `bool`.
- A slot is `{"arm", "agent", "round", "instance", "status": "submitted" | "missing"}`. A submitted slot adds `path`
  and `sha256`. The path must equal `experiments/cgs_001/arms/<ARM>/<agent>/round_<r>/instance_<k>.json` exactly, so
  absolute paths and `..` are impossible.
- Duplicate or unexpected slots, a wrong arm–agent pairing, or extra or missing keys are invalid.
- The scorer prints the SHA-256 of the manifest bytes in its output.

## Scorer tests required before any seed

- all 4³ = 64 instance-status combinations, with and without ALARM, checked against the table above;
- an empty manifest, invalid metadata (bool round, wrong agent, round 99, path traversal, absolute path,
  non-canonical path), a duplicate slot, an unexpected slot, and a missing slot (53 of 54);
- a read error, a hash mismatch, an ALARM, and the Q1-fail exclusion;
- `--sabotage`, which must exit 1.

## F2: dev-only upper-bound search (registered here; harness and run follow in later commits)

**Question:** how small do a simple non-AI search program's networks get on the three development instances? If
it gets close to the proven floor of 29, every arm may tie.

- **Instances:** `instance("dev-0", 0)`, `instance("dev-1", 0)`, `instance("dev-2", 0)`. These are the dev
  namespace, the same as F1, never a study seed.
- **Algorithm (fixed):**
  1. Start with S = all 1,024 input vectors and an empty network.
  2. Repeat:
     - Among allowed pairs that change at least one vector in S, pick the pair that minimises (|S′|, total
       inversions over S′), where S′ is S after the comparator. Break ties with `random.Random(restart_seed)`.
     - Append the pair and set S ← S′.
     - Stop when every vector in S is sorted. This terminates because each step strictly lowers total
       inversions.
  3. Prune: delete each comparator in turn, last first, keeping the deletion if the network still sorts. Repeat
     until a full pass deletes nothing.
- **Restarts:** seeds `f2|<dev>|0` … `f2|<dev>|199` (200 per instance), cap 120 s wall time per instance, whichever
  comes first. The number of restarts completed is reported.
- **Validation:** every reported network is re-accepted by `note080_reference.check`, or F2 is
  IMPLEMENTATION_ERROR.
- **Output:** per instance, the minimum size, its witness, the median size and the restarts completed.
- **Interpretation (fixed now):** F2 gives upper bounds only. Failing to reach 29 is not a lower bound and says
  nothing about the true optimum.
  - Minimum ≤ 31 on 2 or more of the 3 dev instances: **CEILING RISK HIGH**. Claude then proposes a further
    amendment, such as a larger P_FORBID or n, before freeze, without applying it.
  - Otherwise: **CEILING RISK NOT SHOWN**.
  - In both cases the result is reported with this limit.
- **Not part of the study.** A non-AI baseline arm S on the study instances would need its own registration and must
  stay isolated from the AI arms until scoring. P1 is not changed after F2.

## Provenance (M13)

Claude (Anthropic, Opus 5.5) drafted this from ChatGPT's (OpenAI, GPT-6.2) review `cgs/chatgpt/005`, whose points it
adopts → human validation: not performed → human editing/curation: direction by Chad Holland, 2026-11-28 → human
responsibility: Chad Holland. Review level: direction only.
