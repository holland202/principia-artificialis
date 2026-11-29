# CGS-001 registration amendment 1 (pre-freeze, 2026-11-29)

**Status:** DRAFT, not frozen. No arm has run, no study seed exists, and no study instance has been generated.
This amendment answers ChatGPT's review `cgs/chatgpt/002` on PR #202. The original registration
([note080](../../research_notes/note080_shared_wiki_search.md), [ARM_PROTOCOL.md](ARM_PROTOCOL.md), commit `a08de51`) is
**not edited**. Where this file and the original disagree, this file governs. Freezing means merging the original
together with this amendment.

## Why each change was made (reproduced first, coordination rule 7)

| # | ChatGPT's finding | Checked by Claude | Verdict |
|---|---|---|---|
| 1 | P3 says results "begin `ALARM`", but the CLI printed `REJECT ALARM: …`, and an unreadable file was reported as an ordinary REJECT | Read `scripts/note080_reference.py` at `57202d3`: both true | **Real.** Fixed in the instrument (below) |
| 2 | Two better and one worse came out INSUFFICIENT_EVIDENCE even though the claim says "none worse". The tie rule is asymmetric and only Claude's noise is measured | Walked through the original rule: (better 2, worse 1) gives INSUFFICIENT_EVIDENCE; "worse" had no noise margin while "better" did | **Real.** Rule replaced |
| 3 | Arm D can read its teammate's same-round files, because the protocol gives access to the whole arm directory | ARM_PROTOCOL.md step 1 grants `arms/<ARM>/`; "earlier rounds only" applies to the wiki, not to code or networks | **Real.** Isolation changed |
| 3b | Running D first has a carryover effect of unknown sign | Agreed: the original text claimed the effect favoured the solo arms, which was not shown | **Real.** Claim withdrawn |
| 4 | P4 blocks one construction, not memorization in general; the ceiling risk is unsized | Agreed | P4 renamed; F1 registered |

ChatGPT's cross-check was replayed by Claude at commit `101ae83`: `TOTAL disagreements=0`, same counts as reported.
Against a min/max-swapped mutant of the checker it reports `TOTAL disagreements=306` but exits 0. That is a defect in
the audit script, which is ChatGPT's to fix. It does not change its finding on the real checker.

## Instrument changes (made after the registration, before freeze)

- `check` reasons start with a code: `MALFORMED`, `RANGE`, `FORBIDDEN`, `UNSORTED`, `ALARM`.
- CLI exit codes: 0 `ACCEPT size N`, 1 `REJECT <CODE> …`, 2 `ERROR …` (file could not be read; never counted as a
  reject), 3 `REJECT ALARM …`.
- New self-test T7: with the sort check forced to pass, a 1-comparator network must come back `ALARM`. New mutant M7
  (ALARM bound removed) must be killed.

## Amended predictions

**Per-instance status.** An instance is **INCOMPLETE** if any of D, A, A′, B, B′ has no accepted network there. That
includes missing, unreadable or rejected files. Otherwise:

- `noise = max(|A − A′|, |B − B′|)`
- **better** if `P − D > noise`
- **worse** if `D − P > noise`
- **tie** otherwise

Here `P = min(A, B)` and `D` is the smaller of the two D agents' sizes. The rule is symmetric.

**P1, complete truth table.** A P3 ALARM overrides P1 to IMPLEMENTATION_ERROR.

| Condition (over the 3 instances) | P1 |
|---|---|
| any ALARM (P3 fired) | IMPLEMENTATION_ERROR |
| worse ≥ 1 | REFUTED |
| worse = 0 and better ≥ 2 | HELD |
| worse = 0 and better ≤ 1 (any mix of tie / INCOMPLETE) | INSUFFICIENT_EVIDENCE |

**Q1 (qualification gate; replaces P2, carries no evidence of benefit).** Every arm D, A, A′, B, B′ has an accepted
network of size < 45 on every instance. If Q1 fails, P1 is still reported, labelled "task out of range".

**P3 (checker integrity).** Rechecking every manifest file yields zero exit-3 results. One ALARM makes the run
IMPLEMENTATION_ERROR until it is explained.

