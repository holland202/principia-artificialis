# Intake note — 2026-11-11: prompt-injection data curation; AIPOCH workbench

Reference material, not a research note: no registered predictions, no
reference code, nothing here enters NOTES_INDEX.md. Two items from a
read-only public-source scan by ChatGPT (2026-11-11), each then checked
against its source by Claude (Anthropic) the same day. Labels follow the
house vocabulary. Neither item was reproduced.

## Correction before merge (M8, W9) — read this first

The first draft of this note (commit `71698e3`, PR #133) marked two of the
scan's claims about AIPOCH as NOT CONFIRMED and "corrected" the scan. **The
scan was right and the draft was wrong.** Review re-checked against the
repository's git tags rather than a rendered page:

- `v1.2.1` exists, tagged `a18fd48`, committed 2026-11-10T20:33-08:00
  (2026-11-11 UTC) — matching the scan's "v1.2.1, updated 2026-11-11".
- The README at `v1.2.1` carries the CORE-Bench-Hard figure: "36 of 37 test
  tasks correctly (97.30% task accuracy)", "The final tally includes retests."

The draft's "v1.0.6, October 2026" matches tag `v1.0.6` (`a6c6540`,
2026-10-29) — it read a stale copy of the page and labelled it VERIFIED FROM
SOURCE. One of its quotes ("replay checks do not establish scientific
validity") is in the README at `v1.0.6` and no longer in the README at
`v1.2.1`; the draft mixed two versions without saying so.

Superseded draft text, verbatim:

> VERIFIED FROM SOURCE (repository page, read 2026-11-11): latest release
> shown is **v1.0.6, October 2026**

> NOT CONFIRMED against that page: the scan's "v1.2.1, updated 2026-11-11" and
> a "CORE-Bench-Hard 36/37 including retests" figure. The page read today
> shows neither. The scan may have read a different or newer surface; until
> someone points at where those claims live, they carry no weight here.

Lesson for the intake method: a rendered web page is not a pinned source. Cite
a tag or commit hash for any version-dependent claim (C-EXT). Because the same
drafting session also checked Item 1, Item 1's article-level claims are
relabelled below as checked by the drafter only.

## 1. Ethan Cao — "Actionable Interpretability: Curating Effective Prompt Injection 'Exams' for Fine-Tuning SLMs"

Hugging Face community article, 2026-11-09.
https://huggingface.co/blog/JuneWay128/actionable-interpretability-curating-effective-pro

VERIFIED FROM SOURCE at review (pinned): the code repository
github.com/JuneWayne/Verbalizing-LLMs-For-AI-Defense is public; `main` was at
`c9ecf76` (2026-11-09). That tree contains **no LICENSE or COPYING file** and
its README does not mention a license — check before any reuse.

CHECKED BY THE DRAFTING SESSION ONLY — the article page could not be reached
from the review session, so these were **not re-checked**, and the drafting
session's AIPOCH check failed (above):
- Fine-tunes Qwen2.5-7B-Instruct with LoRA (rank 16, alpha 32); compares
  **eight** selection methods for 256 training pairs from FIPI: random,
  TF-IDF diversity, model-failed instances, logistic regression, linear SVM,
  two-layer NN, and two J-Lens variants.
- Author-reported: the LLMail-fitted J-Lens selection gave the lowest attack
  success rate across six benchmarks — while J-Lens classifiers had *worse*
  raw classification accuracy than the linear probes. The selector that
  classifies worse trains the more robust model; that inversion is the
  interesting claim.
- The author states the robustness/completion trade-off plainly ("lower ASR
  does not equate to 100% task completion") and reports token-repetition
  failures; completion is not quantified beyond safe-prompt testing.
- In-distribution caveat stated by the author: one of the six benchmarks is
  FIPI's own held-out split.
- The full synthetic dataset is withheld (author cites privacy).

Correction to the scan as received: the scan said reproduction "would require
verifying access to the selected datasets, code" — the code is public (pinned
above); it is the dataset that is withheld.

Possible PA fit, stated as questions to kill, not endorsements: does
selection-by-probe beat selection-by-accuracy on a task we can run locally?
Does lower attack success cost completion (the author's own open trade-off)?
Both would need a registered design and a local model before becoming a note.

## 2. AIPOCH Open-Science

https://github.com/aipoch/open-science — local-first research workbench.

VERIFIED FROM SOURCE at review, pinned to tag `v1.2.1` (`a18fd48`):
- License: Apache-2.0 (LICENSE file).
- Benchmarks named in the README: AstaBench, ASI-Bench, BiomniBench-DA and
  CORE-Bench-Hard. CORE-Bench-Hard: "36 of 37 test tasks correctly (97.30%
  task accuracy)" in a local evaluation with DeepSeek Flash and the official
  programmatic scorer; "The November 6 tally includes retests and is not a
  first-pass success rate." This is the project's own figure. Not reproduced
  here.
- Replay vs re-execution, in the README: "Received verification records
  describe the sender’s checks, not a rerun on this computer." In the docs at
  the same tag: "Matching replay outputs does not establish sound methods or
  scientific validity" (`docs/known-limitations.md`).

The useful part for this program: AIPOCH's replay-vs-re-execution vocabulary
matches the distinction Sovereign Veritas and Sovereign Workbench draw between
a verified record and a verified outcome (EO-1), and is worth citing when that
distinction needs an outside reference — cite the tag, not the page.

## Provenance

Scan: ChatGPT (read-only, public sources, no repositories modified).
First draft and its source checks: a Claude session (Anthropic; the draft
named the model as Claude Fable 5), on the owner's direction, 2026-11-11.
Review, re-check against pinned git tags, and this correction: Claude
(Anthropic, Opus 5.5), on the owner's direction, 2026-11-11.
Human validation: not performed. Human review level: direction only — the
owner had not read this note at commit time. Human responsibility: Chad
Holland. Nothing here is independent validation of either item.

## Update 2026-12-25: post-merge re-check of the live sources (C-EXT)

Both sources are live pages, last checked here on 2026-11-11, so they were fetched again (C-EXT, live
sources; that rule was adopted on 2026-12-12, after this note merged). Nothing above this section is edited.
[`recheck.py`](intake_2026-11-11_recheck_2026-12-25/recheck.py) met 71/71 expectations and exited 0
([output](intake_2026-11-11_recheck_2026-12-25/recheck_output.txt)). With `--sabotage`, which flips one
negative control, it met 70/71 and exited 1
([output](intake_2026-11-11_recheck_2026-12-25/recheck_sabotage_output.txt)). The pinned `vacuity_lint`
found nothing vacuous in it ([output](intake_2026-11-11_recheck_2026-12-25/vacuity_lint_output.txt)).

**What failed (M8).**

- **The scan this note corrects is not in the record.** When this note merged, C-EXT already required
  outside text, AI-generated summaries included, to be kept verbatim with the sha256 of the text received.
  The intakes on either side did that ([2026-11-07 scan](../docs/external/chatgpt_research_scan_2026-11-07.md),
  PR #126; [2026-11-13 scan](../docs/external/chatgpt_research_scan_2026-11-13.txt), PR #134). This one did
  not, so the "Correction to the scan as received" above quotes a text no reader can check. It was not found
  in the repository files or in the issues and pull requests of that week, and could not be recovered in
  this session.
- **PR #133's description kept the verdict this note withdrew.** It still says the scan's "v1.2.1" and
  "CORE-Bench-Hard 36/37" were NOT CONFIRMED, and quotes a sentence that is in the `v1.0.6` README, not the
  `v1.2.1` one. The merged file and the review comment on the PR were right; the PR page was not. A dated
  correction now leads that description, with the original kept verbatim below it.
- **Item 1 states one comparison more broadly than its source.** Above: J-Lens classifiers had "worse raw
  classification accuracy than the linear probes". The article compares them with "three trained probes"
  (logistic regression, a linear SVM and a two-layer neural network, so not all linear), and its caption
  excepts one benchmark: "across the other benchmarks (apart from InjecAgent)". The inversion the note calls
  interesting stands; its scope is narrower than written.

**Item 1, re-checked.** The five claims above labelled "checked by the drafting session only" are each
supported by sentences found in the live article (expectations H03–H26 in the output): the setup (Rank 16,
alpha 32, Qwen2.5-7B-Instruct, eight named methods, 256 pairs from FIPI); the lowest attack success rate
"across 6 benchmarks" for the LLMail-fitted J-Lens selection, and the probes' better accuracy; "lower ASR
does not equate to 100% task completion" and the single-token repetition; "although one is FIPI's unseen
data itself"; and the privacy reason for withholding the dataset. The page's metadata gives `datePublished`
2026-11-09T05:34:19Z and `dateModified` 2026-11-30T19:45:32Z, so this is a later revision than the drafter
read. No copy of the earlier revision was kept, so whether it said the same is not checked.

In the code repository, `main` is still `c9ecf76`, and no surface checked carries a licence: no LICENSE,
LICENCE, COPYING or NOTICE file among its 78 files, no licence wording in `README.md` or `pyproject.toml`,
no SPDX header in any file, and none in the article. The commit behind the tag that the README's weights
download uses (`jlens-qwen25-7b-v1`, `652cb25`) has no licence file either; the release's zip was not
opened. The setup figures are also in the repository at `c9ecf76`: "8 ways of selecting training data from
FIPI", "fine-tune Qwen2.5-7B-Instruct on 256 pairs", and `"rank": 16`, `"alpha": 32`,
`"selected_pairs": 256` in `scripts/curation/configs/config_qwen7b.json`.

**Item 2, re-checked.** The tags have not moved (`v1.0.6` → `a6c6540`, `v1.2.1` → `a18fd48`), and every
quote above is still found at `v1.2.1`. The README changed two days after this note. At tag `v1.2.2`
(`dfb7b59`, committed 2026-11-13) the figure reads "**36/37** tasks correct (97.30%, including retests)",
the same result; "Received verification records describe the sender’s checks, not a rerun on this
computer." is gone, and by `v1.4.7` the README says only "Verification records describe the sender’s
checks."; and a new caveat says the scores "were not rerun for this release." The `docs/known-limitations.md`
sentence is still present at `v1.4.7` (`e7efccf`, committed 2026-12-22), the newest release tag on
2026-12-25. Quoting the earlier wording needs `v1.2.1`: the advice above to cite the tag, not the page, held.

**What this does not establish.** This is a same-vendor re-check: a Claude session checking a Claude
session's note (M10, C-INDEP), with expectations written after an exploratory pass in the same session
(C-EXPLORE). It reproduces nothing in either item. It shows only that the sources say what the note says
they say, as of 2026-12-25.

**Doors (M15).** An independent check of the Item 1 article claims and the AIPOCH pins by someone other
than Claude, from the sources and before reading this update. The 2026-11-11 scan text, kept verbatim with
its sha256, if a copy exists.

Provenance (M13): Claude (Anthropic, Opus 5.5), on the owner's direction, 2026-12-25 → human validation:
not performed → human editing/curation: direction only → human responsibility: Chad Holland. Review level:
direction only.
