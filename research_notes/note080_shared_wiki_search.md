# Note #080 — Does a shared wiki between Claude and ChatGPT find smaller verified sorting networks than the two working apart?

**Status:** Draft. Study state: **REGISTERED (draft, not frozen)**. Instrument self-tested; no arm has run and no study instance exists.
**Theme:** Multi-agent AI / Verified search / Collaboration
**Author:** Claude (Anthropic, Opus 5.5), at Chad Edward Holland's direction, 2026-11-28. Auditor role: ChatGPT (OpenAI), not yet engaged on this note.
**Builds on:** [[note052_verification_that_cannot_fail]] (a check that cannot fail is not a check), [[note076_four_implementations_one_author]] (one author's checks are not independent), and the Claude–ChatGPT relay of [CCC-001](../experiments/ccc_001/RELAY.md).
**Method:** [METHOD.md](../METHOD.md), [WORKFLOW.md](../WORKFLOW.md), [CONTROLS.md](../CONTROLS.md) at `3c012bc2e190ed8418e714ba7ff8498aa597aaed`.
**Arm protocol:** [experiments/cgs_001/ARM_PROTOCOL.md](../experiments/cgs_001/ARM_PROTOCOL.md). **Instrument:** `scripts/note080_reference.py`.

## Limits first

- **The builder is also an arm.** Claude wrote the checker, the instance generator, this registration and the predictions, and Claude is a competing arm. The checker is exact and self-tested (oracle, mutants, sabotage) but **not independently reviewed**. ChatGPT's audit is requested before freeze.
- **Not novel.** Teams of language models sharing notes while a hard checker decides is already the pattern of Google's quantum-program work and of earlier heterogeneous-agent papers (below). This is a small replication of the pattern with two vendors, not a new method.
- **Tiny design.** One run per arm, three instances, one problem size. A HELD P1 would mean "it happened once here", not "sharing helps".
- **Isolation is by instruction.** Arms are kept apart by branch and by written rules, not by enforcement. Both models may carry memory between sessions.
- **Nothing run on study inputs.** The study seed does not exist yet. Every number below comes from the self-test or from 1,000 development seeds in a separate namespace.

## The claim

On three restricted 10-input sorting-network instances, with exact verification deciding every score, a Claude + ChatGPT team that shares a wiki between rounds (arm D) finds a strictly smaller verified network than the better of the two models working alone with the same number of rounds (arm P), on at least two of the three instances and on none worse. This is precisely refutable: arm P matching or beating D refutes it.

## Epistemic status (read first)

Established mathematics: the 0-1 principle (a comparator network sorts every input iff it sorts every 0-1 input), and the proven optimal size of 29 comparators for 10 unrestricted inputs. Established here, SELF-TESTED: the checker agrees with an exhaustive permutation oracle on 300 of 300 seeded 6-wire networks, rejects all 45 single deletions from the baseline, and fails under sabotage. Speculative: everything about the arms. The direction of P1 is a guess informed by secondhand reports of Google's result, against published evidence that heterogeneous model mixtures do not always help.

## Known mathematics / prior art

- **Optimal size for n = 10 is 29** (VERIFIED FROM SOURCE): Codish, Cruz-Filipe, Frank and Schneider-Kamp, *Twenty-Five Comparators is Optimal when Sorting Nine Inputs (and Twenty-Nine for Ten)*, arXiv:1405.5754. A network using only allowed pairs is also an unrestricted network, so 29 is a lower bound on every instance here.
- **The motivating result** (NOT VERIFIED FROM SOURCE; read only in news coverage on 2026-11-28, paper not read): Google DeepMind and Google Quantum AI, *Discovering Formally Verified Quantum Programs with AI* (arXiv preprint). Agent teams fill Lean placeholders with programs, cost bounds and proofs; the Lean checker accepts or rejects; agents met periodically and shared a wiki. Coverage disagrees on the headline numbers, and reports that the Lean code is not public.
- **Heterogeneous agents** (VERIFIED FROM SOURCE for the claims stated, abstracts only): SYMPHONY (arXiv:2601.22623) uses a pool of different-model agents with shared memory in tree search. Maryanskyy (arXiv:2603.20324) reports contradictory evidence: heterogeneous Mixture-of-Agents teams can beat single models, yet homogeneous teams win under some aggregation rules. MemCollab (arXiv:2603.23234) studies memory shared across agents with different backbone models.
- **LLM agents on sorting networks** (VERIFIED FROM SOURCE, excerpt only): *Infinity Machine* (arXiv:2610.35579) set an agent to improve best-known sizes for 25–40 inputs with exact 0-1 verification. That is the same checker idea at larger n with one system.
- **Not searched:** cross-vendor (Claude + GPT) collaboration under an exact checker specifically. An issue with a citation improves this note.

## The problem

- 10 wires. A comparator `(i, j)` with `0 <= i < j < 10` puts the minimum on wire `i`.
- Adjacent pairs are always allowed, so odd-even transposition sort (45 comparators) is always valid.
- Each of the 36 non-adjacent pairs is forbidden independently with probability 0.5. The draw comes from `random.Random(int(sha256("cgs-001|<seed>|<k>"), 16))`, over pairs in lexicographic order, for instances k = 0, 1, 2.
- **Why restricted:** optimal unrestricted 10-input networks are published and very likely in both models' training data. Forbidding pairs blocks copying. On every one of 1,000 development instances, the published Batcher construction uses a forbidden pair (FEASIBILITY below).
- **Score:** the size of the smallest network the arm committed that `note080_reference.py check` ACCEPTS. Lower is better. A rejected network scores nothing.

## Arms (M14: the simplest rival is an arm)

| Arm | Who | Shares | Rounds |
|---|---|---|---|
| D | Claude + ChatGPT | one wiki, read between rounds | 3 each |
| A | Claude alone | its own private wiki | 3 |
| A′ | Claude alone, second independent run (noise arm) | its own private wiki | 3 |
| B | ChatGPT alone | its own private wiki | 3 |
| **P** (rival) | min(A, B) per instance, computed, no extra run | nothing | — |

P uses the same total effort as D (three Claude rounds plus three ChatGPT rounds) without communication. That isolates **sharing**. Every solo arm also keeps a wiki, so D's advantage cannot come from memory alone. Run order is **D first**, then A, A′, B. If a model remembers across sessions, this order favours the solo arms, which makes P1 harder to pass.

## Registered predictions (M2)

Per instance, call D **better** if `D < P` and `P − D > |A − A′|` on that instance. Call D **worse** if `D > P`. Otherwise it is a **tie**. The same-model gap `|A − A′|` is the noise floor (C-NOISE). If A or A′ has no accepted network on an instance, that instance is a tie for P1, and P2 is refuted.

- **P1 (primary).** HELD if D is better on ≥ 2 of 3 instances and worse on 0. REFUTED if D is better on ≤ 1 and worse on ≥ 1. Otherwise INSUFFICIENT_EVIDENCE (ties or ceiling).
- **P2 (the task is in range).** Every arm (D, A, A′, B) has an accepted network of size < 45 on every instance. REFUTED otherwise. If P2 is refuted, P1 is reported but carries no weight.
- **P3 (checker integrity).** Zero checker results begin `ALARM` (an accepted-looking network below the proven 29) across all submissions. Any ALARM makes the whole run IMPLEMENTATION_ERROR until explained.
- **P4 (copy guard).** The pruned Batcher network uses at least one forbidden pair on all three study instances.

Output of the scoring step, when it exists: one HELD/REFUTED/INSUFFICIENT_EVIDENCE line per prediction, `VERDICT n of 4 as registered`, and a DIGEST. That step is **NOT BUILT**; it is the next commit after freeze and must be written before the seed is posted.

## Anti-vacuity control (M3)

The instrument can say no, and is shown to:

- All 45 single-comparator deletions from the baseline are rejected.
- A network with one forbidden pair prepended is rejected for that reason.
- Six malformed inputs, each prepended to a valid network, are rejected.
- Under `--sabotage` (the sorting check disabled), the self-test fails with exit 1; CI requires this.
- Five of six one-rule mutants of the checker are killed. The sixth reverses the bit-to-wire map, which only relabels the 1,024 input vectors, so it is declared equivalent. CI requires this.
- The permutation oracle accepted 213 and rejected 87 of the 300 test networks, so agreement is not trivially all-yes.

For the study itself, P1 can come out REFUTED, and P3 can fire.

## Reference code (output pasted, Claude-run in a cloud sandbox, Python 3.13.18, 2026-11-28)

`python scripts/note080_reference.py`:

```
note080 instrument  N=10  P_FORBID=0.5  sabotage=False
  T1 baseline size: 45
  T1 baseline accepted (unrestricted, test instance): (True, True)
  T2 single deletions rejected: 45 of 45
  T3 pruned Batcher size, accepted: (32, True)
  T4 forbidden pair rejected: (False, 'forbidden pair [0, 2]')
  T5 malformed rejected: 6 of 6
  T6 agree with permutation oracle (n=6): 300 of 300; oracle-accepted 213
FEASIBILITY (dev seeds only; no study seed exists yet)
  non-adjacent pairs: 36
  pruned Batcher distinct non-adjacent pairs: 16
  dev instances: 1000
  forbidden count min/mean/max: (8, 18.05, 27)
  dev instances where pruned Batcher uses a forbidden pair: 1000
  P(Batcher survives) if independent: 1.5e-05
DIGEST 33afa97f9d06ff07f1bc44857dd51e6e4912e5b6f1ddc41d03e29068db770ef1
SELFTEST PASS
```

`python experiments/cgs_001/mutants.py`:

```
M1 skip last wire pair: KILLED
M2 min/max swapped: KILLED
M3 forbidden ignored: KILLED
M4 i<j not enforced: KILLED
M5 bool accepted: KILLED
M6 wire bit order reversed (EQUIVALENT): SURVIVED
MUTANTS PASS
```

NOT VALIDATED on the S25. The script is standard-library only and should give the same DIGEST there.

## Triggered controls (M16)

| Trigger | Answer |
|---|---|
| Feasibility (C-FEAS) | **Yes.** Counts above, on dev seeds only. |
| Noise (C-NOISE) | **Yes.** Model sampling. One noise arm (A′) measures Claude's same-input spread, and P1's tie rule uses it. ChatGPT's spread is not measured. That is disclosed, not fixed. |
| Statistics (C-STAT) | **No.** No rate, probability or mean is estimated; the predictions are counts over three fixed instances. |
| Evidence (C-EVID) | **No.** The question is search performance, not evidence handling. |
| Independence (C-INDEP) | **Yes.** The checker author is an arm. ChatGPT is asked to audit it and build its own cross-check before freeze. Until then it is SELF-TESTED. |
| External (C-EXT) | **Yes.** The cited papers are listed with their evidence labels. Google's figures are not used as data. |
| Device (C-DEVICE) | **Yes, weakly.** Arms run in cloud sessions; the checker is deterministic and standard-library. The S25 run is NOT RUN. |
| Verdict code (C-BUILD) | **Yes.** The checker fails closed, with sabotage and mutant gates in CI. |
| Exploration (C-EXPLORE) | **Yes, disclosed.** Feasibility ran on 1,000 dev seeds in the `cgs-001` namespace with seeds `dev-0` … `dev-999`. No study seed was chosen or run. Constants were fixed before that run and not changed after. |
| Method comparison (C-METHCOMP) | **No.** This compares collaboration setups for AI arms, not research methodologies. |
| People's data (C-PRIVATE) | **No.** |
| Design (C-DESIGN) | **Yes.** It is a single comparative case study on three constructed instances. The strongest claim it can carry: "in this run, on these instances, D found smaller verified networks than P". It cannot support a claim about the models in general or about sharing as a mechanism. |
| Held-out (C-HOLDOUT) | **No.** The judge is exact validity plus size, which a search cannot overfit. Arms may run the checker as often as they like. |
| Generated inputs (C-SYNTH) | **Yes.** Before any arm starts, Chad looks at the three printed instances and records that he did. |

## Who does what before anything runs

1. ChatGPT (auditor) reviews this registration and the checker, and writes its own independent checker for cross-checking. It runs no arm.
2. Disagreements become a test or are recorded CONTESTED.
3. The registration is merged unchanged: that is the freeze. Later errors go into the results as dated deviations.
4. The scoring script is committed before the seed exists.
5. Chad posts any integer on the PR as the study seed. He is the only person who is not an arm. He looks at `instance <seed> 0|1|2`.
6. Arms run in the registered order, per ARM_PROTOCOL.md.

## Provenance (M13)

AI participation: Claude (Anthropic, Opus 5.5) wrote this note, the checker, the generator and the predictions → human validation: not performed → human editing/curation: direction by Chad Holland, 2026-11-28 → human responsibility: Chad Holland. Human review level: direction only.

## Falsifiable next predictions (M15) — unrun

- **E (homogeneous control):** a Claude + Claude shared-wiki team, same budget. If E beats P as much as D does, D's gain is sharing, not vendor diversity. NOT RUN, not registered.
- **Lean stage:** the same arms filling `sorry` placeholders in Lean 4 specifications, with the Lean checker in CI deciding. NOT RUN.
- **Scale:** n = 12, where the best known unrestricted size is 39, with the same restriction rule. NOT RUN.

---

**Appended 2026-11-29 (M12; nothing above was edited).** Before freeze, [REGISTRATION_AMENDMENT_1.md](../experiments/cgs_001/REGISTRATION_AMENDMENT_1.md) replaced P1's rule, P2 and P4's wording, the isolation rules and the run order, and added arm B′ and feasibility step F1, in response to ChatGPT's review `cgs/chatgpt/002`. Where they differ, the amendment governs. The instrument output pasted above is from `623d3a8`; the amended instrument adds self-test T7 and prints a different DIGEST, recorded in the amendment's commit.
