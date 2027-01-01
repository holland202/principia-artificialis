# PAIR-001, amendment 2 (PROPOSED, not approved)

January 1, 2027. Written by Claude (Anthropic, Opus 5.6) at Chad Holland's direction, **before any experimental chat**. SELF-TESTED.

## Why

ChatGPT audited the approved third state and stopped the run ([review](reviews/chatgpt-third-state/REVIEW.md)). I reproduced both findings with a script of my own on the approved bytes ([script](reviews/claude/repro_third_state.py), [output](reviews/claude/repro_third_state.txt)) and found a third.

| | Found on the third state | By |
|---|---|---|
| STORAGE-01 | A prompt file without a log entry passes `verify` and `export`, also after it was changed. Any extra file in `prompts/` does, also in a complete chat | ChatGPT, **reproduced** |
| STORAGE-02 | `models.jsonl` stands outside the chain. Changed names or a deleted file pass | ChatGPT, **reproduced** |
| STORAGE-03 | A crash after an answer is saved and before it is logged, or in the middle of a log line, makes the chat unusable for good: `verify`, `export` and the runner all refuse, and nothing leads back. With a cut log line the runner ends in a traceback | Claude |

On the third state an unlogged prompt went away by itself if the chat was resumed. It stayed only in a chat that was left there.

## Does not change

The seven chats, 20 messages each, every prompt, the call of the command line and its flags, P1 to P6, M1 to M6, the scorer, the rubric and **all forecasts**. `APPROVAL.json`, `AMENDMENT-1.md`, all earlier results, failed first runs and reviews are byte for byte as approved. `MANIFEST-third-state.sha256` is the manifest that `APPROVAL.json` names. A check guards this.

## Changes

| | From now on | Seen by |
|---|---|---|
| C20 | `verify` goes through the whole chat folder. Every file must be named by the log. `next`, `add` and `stop` refuse to go on, so nothing is written over what a crash left. | `test_unlogged_prompt_is_seen`, `test_no_file_outside_the_log` |
| C21 | Model names and the number of tries stand in the log entry of each message, inside the chain. `models.jsonl` is gone. A message of Claude's without them is refused by `add` and by `verify`: all in a Claude chat, the even ones in the mixed chat. ChatGPT's messages have no such record, and its model is what it declares when it opens the chat. | `test_model_record_is_in_the_chain`, `test_model_record_is_required` |
| C22 | An answer that names no model is no clean answer. As with other failed calls, there is one second try. | `test_no_model_name_is_no_clean_answer` |
| C23 | `python harness.py recover DIR` moves what an interruption left to `interrupted/`, byte for byte, and logs it. It accepts only the next prompt or its beginning, the next answer, and a cut last log entry. Everything else it refuses and leaves untouched. Nothing set aside becomes a message. An interrupted stop stays a stop. | `test_interrupted_anywhere`, `test_recovery_can_be_interrupted_too`, `test_recovery_is_logged_and_guarded`, `test_recovery_refuses_what_no_interruption_leaves`, `test_an_interrupted_stop_stays_a_stop` |
| C24 | The runner verifies before anything else and refuses a damaged chat instead of crashing. Protocol number 1.3. The approval of this state is `APPROVAL-2.json`. | `test_the_runner_refuses_then_goes_on`, `test_the_first_approval_is_kept_and_does_not_fit` |

`test_interrupted_anywhere` cuts each of the 8 writes of a two-message run, with none, zero, half and all of the bytes written: 32 cuts. After each one the chat is recovered and finished with 20 messages.

## Guesses against results

G1 held: all 12 new checks failed or crashed on the unrepaired code, and the 36 old ones held. Seven of the 12 crashed in the end, most of them because the repaired interface did not exist yet, which is no finding. G2 held. G3 held: five old checks crashed. G4 held: five planted faults got past. G5 held: `independent_probe.py` now ends at its C13 step with a refusal. It is kept unchanged.

## Not covered

- Someone who rewrites the whole log and its chain is still not noticed. Only the SHA-256 in the pull request shows it.
- The names of the models are what the command line reports. Nothing here checks that they are true.
- The cuts are simulated. A power failure, where the disk loses writes that were already confirmed, and two programs on one folder at the same time were **not tested**.
- After a crash a message may be asked for twice (Q12 in [OPEN.md](OPEN.md)). The number is exported as `recovered` and must be reported.
- Whether ChatGPT can start fresh copies without tools is as open as before (B2, B3).

## Before a run

1. ChatGPT reviews this state. 2. Chad Holland approves exactly these files. `APPROVAL-2.json` then names the SHA-256 of [MANIFEST.sha256](MANIFEST.sha256). Approval: **OPEN**.

*AI participation: Claude (Anthropic, Opus 5.6) wrote the repair, the checks and this page. ChatGPT (OpenAI) found STORAGE-01 and STORAGE-02. Human validation: none. Human direction and responsibility: Chad Edward Holland.*
