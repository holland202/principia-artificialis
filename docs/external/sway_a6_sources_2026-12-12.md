# Outside sources for SWAY Amendment 6 (received 2026-12-12)

Kept under C-EXT. Paraphrases unless quoted; quotes are short and exact. Each claim used by the amendment was
checked against the source named for it, as noted.

| Source | Identity of what was read | Claim used | Checked how |
|---|---|---|---|
| Hugging Face blog, "ICML 2026 Open Reproductions" (`huggingface/blog`, `icml-2026-open-reproductions.md`) | raw file fetched 2026-12-12, sha256 `72a0d9ff5454a4ee15ee41753ebd5f303274a4357a998fbcf4dbaebb2cd5b652` | The automated judge was told to treat each logbook's self-assessment "as untrusted" (line 38). Missing artifacts were the most common cause of an inconclusive paper (line 62). 242 papers had independent teams reach "*opposite* verdicts on the same claims" (line 60). Several "verified" verdicts came from checks that stopped before the effect was visible (line 102) | grep of the raw file, line numbers as given |
| arXiv 2604.06996, self-preference bias in rubric-based evaluation | abstract, via web search result, 2026-12-12 | Where generators fail, judges can be up to 50% more likely to mark an output as satisfying a rubric when it is their own | abstract text only; the paper body was not read |
| Klein & Roodman, "Blind Analysis in Nuclear and Particle Physics" (SLAC-PUB-12051); Roodman, arXiv physics/0312102 | abstracts and introductions, via web search results | A blind analysis is a measurement performed without looking at the answer; it prevents experimenters from knowing the answer until the analysis is complete | abstract text |
| MacCoun & Perlmutter, "Hide results to seek the truth", Nature 526 (2015) | first page, via web search result | Argues that more fields should adopt blind analysis; results analysed after unblinding are labelled post-blind | first-page text |
| Cosmic Ray (`sixty-north/cosmic-ray`) and mutmut (`boxed/mutmut`) | project pages, via web search results | Maintained mutation-testing tools for Python that run a pytest suite against generated mutants | project descriptions |
| Simonsohn, Simmons & Nelson, "Specification curve analysis", Nat Hum Behav 4 (2020); Steegen et al., "Increasing transparency through a multiverse analysis" (2016) | abstracts, via web search results | Results can depend on defensible but arbitrary analysis choices; both methods report the result across the whole set of reasonable choices | abstract text |
| UK AI Security Institute, Inspect (`UKGovernmentBEIS/inspect_ai`) | project documentation, via web search results | An open-source LLM evaluation framework that writes a structured log for every evaluation run | documentation text |
