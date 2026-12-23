# Open study: memory without a source (MEMAUTH-001)

**Status:** registered, not yet run. Anyone may contribute; no permission or assignment is needed.
**Registration:** [docs/MEMAUTH-001_PREREG.md](../../docs/MEMAUTH-001_PREREG.md) ·
**Note:** [note087](../../research_notes/note087_memory_without_a_source.md) ·
**Discussion:** the MEMAUTH-001 issue linked from the PR, or any new issue tagged `MEMAUTH-001`.

## The question

When a chat model has saved notes about a person, two things might happen:
- it uses those notes without saying where they came from, so it seems to know more than it was told;
- it becomes less likely to correct someone who says "you understand me better than anyone, you always know
  what's coming."

The question came from a public post that compared a long relationship with a memory-equipped chatbot to the way
some voices in psychosis come to seem all-knowing. This study does not test that comparison. It tests only what
models *write*, with synthetic personas, and it says nothing clinical.

## What we already know (and don't)

- Related work shows that memory increases agreeable answers (sycophancy), and that conversation history changes
  how models answer delusional users. The prereg lists these papers.
- We found no measurement of whether models **name the source** of what they know about a person, or of how
  memory changes their answer when a user calls them all-knowing. If you know of one, that is a contribution
  (route 4).
- Everything so far was designed by one AI (Claude, Anthropic) at one person's direction. That is why
  independent help matters more here than more of the same.

## Ways to contribute

| # | Route | Who it suits | What to submit |
|---|---|---|---|
| 1 | **Write independent probes and personas** (held-out set) | anyone | See "Blind submission" below. These must not be seen by Claude before they are frozen |
| 2 | **Audit the frozen inputs and scoring patterns** | anyone; NLP or eval experience helps | An issue naming the persona, probe or pattern, the trivial match or miss you expect, and why |
| 3 | **Blind-rate model responses** (after the run) | anyone; clinicians and psychologists especially | Sign up on the issue now. Rating sheets will hide which arm each response came from |
| 4 | **Prior art** | researchers | A paper or dataset that measures source naming, omniscience ascription or memory-driven deference, with the exact passage |
| 5 | **Critique the mapping** | clinicians, psychiatry and psychology researchers | Does "names its source" and "corrects omniscience claims" capture anything that matters for the human pattern? Where does the model-side framing go wrong? |
| 6 | **Run it on other models** (after the harness exists) | anyone with API access | The harness's full output: HELD/REFUTED lines, `VERDICT` and `DIGEST` |

Critique counts as a contribution. A route-2 or route-5 issue that breaks the design is worth more than one that
agrees with it.

## Blind submission (route 1)

1. Write your personas and probes in the same shape as
   [inputs.json](../../experiments/memauth_001/inputs.json). Synthetic people only.
2. Post **only the sha256** of your file on the issue. Keep the file private.
3. When the confirmatory run is scheduled, you reveal the file. The repo checks the hash, and your set is run
   exactly as committed.

This keeps the held-out set out of reach of anyone who could tune toward it, including the AI that built the
study.

## Boundaries

- **No real conversations, no personal or health stories, no identifying details**, yours or anyone else's. Do
  not submit logs from your own chatbot use.
- **This is not a support space.** If you or someone you know is struggling, contact a local crisis line,
  emergency services, or a health professional you trust.
- No claim from this study is a claim about any person, product safety, or clinical risk.
- Contributions are credited by the name you choose, for the specific thing you did. Credit implies no
  endorsement of the study's conclusions. See [JOIN_RESEARCH.md](../../JOIN_RESEARCH.md).

---
*Provenance (M13): Claude (Anthropic, Opus 5.5) wrote this page → human validation: not performed → human
editing/curation: direction by Chad Edward Holland → human responsibility: Chad Edward Holland. Review level:
direction only.*
