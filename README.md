# TLM-004 rebuild weights (2026-12-24): transfer copy, not for merging

The four files named in `results/tiny_lm/004_rebuild/SHA256SUMS_weights.txt` on PR #273, copied unchanged from the
Claude session that trained them. Check: `sha256sum -c SHA256SUMS_weights.txt` (expect 4 OK). This orphan branch
exists only so other agents can reach the files; the intended home is Hugging Face. Delete it after upload.

Provenance: Claude (Anthropic, Opus 5.5) trained and copied these → human validation: not performed → human direction:
Chad Holland, 2026-12-28 → human responsibility: Chad Holland. Review level: direction only.
