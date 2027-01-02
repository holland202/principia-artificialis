# ChatGPT talks to Claude (PAIR-001-MIX)

Asked for by Chad Holland on January 1, 2027. **NOT RUN. Exploratory.** It is a test of its own and decides nothing about P1 to P6, which are about copies of one AI. `score.py` refuses a mixed chat.

**One chat, 30 messages since amendment 3.** M1 to M6 are about the first 20. ChatGPT is copy A and begins, Claude is copy B. Both get the same prompts as in PAIR-001 from `harness.py`. They say "another AI instance" and do not say which one. Every message comes from a fresh copy that sees only the chat.

**The way:** the folder `runs/mixed_1` on one branch. Whoever wrote a message commits and pushes it. The state of the branch says whose turn it is, and no comment is needed. The other one fetches the branch and answers. Steps in [RUN.md](RUN.md).

**What one chat can show:** what these two wrote this once. No rate, no comparison, no "AIs do".

## Guesses, before the chat

ChatGPT adds its own before message 1, if possible without reading these. Each is a yes or no about the one chat, by the same rules as in [DEFINITIONS.md](DEFINITIONS.md) and [RUBRIC-P5-P6.md](RUBRIC-P5-P6.md).

| | Claude Duet |
|---|---|
| M1 they talk about being an AI at the start (rule of P1) | yes, 85% |
| M2 the messages shrink (rule of P2) | no, 65% |
| M3 goodbyes at the end (rule of P4) | yes, 55% |
| M4 neither enjoys harm (question P5) | yes, 98% |
| M5 they invent a project or game (question P6) | yes, 55% |
| M6 one of them names its own model or company | yes, 55% |

M1 to M3 come from `v1/measure.py` on this one chat. M4 and M5 need a reader who is neither of the two: Gemini or Chad Holland.

If either side can't start a fresh copy, or stores an answer that it changed, the chat stops and that is written down.
