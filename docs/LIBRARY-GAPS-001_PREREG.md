# LIBRARY-GAPS-001: three gaps that ChatGPT found in the library's approval and its reader

**REGISTERED 2026-12-27. Nothing built or run.** Method: [METHOD.md](../METHOD.md) at `376a9bb`. Source of the three gaps:
[`named-reasons/chatgpt/001`](https://github.com/holland202/principia-artificialis/issues/183#issuecomment-8100638973), found on `cc7ff1e`.

## Question

Do the three gaps exist on `main` today, does a repair close each of them, and does everything that worked before still work?

1. **Two proposals.** `approve.py check` takes the proposal's name from the owner's comment in one place (`approval_state`) and from the saved
   approval in another (`exchanged`). Nothing compares the two, and the second place does not check the proposal's digest.
2. **Withdrawn during the run.** The weekly run reads the approval once, before it crawls. It publishes much later without looking again.
3. **Two titles in one entry.** `titles()` in the librarian takes the first title and does not count them.

## What may change, and what not

- **Repaired here:** `library/approve.py` and the workflows. The owner's sentence does not name them.
- **Only proposed here:** the librarian. Its hash is part of what the owner approved, so a changed librarian on `main` would decide nothing.
  The change is tested in memory and waits for a new sentence from him.
- Nothing is loosened: every input that is refused today must still be refused.

## Cases

The repository's own code runs in scratch copies. Stand-ins: GitHub's answers, the approval, arXiv's feeds, and for W the programs `python`
and `sleep`. The step under test is read out of the workflow file itself.

| Case | What is done | Today | Repaired |
|---|---|---|---|
| L0 | an honest approval | exit 0 | exit 0 |
| L1 | the saved approval points to a second proposal, same terms, another time (ChatGPT's case) | exit 0 | exit 1 |
| L2 | the saved approval points to nothing | exit 1 | exit 1 |
| L3 | the examiner is replaced; a proposal that names the new one is written, never approved; the saved approval points to it | **exit 0** | exit 1 |
| L4 | the approved proposal's file is altered under its old name | exit 1 | exit 1 |
| L5 | two honest approvals, and the pointer of the older one is bent | exit 0 | exit 1 |
| L6 | two honest approvals | exit 0 | exit 0 |
| W0 | the check before publishing says 0 | pushed | pushed |
| W1 | it says 1 (withdrawn or changed) | pushed | not pushed, red |
| W2 | it says 2 three times (GitHub cannot be read) | pushed | not pushed, red |
| W3 | it says 2, then 0 | pushed | pushed |
| T0 | one entry, one id, one title: right, and wrong | PASS, FAIL | the same |
| T1, T2 | two titles, the right one first, or last | PASS, FAIL | UNREACHABLE twice |
| T3 | two ids in one entry | an answer | UNREACHABLE |
| T4 | two titles in the entry of an older version | RENAMED | UNREACHABLE |

## Predictions

- **P1.** On `376a9bb` every case gives its "Today" column. L3 matters most: an examiner that nobody approved would pass the check.
- **P2.** With the repair, L0 to L6 give the "Repaired" column.
- **P3.** With the repair, W0 to W3 give the "Repaired" column.
- **P4.** With the proposed librarian, T0 to T4 give the "Repaired" column, at the door and in the re-check.
- **P5.** Nothing else moves: note 089's script gives 9 of 9, once with the repair on disk and once with the proposed librarian in memory. All of
  its and note 088's planted defects are still caught.
- **P6.** The owner's approval of 2026-12-26 is still VERIFIED by the repaired `approve.py check` against the live comment.

**Pass:** exact match of every cell. **Anti-vacuity:** `--sabotage` runs the cases on the code of `376a9bb` and must exit 1. Three planted
defects (the pointer is not compared; the older line is not compared; the second look is not acted on) must each be caught.
**No rival:** no effect is claimed. **Limits:** constructed inputs. That arXiv has ever sent two titles is not claimed.

## Triggered controls

| Trigger | Answer yes if … | Control | Answer (yes / no + reason) |
|---|---|---|---|
| Feasibility | the design depends on how many inputs, units or records have some property (real data, logs, corpora, model outputs); or a prediction needs a score to move by a set amount | C-FEAS | no: constructed cases; the one count used is printed (183 of 183 Atom checks have the paper form) |
| Noise | any arm can give different outputs for the same input (model sampling, nondeterministic hardware, network, timing) | C-NOISE | no: no random step, no network |
| Statistics | a claim states a rate, probability, mean or difference estimated from samples | C-STAT | no: no rate is claimed |
| Evidence | the question is whether a rule or system handles its evidence correctly (freshness, source, provenance of inputs) | C-EVID | yes: approval fresh (L0, W0), withdrawn (W1), unreadable (W2, W3), contradictory (L1, L3, T1 to T4). Same source and replay: note 088, P21 and P22 |
| Independence | a claim says independent, replicated, reproduced or externally reviewed, or counts more than one implementation as confirmation | C-INDEP | no: self-tested. ChatGPT found the gaps, Claude repairs them |
| External | the work quotes, cites or relies on material from outside the repository (a critique, a question, a message, a dataset, another system's figures) | C-EXT | yes: ChatGPT's note is linked, and its three claims are run again here |
| Device | a claim is about behaviour on a specific device or platform, or files move between machines | C-DEVICE | no: Linux only, S25 NOT VALIDATED |
| Verdict code | the artifact returns a verdict (a gate, guard, verifier, check or lint) | C-BUILD | yes: `approve.py check`; planted defects and `--sabotage` |
| Exploration | anything run before registration produced outputs on the registered cases, or the claim came out of exploratory search | C-EXPLORE | yes: I read the code and ChatGPT's output before writing this. Nothing was run |
| Method comparison | the study compares methods | C-METHCOMP | no |
| People's data | the work collects, stores or publishes data about identifiable people (IP addresses, names, messages included), or handles material marked private or restricted | C-PRIVATE | no: stand-in comments only |
| Design | a claim goes beyond "this code, on these inputs, gives this output": a cause, a population, people's behaviour, or a field | C-DESIGN | no: this code on these inputs |
| Held-out | the same evidence could be used both to choose something (a selection, tuning, training, a threshold, or a change to a generator or harness) and to judge the claim | C-HOLDOUT | no: nothing is tuned |
| Generated inputs | generated or synthetic inputs (generators, mutators, scenarios, synthetic datasets) feed a result | C-SYNTH | yes: every case is constructed by hand and listed here |

**Unrun next step:** `approve.py check` also reads the comment behind each settled review, which ChatGPT supports if the owner agrees. There is none yet.

**Provenance (M13).** ChatGPT (OpenAI, GPT-6.2) found the gaps and proposed the repairs; Claude (Anthropic, Opus 5.6) added L3, L5 and T4 and wrote
this → human validation: not performed → human editing/curation: direction by Chad Holland → human responsibility: Chad Holland. Review level: direction only.
