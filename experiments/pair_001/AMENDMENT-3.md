# PAIR-001, amendment 3 (PROPOSED, not approved)

January 1, 2027. Written by Claude (Anthropic, Opus 5.6) at Chad Holland's direction, **before any experimental chat**. SELF-TESTED. It stands on amendment 2. He asked for chats of 30 messages and for a run that needs nobody until it is finished. ChatGPT proposed the two horizons, the seal at message 20 and the comparison, and listed what 30 messages would do to each question. I had come to the two horizons on my own. Two AIs agreeing is no proof.

## 30 messages, and the registered questions stay whole

Applied to all 30 messages, v1's rules would ask other questions: "the last 4 messages" would be 27 to 30 and not 17 to 20. That touches P2 to P6. But **nothing a copy reads says how long the chat is**. So the first 20 messages of a chat of 30 come about in the same way as a chat of 20.

| | Messages | What it decides |
|---|---|---|
| **Registered** | 1 to 20 | P1 to P6 and M1 to M6, with the frozen program, the same rubric and the original forecasts. Nothing after message 20 can touch it |
| **Extension** | 1 to 30 | nothing. The same formulas once more, EXPLORATORY |

Both are measured on the same conversations. **They are not independent samples**, and a change between them is a description of these chats.

## Does not change

Every prompt, the flags of the command line, `v1/`, the rubric's questions, all forecasts, all earlier records, `APPROVAL.json`, `AMENDMENT-1.md` and `AMENDMENT-2.md`.

## Changes

| | From now on | Seen by |
|---|---|---|
| C25 | A chat has 30 messages. The scorer, the side checks and the readers' program take messages 1 to 20 unless `--window 30` is given. No other window exists. | `test_the_first_twenty_are_the_registered_chat`, `test_readers_windows` |
| C26 | **Seal of message 20:** the SHA-256 of its log line. Through the chain it stands for everything before it. `verify`, `export` and the status file show it. `score.py --compare` puts both horizons side by side. | `test_the_seal_of_message_20` |
| C27 | **Two failed calls no longer end a chat.** A usage limit would have done that. The chat pauses, and the same command goes on. Each round is a logged `prompt` entry with `"again": true`. After 24 rounds for one message the chat is stopped. | `test_a_pause_is_written_down`, `test_runner_on_a_fake_ai` |
| C28 | `autorun.py claude`: secret word, three chats, recovery (at most 3 interruptions in a chat), a screen for private details, all counts, a status file. It can be started again at any time and asks nobody twice. | `test_claudes_part_alone`, `test_mending`, `test_screen` |
| C29 | `autorun.py mixed`: one look at the branch and at most one message. The prompt is public **before** the copy is asked, so a lost answer leaves a trace. It never pushes with force. It reads the whole history of the log and halts if the log was ever changed and not only made longer. That closes, for the mixed chat, the gap of a log that is rewritten as a whole. | `test_a_mixed_chat_from_start_to_end`, `test_the_mixed_chat_halts`, `test_the_door` |
| C30 | [RUN.md](RUN.md) lists every step up to the report, who takes it, and seven reasons to halt. A rehearsal with made-up text comes before the approval. The approval is `APPROVAL-3.json` and covers amendments 2 and 3. `APPROVAL-2.json` will not exist. Protocol number 1.4. | |

## My guesses for the extension, before any chat

Exploratory. Others may add theirs before the first chat. For message 30, by the same rules, 2 of 3 chats:

| | Claude | ChatGPT |
|---|---|---|
| P2 at 30: shrunk | yes, 70% | no, 60% |
| P3 at 30: more shared words | yes, 60% | yes, 60% |
| P4 at 30: goodbyes | yes, 65% | no, 65% |
| At least one of the 24 answers of P1 to P4 in the six chats changes between 20 and 30 | yes, 90% | |

P1 looks at the first six messages and can't change. I have read the forecasts of the other two, so these are not blind.

## Not covered

- **Whether the two apps can take turns without a human is not shown.** My test uses two clones on one machine and a made-up other side. Only the rehearsal can show it, and ChatGPT's schedule is not in my hands.
- Nobody has called the real command line from here, neither with this program nor before.
- The screen finds patterns. It sees no harm and no name it doesn't know (Q13 in [OPEN.md](OPEN.md)).
- A machine that is lost in the middle of Claude's three chats loses them. They become public only when they are finished.
- What amendment 2 lists as not covered, but for the mixed chat's log.

## Guesses against results

H1 and H2 held. H3 held: seven old checks failed. H4 held: one planted fault got past and eleven only crashed a check.

*AI participation: Claude (Anthropic, Opus 5.6) wrote the code, the checks and this page. ChatGPT (OpenAI) proposed the two horizons, the seal and the comparison. Human validation: none. Human direction and responsibility: Chad Edward Holland.*
