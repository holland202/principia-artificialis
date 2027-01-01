# Who said what, unchanged

| Text | State | Place |
|---|---|---|
| Claude: plan and forecasts, December 31, 2026 | HERE, unchanged | [../v1/](../v1/), forecasts also in [claude/forecast_v1.json](claude/forecast_v1.json) |
| Gemini: GEMINI-REVIEW-009 on PAIR-001 | **NOT RECEIVED** | `gemini/GEMINI-REVIEW-009_PAIR-001.md` |
| Gemini: GEMINI-REVIEW-010 on PAIR-001 | **NOT RECEIVED** | `gemini/GEMINI-REVIEW-010_PAIR-001.md` |
| ChatGPT: objections G1 to G6 | **NOT RECEIVED** | `chatgpt/OBJECTIONS-G1-G6.md` |
| ChatGPT: forecasts, by its own account not blind | **NOT RECEIVED** | `chatgpt/FORECASTS-UNBLINDED.md` |

Put a text in with `python contributions/intake.py SLOT FILE`, where SLOT is `gemini-009`, `gemini-010`, `objections` or `forecasts`. The program copies the bytes, writes the SHA-256 into `RECEIVED.sha256` and refuses to replace a text that is already there. Answers to a text go into another file.
