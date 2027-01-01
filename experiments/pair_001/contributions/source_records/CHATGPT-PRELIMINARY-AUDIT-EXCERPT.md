# ChatGPT preliminary audit excerpt

Copied from the earlier conversation, before Gemini review 009. Supplement to the five-file source archive. The original archive and checksums remain unchanged.

| Issue | Finding |
|---|---|
| Prompt consistency | `chat.py` repeats the opening freedom instruction on every A turn, rather than only the first message. |
| Word limit | The 120-word limit is requested but not enforced or recorded. |
| Transcript integrity | `.strip()` modifies the original response before storage. |
| Sabotage testing | Four output inversions are tested, but boundary conditions and malformed transcripts are not. |
| Experimental isolation | Separate model instances must be demonstrated, not assumed. |
