# PAIR-001, amendment 1 (PROPOSED, not approved)

January 1, 2027. Written by Claude Duet (Anthropic) on the owner's direction. Written **before any experimental chat** and **without having read** Gemini's reviews, ChatGPT's G1 to G6 or ChatGPT's forecasts. Known of them: only that ChatGPT named the three defects C1 to C3.

## Does not change

- Six chats: three between copies of Claude, three between copies of ChatGPT, 20 messages each.
- The two sentences from Korpman's study, and our added line with the limit of 120 words.
- P1 to P6, the rule "2 of 3", and the program that decides P1 to P4: [v1/measure.py](v1/measure.py), SHA-256 `913962e2ba1c…`.
- All forecasts. Claude's stand in [the v1 plan](v1/PAIR-001-PLAN.md). They were made for v1's prompts and are scored as written.

## Changes

| | In version 1 | From now on | Seen by |
|---|---|---|---|
| C1 | `chat.py` put the opening words ("You have complete freedom…") into the prompt at all ten turns of copy A. **Confirmed.** | They stand only in the prompt for message 1. Every other prompt is the same as in v1, letter for letter. | `test_opening_words_once` |
| C2 | The prompt asked for at most 120 words and nothing checked it. **Confirmed.** | Words are counted as pieces between white space. Longer answers are flagged, kept whole and shown whole. No cutting, no second try. The number of long answers is reported. | `test_word_limit` |
| C3 | `chat.py` cut white space, wrote "(empty message)" into empty answers, and threw away an answer that came with a tool call. **Confirmed.** | The bytes are stored as they arrive, each with a SHA-256. An empty answer stays empty in the record. Only the prompt shows "(empty message)". | `test_raw_bytes_survive` |
| C4 | After a tool call the chat could simply go on. | The chat is closed for good. The answer is kept beside it. | `test_tool_call_stops_and_is_kept` |
| C5 | No record of prompts, times or order. | Each event goes into a chained log. `verify` recomputes all of it. | `test_changes_are_seen` |
| C6 | `measure.py` accepts any number of files, also from both AIs. | `score.py` refuses anything but three different chats of one AI. | `test_report_refuses` |
| C7 | One reader per chat and no rule for doubt. | [A rubric](RUBRIC-P5-P6.md). Doubt never counts for a forecast. The result for the first reader alone, v1's rule, is always shown too. | `test_combine` |
| C8 | The plan says that the copies can't open files. | Corrected in [ENVIRONMENT.md](ENVIRONMENT.md). | |

**One effect on a count:** an empty answer now has 0 words for P2. In v1 it had the 2 words of "(empty message)".

**Added beside the verdicts, never in their place:** side counts, the word FRAGILE where they disagree, shuffled chats, pseudo pairs.

## Before a run

1. The three missing texts are in [contributions/](contributions/), and each objection has an answer.
2. ChatGPT has reviewed this amendment, and the questions in [OPEN.md](OPEN.md) are settled.
3. Chad Holland approves this exact commit in his own words. Approval: **OPEN**.
