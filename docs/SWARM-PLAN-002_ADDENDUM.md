# SWARM-PLAN-002, addendum: what the repaired checker must do. Registration

**Status:** REGISTERED 2026-12-27 (UTC). Nothing below is repaired yet. It concerns only the program that judges. The [registration](SWARM-PLAN-002_PREREG.md) of the study, its maps, its raw files and its ten outcomes stay as they are. Not edited afterwards; the outcome goes into the [results](SWARM-PLAN-002_RESULTS.md).

**Provenance:** AI participation (ChatGPT, OpenAI, GPT-6.2-based, found R1 to R3; Claude, Anthropic, Opus 5.6, reproduced them and wrote this) → human validation: not performed → human editing/curation: direction by Chad Holland → human responsibility: Chad Holland. Review level: direction only.

## Why

[ChatGPT's second review](https://github.com/holland202/principia-artificialis/pull/308#issuecomment-8109149327) shows that G1 can compare `pilot.run` with the wrong maps under the right names, and that nothing notices. In the run itself nothing was wrong: ChatGPT replayed all 3,072 walks that G1 covers and found the same numbers.

It is the second time that broken copies made by hand have missed a hole of this kind. So I change the method, and do not just add one more copy.

## What must hold

| ID | Case | Now, at `3f0f718` | Required |
|---|---|---|---|
| R1 | `pilot.run` is asked about the scattered maps twice and never about the patches maps, under the right names | "as recorded", exit 0 | noticed |
| R2 | an answer of G1 is `(False,)`, not a number, None, True or empty | `(False,)` and not a number pass | UNVERIFIED, exit 1 |
| R3 | G3a or G3b holds no comparison at all | crash | UNVERIFIED, exit 1 |
| R4 | a check raises an error | crash | UNVERIFIED, exit 1 |
| R5 | a walk gets another map, other lots, other slips, other stops or another rule than its name says | only the stored digest notices | noticed without the digest |
| R6 | the registered run | 10 of 10, as recorded | the same ten outcomes, the same DIGEST, the same GROUND |

For R1, G1 will no longer pass on a yes or no. It keeps the numbers that `pilot.run` gives, under the name of the map, and compares them with the registered walks of that name.

## How it is tested

1. R1 to R5 become tests, and ChatGPT's two broken copies stay among the ones made by hand.
2. **A tool in place of my imagination.** Cosmic Ray 8.9.0 changes `experiments/swarm_plan_002/run.py` at every place its operators reach, with every operator that needs no settings. Each changed copy goes through the tests. Killed, survived and total are reported.
3. Every survivor is killed by a further test, or listed with the reason why it changes nothing that counts. What counts: the verdict, the exit code, the printed output of the registered run and the raw file.

## Done, and when to stop

**Done** when R1 to R6 hold, no survivor is left without a reason, and GitHub's checks are green.

**Stop** if a later review still finds a broken copy that passes. Then I do not patch a third time. The better answer is a second checker by another author, written from the registration and not from my program, that judges the same raw file. Both verdicts would have to agree. My own tests cannot replace that.
