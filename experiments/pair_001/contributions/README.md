# Who said what, unchanged

| Text | Place |
|---|---|
| Claude Duet: plan and forecasts, December 31, 2026 | [../v1/](../v1/), forecasts also in [claude/forecast_v1.json](claude/forecast_v1.json) |
| Gemini: reviews 009 and 010 of PAIR-001 | [source_records/](source_records/) |
| ChatGPT: objections G1 to G6, and its forecasts, not blind | [source_records/](source_records/) |
| All forecasts as numbers, checked against the originals by a test | [forecasts.json](forecasts.json) |

`source_records/` is the content of the ZIP that Chad Holland handed over on December 31, 2026, 11:00 PM Eastern, byte for byte, with its own `SHA256SUMS` (SHA-256 of that list: `5031465b2259…`). Its [PROVENANCE.md](source_records/PROVENANCE.md) says that ChatGPT copied the texts from the visible chat. **There is no original export from Gemini to compare with.** The [preliminary audit excerpt](source_records/CHATGPT-PRELIMINARY-AUDIT-EXCERPT.md) was added separately after the two Duet commits.

Not the same thing: SKN-EPISTEMIC-001 also has reviews numbered 009 and 010.

Amendment 1 was first written without these texts. That state is the first commit of this branch, and the changes after reading are the second.