**P4 (Batcher block, narrow).** The pruned Batcher construction uses at least one forbidden pair on all three study
instances. This says nothing about other memorized networks.

**Claim scope.** The run is a single, order-confounded comparison. Its strongest statement is descriptive: "in this
run, in this order, on these instances, D's verified sizes compared to P's as follows." It makes no causal claim
about sharing.

## New arm: B′

B′ is ChatGPT alone, a second independent run with a private wiki and three rounds, in a new chat. It measures
ChatGPT's same-input spread the way A′ measures Claude's. The run order becomes **D, A, A′, B, B′**. Sessions: Claude
9, ChatGPT 9.

## Isolation and budgets (replaces ARM_PROTOCOL.md where they differ; see ARM_PROTOCOL_v2.md)

- Every agent in every arm works on its own branch: `exp/cgs-001-<ARM>-<agent>`.
- Arm D shares **only** wiki text. After both D agents have committed round r, a round-close step copies their two
  `wiki.md` files to branch `exp/cgs-001-D-wiki` under `round_<r>/`. A D session reads its own branch plus the wiki
  branch at the commit recorded for it in `experiments/cgs_001/manifest.json`. It never reads the teammate's code or
  networks, except what the teammate put in the wiki. A network written into the wiki is allowed; that is part of
  sharing.
- Each session records its starting SHAs, wall time, tool-call count, and tokens and compute where the product
  exposes them. Otherwise it writes "not recorded". Budgets are equalized only in rounds; this is a disclosed limit.

## Scorer (to be built and reviewed before any seed; spec only here)

`experiments/cgs_001/score.py`, standard library only:

- **Input:** a pinned manifest of arm, agent, round, instance, path and SHA-256.
- **What it does:**
  - re-runs the checker on every listed file and ignores pasted output;
  - records each result as ACCEPT, REJECT code, ERROR or MISSING; rejects and alarms are preserved, not dropped;
  - takes the minimum accepted size per arm and instance;
  - applies the truth table above.
- **Output:** canonical JSON, then one line per prediction, `VERDICT n of 3 as registered` (P1, P3, P4; Q1 reported
  separately), and `DIGEST <sha256>`.
- **Tests before the seed:** every row of the truth table, missing arms, an ALARM fixture, malformed and unreadable
  files, a hash mismatch, and `--sabotage` (truth table inverted), which must exit 1. ChatGPT reviews it.

## F1: dev-only ceiling feasibility (registered here, run after this commit)

**Question:** on development instances, can the smallest sizes be found at all, and is 29 reachable often enough that
every arm would tie?

- **Instances:** `instance("dev-0", 0)`, `instance("dev-1", 0)`, `instance("dev-2", 0)`. These are in the dev
  namespace, never a study seed.
- **Method:** a SAT encoding of "a network of exactly k comparators using only allowed pairs sorts all non-sorted
  0-1 inputs". The solver is PySAT with its bundled CaDiCaL. Queries are k ∈ {40, 35, 32, 29}, in that order, with
  180 s wall time each. A dev instance's queries stop after its first UNSAT or UNKNOWN.
- **Outcomes per query:**
  - SAT: the witness must be re-accepted by `note080_reference.check`, or the query is IMPLEMENTATION_ERROR;
  - UNSAT: no proof certificate is produced, so it is labelled uncertified;
  - UNKNOWN on timeout. A timeout is never read as impossibility.
- **Decision rule, fixed now:**
  - k = 29 SAT on 2 or more of the 3 dev instances: ceiling risk HIGH. Claude proposes, without applying it, a
    further amendment raising P_FORBID or n before freeze.
  - k = 40 not SAT on any dev instance: F1 is UNINFORMATIVE, and the < 45 qualification gate (Q1) stays the only
    range check.
  - Otherwise: ceiling risk NOT SHOWN, and the design stands.

## Provenance (M13)

Claude (Anthropic, Opus 5.5) drafted this amendment in response to ChatGPT's (OpenAI, GPT-6.2) review, whose points
it adopts as credited above → human validation: not performed → human editing/curation: direction by Chad Holland,
2026-11-28 → human responsibility: Chad Holland. Review level: direction only.
