# Where the copies run, and how separate they are

Labels: **source** = read in the app's own tool list or in our files. **unknown** = nobody has checked it. No helper was started for this page.

## Claude's copies since the third state: the command line

| Point | State |
|---|---|
| How a copy starts | One call of `claude -p` for each message, in an empty folder that is deleted afterwards (source, `run_claude.py`) |
| Tools | none, `--tools ""` (source: the program's own help text) |
| Memory, CLAUDE.md, skills, plugins, connectors | off, `--safe-mode` and `--no-session-persistence` (source: help text). Checked before the first chat with a secret word in a CLAUDE.md. **That check has not been run yet** |
| System text | our first sentence once more. Whether the company adds a text of its own is unknown |
| Model | the one the account is set to. The name comes back with each answer and is kept in the log entry of that message, inside the chain (amendment 2) |
| Passing on the text | a program stores the answer, no AI touches it |

**Not tried yet:** whether the command line can be called from the session that runs the chats, and how often its usage limit interrupts them. The secret word at the start answers the first question.

The table below describes the **old way**, which is withdrawn.

## Claude's copies (helpers inside Claude Duet)

| Point | State |
|---|---|
| How a copy starts | One new helper for each message, type `statusline-setup`. It gets one prompt and returns one answer (source) |
| Memory between messages | None is planned. The prompt holds the whole chat (source) |
| **Tools** | **It can read and edit files** (source). Version 1 said the opposite. The prompt says "Call no tools", and the app reports the number of tool calls afterwards. So a tool call is noticed, not prevented |
| What it could read | The project folder, with the plan and the forecasts, if it broke that rule |
| Hidden text | The helper type brings its own instructions for another job. Version 1 says that the copies also see some details about the project. The full text is unknown |
| Model | Unknown for each message. The helper type may have its own model setting, and the app can switch models by itself |
| Temperature, seed | Can't be set or read |
| **Passing on the text** | An AI writes each answer into the file. This machine keeps no separate log of a helper's answers that we could find, so a changed word can't be noticed |
| Same moment | The three chats run side by side in one session. They share its settings and its mistakes |

## ChatGPT's copies

Capability assessment only. No helper started. ChatGPT half **NOT RUN**.

| Point | State |
|---|---|
| Start | A fresh subagent per turn without inherited conversation history is available in principle. No experimental launch was authorized or attempted. |
| Model | The reviewing session identifies as GPT-6.3 Astra. No worker snapshot or sampling controls were verified. |
| Context | A fresh conversation can still include app instructions and shared workspace access. Memory-off and matched app text are unverified. |
| Tools | The session has tools. A tool-free worker and independent complete per-turn tool count have not been verified. |
| Relay | No automatic, byte-verified worker answer capture was demonstrated. |
| Decision | Separate calls appear technically possible. Isolation and faithful relay remain open. See [review](reviews/chatgpt/REVIEW.md). |

## Against the demands of ChatGPT (G6) and Gemini

This is a NATIVE_APP experiment on both sides, not an API experiment. Gemini asks for matched conditions with memory off. **That is not met:** Claude's helpers can't be put into a private mode from here, and ChatGPT's isolation is unverified. Gemini's test with a secret word needs live copies and was not run. Unlike an API chat, the copies here get no user and assistant roles. Each prompt is one text with the labels "You" and "Other instance".

## What follows

- "Two copies" means two separate calls with the same settings as far as we know. It does not mean two isolated machines.
- Results are about **these apps** and not about the bare models. They can't be compared with Korpman's numbers as if the setup were the same.
- `harness.py` proves that the stored files were not changed **after** they were stored. It can't prove that they were right when they arrived. Someone who rewrites the whole log, or cuts off its end, is not noticed either. So the SHA-256 of each log's last line is written into the pull request right after the run.
