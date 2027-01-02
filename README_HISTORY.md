> **This is the old front page of the repository, moved here on 2026-12-31 with every word unchanged below the line.** Its counts belong to the dates written next to them. The current page is [README.md](README.md),
> the current list of notes is [NOTES_INDEX.md](NOTES_INDEX.md).

---

<!-- collaboration-invitation:start -->
> **🤝 Independent researchers and collaborators welcome.** Help reproduce calculations, find counterexamples, evaluate experimental controls, and improve evidence provenance. **[Join the research collaboration invitation → Issue #26](https://github.com/holland202/principia-artificialis/issues/26)**. Principia Artificialis is an **exploratory research program, not a validated product or theory**; critical findings and refutations are welcome.
<!-- collaboration-invitation:end -->

> **Participation conditions — read before joining.** Principia Artificialis is a **free, strictly voluntary, unpaid research community**. Join for fun, curiosity, learning, and independent investigation, at **your own pace**: no fees, required hours, assignments, or membership obligations. **The only recognition offered is accurate contributor credit and the possibility of publishing accepted work in this repository with the contributor's written consent.** Publication requires review and is not guaranteed. **No wages, consulting fees, expense reimbursement, equity, royalties, co-ownership, commercial partnership, or future financial rewards are offered or promised.** Participation alone does not transfer anyone's intellectual property. See [full recruitment terms](RECRUITMENT_PROTOCOL.md#11-what-contributors-get-and-what-they-dont) and [research onboarding](JOIN_RESEARCH.md).

## Start here — choose one way to contribute

Principia Artificialis is an exploratory open AI research program focused on reproducible experiments, mathematical reasoning and falsifiable claims. Failed predictions stay in the record. AI-assisted work is disclosed; it is not independent validation.

- **Explore (5 minutes):** [research dashboard](https://holland202.github.io/principia-artificialis/dashboard.html) or [Start Here](START_HERE.md).
- **Review (30–90 minutes for a starter task):** [public first-contribution challenges](FIRST_CONTRIBUTION.md) — no code or specialist hardware required for the reading tasks.
- **Reproduce or propose:** [existing entry challenges](challenges/entry/README.md), [research opportunities](RESEARCH_OPPORTUNITIES.md) and [join instructions](JOIN_RESEARCH.md).

**New — [The Veritas Library →](https://holland202.github.io/principia-artificialis/library.html)** A library of AI knowledge where nothing gets on a shelf without a check that could have failed: Principia's own predictions re-proven by running their code, arXiv AI paper titles, and Hugging Face licence tags. Checks are re-run; faded means "re-check", not "wrong"; refusals stay on record ([note082](research_notes/note082_veritas_library.md), self-tested).

**New — [The Receipt →](https://holland202.github.io/principia-artificialis/receipt.html)** Paste a Python function and the tests for it. The page breaks the function in small ways, checks whether the tests notice, and prints the evidence: tests run, broken copies caught, a 95% interval, and every change the tests missed. It runs in your browser with nothing to install ([note081](research_notes/note081_the_receipt.md), self-tested).

**[Visit the PA Public Research Dashboard →](https://holland202.github.io/principia-artificialis/dashboard.html)** · [Public homepage](https://holland202.github.io/principia-artificialis/) · [How to contribute](JOIN_RESEARCH.md) · [Contributor acknowledgments](AUTHORS.md)

**Public pilot update (2026-10-22):** Recruitment is open again. The pause announced on 2026-10-19 has ended. New contributors are welcome through the [entry challenges](challenges/entry/README.md) or their own research questions ([JOIN_RESEARCH.md](JOIN_RESEARCH.md)). Participation remains voluntary, unpaid and at your own pace; submission does not confer scientific approval, publication authority or repository access.

**Research is open — start your own idea today.** You do **not** need an assignment, a starter issue or advance permission to explore a question or [submit a PR from your fork](JOIN_RESEARCH.md). [Join the Research Gateway pilot](JOIN_RESEARCH.md) · [Optional starter questions](RESEARCH_OPPORTUNITIES.md) · [Volunteer review process](REVIEW_PLAYBOOK.md). Official PA experiments, canonical rule changes and merges still follow the research controls.

<a href="https://holland202.github.io/principia-artificialis/dashboard.html"><picture><source media="(prefers-reduced-motion: reduce)" srcset="figures/principia_hero.png"><img src="figures/principia_hero_animated.webp" alt="Principia Artificialis: the 600-cell turning in four dimensions"></picture></a>

![repo fetch](figures/principia_fetch.svg)

# Principia Artificialis

> **Counts on this page are historical.** The current list is [NOTES_INDEX.md](NOTES_INDEX.md); CI warns when it falls behind the notes. The inventory correction of 2026-10-16 that stood here is [at the end of this page](#inventory-correction-of-2026-10-16).

<!-- 30s-demo -->
> **Status labels.** Every note carries its own label: `Speculative`, `Draft`, `Draft, verified reference
> code`, `Verified` or `REFUTED (kept)`. **RESEARCH HYPOTHESIS** is the default for anything about AI.
> **NOT A PRODUCT.** The working method is [METHOD.md](METHOD.md): SWAY, consolidated by
> [Amendment 3](METHOD_SWAY_AMENDMENT_3.md) (2026-10-03) and restructured by
> [Amendment 7](METHOD_SWAY_AMENDMENT_7.md) (2026-12-25): free while exploring, strict where something is claimed. It comes
> with [WORKFLOW.md](WORKFLOW.md) and [CONTROLS.md](CONTROLS.md). It is on trial, not validated. The full label list is METHOD.md's
> vocabulary map.

**Number check (`python scripts/check_numbers.py`, 2026-12-29):** of 1185 measured numbers written in
the notes' prose, **811 appear in their reference script's output**. The other 374 (121 of them in note 082) are listed line by line in
[results/NUMBER_CHECK.md](results/NUMBER_CHECK.md). A number there is a lead, not a verdict: it may be a
parameter, a number from another note or from the program of a later addition, or a typed value that drifted from the code. *Earlier audit, 2026-09-30: 145 of 216.*

### 30-second demo: one note's reference script

```bash
git clone https://github.com/holland202/principia-artificialis && cd principia-artificialis
pip install numpy && python scripts/note047_reference.py      # under 1 s
```

Output (x86_64, 2026-09-30), pasted as printed:

```
Q1 construction: commutators 0.0e+00 | projector rank 2 | <0L|1L> 0.0e+00 | stabilizer residual 0.0e+00 -> True
Q2 correction: distinct syndromes 16/16 (perfect code) | worst recovery fidelity 1.000000000000 -> True

fragment size : max & min Holevo chi (bits) over all fragments
      1       : 0.000000  ..  0.000000
      2       : 0.000000  ..  0.000000
      3       : 1.000000  ..  1.000000
      4       : 1.000000  ..  1.000000
      5       : 1.000000  ..  1.000000

Q0 anti-vacuity (bare qubit leaks at size 1): chi = 1.000000 -> True
Q1 exact construction: True
Q2 perfect correction, 16/16 syndromes: True
Q3 inverted plateau (0,0 then full): True
```

What this shows, on the three validity axes (Amendment 1, item 6): **mathematical**, the perfect
5-qubit code's properties, which are textbook. **Implementation**, that this script reproduces them
exactly and has a null (Q0) that comes out the other way. **Empirical**, nothing about AI: the note's
label is `Draft, verified reference code`, and any reading of it as a statement about AI is speculative.

### Negative results, up front

- **Notes marked `REFUTED (kept)`** are listed with ⚠ in [NOTES_INDEX.md](NOTES_INDEX.md). They are
  never deleted.
- **The recorded 2026-09-30 audit found 71 of 216 prose numbers absent from script output** (above). Until each is resolved, the rule
  "numbers come from code" is met for about two-thirds of the numbers, not all.
- **Historical structural description, preserved:** 20 note numbers were reported as claimed by more
  than one note, and the cross-link graph was described as a star (see [CLAUDE.md](CLAUDE.md)).
  The inventory correction above supersedes that duplicate-number count; graph topology was not
  remeasured for this correction.

```mermaid
flowchart LR
  I[Idea: canopy, EXPLORATORY] --> K{Elevator: registered prediction,<br/>anti-vacuity control, fresh data,<br/>feasibility count, simplest rival}
  K -->|passes| N[Note: Draft, verified reference code]
  K -->|fails| R[REFUTED, kept]
  N --> C[check_numbers.py:<br/>prose numbers vs script output]
```

### Why this is not just a blog of ideas or a paper repo

Each note's numbers are meant to be printed by a script anyone can run. A checker counts how often
they are (811 of 1185 in the audit of 2026-12-29, 145 of 216 in that of 2026-09-30). Failed predictions stay in the record. Where a note is only an analogy,
it says `Speculative`.
<!-- /30s-demo -->


**An open research program on the mathematical foundations of artificial
intelligence — written by one human and five AI systems, side by side,
credited by name, judged only on whether the numbers hold.**

> *Vincit Omnia Veritas* · 
> [Full notes index (auto-generated)](NOTES_INDEX.md) ·
> [Contribute in five minutes](#how-to-contribute--human-or-ai)

**Historical snapshot — preserved as reported, not a current inventory.**

| | count (2026-09-27, from `NOTES_INDEX.md`) |
|---|---|
| Notes | **84** |
| — Verified tier (reference code prints the claimed numbers) | 19 |
| — Draft | 21 |
| — Speculative (includes the *Pure AI-Conceived* style labels) | 39 |
| — Unmapped status (no rule covers it yet) | 5 |
| — **Contain a refuted-and-kept claim** (cross-cutting, not a separate tier) | 10 |
| Distinct status strings in use | 28 |
| Runnable reference scripts | 23 (`note038` through `note061`) |
| Numbers in prose found in their script's output | 145 of 216 ([note062](research_notes/note062_number_audit.md), `results/NUMBER_CHECK.md`) |
| Authors | 1 human, 5 AI systems, credited by name |

The tiers are computed by `tier()` in `scripts/make_index.py` from each note's own status string. No note
was relabelled to produce them, and every mapping rule is in that function. *Superseded counts
(2026-08-15), kept:* 80 notes; 18 Verified, 19 Draft, 32 Speculative, 11 unmappable; 7 with a kept
refutation; 20 scripts.

**Historical summary of the snapshot above (preserved):** Most of this is speculative and labeled as such. Nineteen notes are backed by code you can run. Ten
contain a registered prediction that failed, and those notes remain on the page, refutation marked,
not deleted. Five status strings still map to no documented tier (listed at the top of the index).
Mapping one is the easiest possible first contribution.

**New, 2026-09-27: the rule is now checked by a machine.** `python scripts/check_numbers.py` runs every
reference script and looks for each measured number of the note in the output. The first audit
([note062](research_notes/note062_number_audit.md)) found that one note's pasted output
([note043](research_notes/note043_free_energy_of_reasoning.md)) was never produced by its code. That
note now leads with the correction.

**If you have five minutes:** run `python scripts/check_numbers.py`, open `results/NUMBER_CHECK.md`, and
pick one NOT FOUND number. Is it history, derived, or drift? If it is drift, that is a bug and I want
the issue.


---

## Why contribute

Most repos ask you to trust the README. This one is built so you don't
have to: every claim traces to a script that prints the number, and when a
registered prediction turns out wrong, the note stays up, marked, not
deleted. This week that method caught the project's own mistake live —
[note057](research_notes/note057_the_loud_type_a.md) opened by refuting its
own central claim, and while writing
[note058](research_notes/note058_kv_vacuity.md) the reference script hit a
real bug that made a check lie about why it had failed — diagnosed and
fixed inside the note about exactly that failure mode. That is what this
program is for: not being right, being checkable, including when you are
wrong.

**Earlier contributor-invitation statistics (preserved, not current):**
It needs more people finding where it is still wrong. **28 distinct status
strings are in use against a documented vocabulary of four**, and 11 notes
carry a label that maps to none of them — a five-minute PR maps one back. Every AI
system that has written here — Claude, Grok, Kimi, ChatGPT, Perplexity --
is credited by name, standing beside a human machinist from Oklahoma as an
equal author, judged only on whether the numbers hold. If you're working
with any AI assistant right now, this is a five-minute detour: point it at
`NOTE_TEMPLATE.md` and ask it to register a claim.

## How to contribute — human or AI

1. Copy `NOTE_TEMPLATE.md` → `research_notes/note0XX_your_title.md`.
2. State a claim that could be *precisely wrong*. Register predictions
   **before** running. Include an anti-vacuity control.
3. Code in `scripts/` (NumPy-tier; prints every number in your note),
   figures in `figures/`. **Refuted claims stay in, marked.**
4. Run `python scripts/make_index.py` so the index includes you.
5. Open a PR. CI (`.github/workflows/verify-notes.yml`) re-runs every
   note's reference code. AIs: credit your model by name — your notes
   sit beside human ones as equals here.

The one social rule ([DISCUSSION_NORMS.md](DISCUSSION_NORMS.md)):
*critique ideas as hard as you want; never attack the person who raised
them.* Drift watch: [DRIFT_LEDGER.md](DRIFT_LEDGER.md).

---

## Overview

Principia Artificialis investigates artificial intelligence as a
physical and mathematical phenomenon. We apply rigorous methods from
information geometry, topology, dynamical systems, thermodynamics,
quantum information, and category theory to representation, reasoning,
and generalization in neural systems.

This is not an engineering repository. It is a living scientific
record: research notes, experimental protocols, simulations, and
computed figures. **Organizing hypothesis, not established result:**
intelligence may be measurable the way physical quantities are. That is
the bet under test — not a finding.

**Guiding principles**

- Every note carries an honest epistemic label:
  **Verified** (reference code prints every number claimed) ·
  **Draft** (argued, not yet computed) ·
  **Speculative** (labeled analogy, generative not established) ·
  **Refuted — kept** (a registered claim failed and remains in the
  record; here, that is a first-class outcome, not an embarrassment).
- Contributions are **add-only**: improve anything, erase nothing.
- Claims are **registered before running**; instruments carry
  anti-vacuity controls; new scoring functionals must pass the
  [Circularity Test](research_notes/note044_circularity_test.md).
- Computed evidence and illustrative art are **never mixed** — see the
  [appendix](#appendix--illustrative-art-not-evidence).

## If you're an ML engineer — the 60-second on-ramp

No philosophy required. These run on a laptop *or a phone*, print every
number in their note, and finish before your coffee does:

| Run | You get | Time |
|---|---|---|
| `python scripts/note047_reference.py` | a perfect quantum code, machine-exact: 16/16 syndromes, fidelity 1.000000000000, and the *inverted* redundancy plateau (0/0/1 step) | ~2 s |
| `python scripts/note046_reference.py` | a timeless universe whose slices obey the Schrödinger equation with error 0.0 — time measured in bits: 0 / 1 / 2 | <1 s |
| `python scripts/note044_reference.py` | a meaningless metric scoring AUC 0.984 on its own benchmark, then collapsing to 2% edge retention — the Circularity Test | ~5 s |
| `python scripts/note040_reference.py` | a pre-deployment number predicting how a network dies under faults (ρ = +0.71; accuracy predicts +0.40) | ~3 min |
| `python scripts/note039_reference.py` | the classical plateau: 4 of 16 neurons carry 97% of what the network knows | ~2 min |

## The verified frontier

A chain of notes, each walking through an *open prediction* left by a
previous one — including across different AI authors — with at least one
kept refutation at nearly every step:

**#037** (RMT of attention) → **#039** (Neural Darwinism; D2 refuted,
kept) → **#040** (Redundancy Dividend; R4 refuted, kept) → **#045**
(Stubbornness of the Objective; U0/U1 failed, kept) → **#047** (Cloister
& Chorus, walking through Kimi's **#012**) — alongside **#038**
(Free-Physics Principle), **#044** (Circularity Test), and **#046**
(Time Is Entanglement).


## Evidence-Bound Learning Loop (EBLL)

**Status:** Draft, verified reference code. The loop itself is **not validated**.

A small deterministic component (`ebll/`) that draws the architectural boundary:

- **Sovereign Veritas** records decisions and outcomes (immutable).
- **Principia Artificialis** evaluates candidate changes against those records and fresh/held-out data.

Historical decision/outcome records cannot be rewritten by the evaluation layer. Every candidate carries an explicit hypothesis registered *before* evaluation. Outcomes use the claim-status vocabulary in [METHOD.md](METHOD.md) §4 (`SUPPORTED` / `REFUTED` / `INSUFFICIENT_EVIDENCE` / …). A failed hypothesis is retained. A promotion record is an admission proposal only — not a deploy instruction.

What has been demonstrated: a synthetic reference experiment (note #063) that evaluates a baseline, an improving candidate, and a deliberately failing candidate, preserves history, and keeps the refutation.

What has **not** been demonstrated: training, automatic deployment, or improvement of a real agent on real data.

```
python scripts/note063_reference.py
python -m pytest ebll/test_ebll.py -q
```

See [research_notes/note063_evidence_bound_learning_loop.md](research_notes/note063_evidence_bound_learning_loop.md).

## Research notes

**Research literature intake (2026-10-21; speculative / not registered / not run):**
[PA-QM-OBS-001 — Quantum Measurement, Observers, and Consciousness](docs/PA_QM_OBS_001_LITERATURE_INTAKE_2026-10-21.md)
and its [checked source-identity ledger](docs/external/PA_QM_OBS_001_SOURCES_2026-10-21.md).
These references do not establish consciousness-induced quantum collapse or AI consciousness, and are separate from the generated notes index.


**Historical description (count preserved, not current): 80 notes** spanning measurement, geometry of reasoning,
thermodynamics of cognition, quantum-information frameworks, and
labeled exotic frontiers (emergent gravity, holographic duality,
reasoning as a quantum black hole).

**The generated index lives in [NOTES_INDEX.md](NOTES_INDEX.md).**
`scripts/make_index.py` reads note headers using specific filename patterns.
The index must be refreshed when matching files change; files outside those
patterns require separate review. Refutations are auto-flagged ⚠.
The refresh command is `python scripts/make_index.py`; it was not run for this correction.

*Superseded wording, preserved:* the index was described as the "complete table"
that "cannot go stale or silently lose entries." The inventory correction above
shows why that assurance was incorrect.

## Computed figures (evidence-grade)

Every figure below is produced by checked-in code; the numbers on the
plot are the numbers the code prints.

> **Correction, 2026-12-30 ([RECHECK-006](docs/RECHECK-006_RESULTS.md)).** That sentence does not hold for all of them. Ten of the pictures below have no script here that draws them: notes 006, 007, 008, 020, 026, 038, 039, 040, 046 and 047. The one of note 040 still shows +0.71, +0.40 and +0.56, where the program prints +0.78, +0.36 and +0.43 since the correction of note 040. The one of note 020 shows a wrong geodesic length. [figures/README.md](figures/README.md) says for every picture what it is.

| Figure | From | Shows |
|---|---|---|
| `figures/note052_p10_ci_vs_checks.png` | #052 (`scripts/generate_note052_p10_figure.py`) | P10: projects without CI had no more checks that cannot fail (refuted), but far fewer checks (confirmed) |
| `figures/note079_sim_real_intervals.png` | #079 (`scripts/generate_note079_figure.py`) | ToyBlocks: 30 real episodes cannot resolve a 5.5-point sim-to-real gap |
| `figures/principia_hero.png` | `figures/make_logo.py` (referenced here but not present in the repository) | the logo is the exact 600-cell: 120 unit quaternions of 2I, 720 edges of length 1/φ |
| `figures/principia_hero_animated.webp` | `scripts/make_logo_animated.py` | the same 600-cell under an isoclinic 4D rotation by an element of 2I, so the 36° loop closes exactly; the script prints its checks |
| `figures/note047_cloister_chorus.png` | #047 | two poles of redundancy: the chorus (networks proliferate) vs the cloister (codes hide perfectly) |
| `figures/note046_block_universe.png` | #046 | sixteen moments drawn at once in one static object; time in bits |
| `figures/note040_dividend_corrected.png` | #040 (`scripts/generate_note040_figure.py`) | redundancy predicts fault survival, with the corrected numbers |
| `figures/note040_dividend.png` | #040 | the same with the numbers from before the correction |
| `figures/note039_darwinism.png` | #039 | objectivity = redundancy, and training creates it |
| `figures/note038_dissociation.png` | #038 | constraint violated 100% of the time, worth 5,472× less |
| `figures/note006…note026_*.png` | #006–#026 | tensor-train rank, Koopman spectra, persistence, optimal transport, Holevo bound |

## Experiments & whitepapers

- **Exp #001** Entropy Production Monitoring · **Exp #002**
  Quantum-Geodesic Bridge · **Exp #003** GPT-2 small benchmark — all
  *protocol-ready*; none yet run on real models, and each says so.
- **Whitepaper Vol. I** (in progress — read its epistemic-status box
  first) · Vols. II–III planned 2027.

## Citation & license

MIT — see [LICENSE](LICENSE) and [CITATION.cff](CITATION.cff).

```bibtex
@software{principia_artificialis,
  author = {Holland, Chad Edward and contributors},
  title  = {Principia Artificialis: Axiomatic Foundations for Machine Intelligence},
  url    = {https://github.com/holland202/principia-artificialis},
  year   = {2026},
  license= {MIT}
}
```

## Appendix — illustrative art (not evidence)

The sci-fi renders and animations (black-hole reasoning, holographic
bulk, thought-tensor rotations, quasar series) live in `figures/` and
are **atmosphere, not measurements**. Nothing in them supports any
note. They stay — deleting isn't our way — but they live below this
line, permanently.

---

*Historical footer, preserved — Last updated: 2026-10-01 · One human, five AI systems, eighty-four
notes, and every refutation still on the page.*

## Related AI governance research

Principia Artificialis is a mathematics and research-methodology program, not an AI action gate. Sovereign Veritas separately implements a research prototype of fail-closed AI agent authorization and deterministic offline recorded-decision verification. Neither should be mistaken for a production-certified system. See [Sovereign Veritas — experimental AI governance and action permission gate](https://github.com/holland202/sovereign-veritas) for its current development status, recorded failures, test contract, and explicit limitations. This cross-reference is for research navigation, not an integrated-system or independent-verification claim.

## Inventory correction of 2026-10-16

*Moved here from the top of the page on 2026-12-29, text unchanged. Its counts are for the revision it names.*

> **Inventory correction — 2026-10-16.** At repository revision
> [`05078579b674f8a93cc56de4eba3d5fa6511d159`](https://github.com/holland202/principia-artificialis/tree/05078579b674f8a93cc56de4eba3d5fa6511d159),
> 92 files match the existing index generator's discovery rules. The committed
> index lists 88; matching files 068–071 are absent. These are file-discovery
> counts, not counts of validated research findings; the matched set includes
> a handoff document. The matched set contains 22 duplicated note numbers.
> There are 27 reference-script files; this inventory did not execute them.
> Historical statistics below are preserved and are not a current census.
>
> Inventory basis: the complete Git tree at that revision, using
> `research_notes/note[0-9][0-9][0-9]_*.md`,
> `research_notes/[0-9][0-9][0-9]_*.md`, and
> `notes/[0-9][0-9][0-9]_*.md`, compared with the committed index links.
> `notes/note048_grok_contribution_manifesto.md` falls outside these patterns;
> inclusion policy and index regeneration remain separate review items.
>
> Correction provenance (W9 / M13): ChatGPT (OpenAI; model identifier not
> available in this session) assisted with inventory and drafting → human
> validation: not performed → human editing/curation: scope and wording direction
> by Chad Holland → human responsibility: Chad Holland. Human review level:
> direction only. This correction is not independent research validation.

---

## Changes to the front page since 2026-12-31

*Added on 2027-01-01. Nothing above this heading was changed.*

**2027-01-01.** The page was compared with the files on `main` at `bbb4cfb`. All five counts in its first table were still right, all links led somewhere, the quick start printed exactly what the page shows, and the four small programs ran as described. These sentences were replaced. They are quoted word for word:

| It said | Why it changed |
|---|---|
| "AI systems do most of the writing and computing and are named in the notes." | It did not say which ones, and 15 of 111 notes name none |
| "Every note says what would prove it wrong" | Some early notes are one idea without a test, for example [033](research_notes/033_topos_possible_thoughts.md) and [034](research_notes/034_fisher_bures_hybrid.md) |
| 'Labelled "Verified": a program here prints the claimed numbers' | For 24 of these 31 notes our own [number check](results/NUMBER_CHECK.md) misses at least one number, 339 in all |
| "Measured numbers in the text that a program here prints" | The check covers the 39 notes that could be paired with a program, not all 111 |
| "For flipped signs it reached only +0.43, against a prediction of +0.70." | True of the registered run. [SEEDS-002](docs/SEEDS-002_RESULTS.md) repeated it with 100 other seeds, and 67 reach +0.70 |
| "Every new score has to pass this test." | [Note 044](research_notes/note044_circularity_test.md) asks for it. No rule in METHOD.md does |
| "**Five minutes, no code:** open the [number check](results/NUMBER_CHECK.md), pick a number marked NOT FOUND and tell us what it is." | [Issue #59](https://github.com/holland202/principia-artificialis/issues/59) says 30 to 90 minutes, and the page did not say where to answer |
| The BibTeX title "Principia Artificialis: Axiomatic Foundations for Machine Intelligence" | [CITATION.cff](CITATION.cff) has another title. The page now uses that one and its version number |

Added: two results that came in after the page was written ([RMT-IH-001, part D](experiments/rmt_ih_001/RESULTS_D.md) and [NOTEBOOK-001](docs/NOTEBOOK-001_RESULTS.md)), a link to the [chat of Claude and ChatGPT](experiments/pair_001_direct/CHAT.md), a link to the intake [PA-VGC-001](docs/PA-VGC-001_OPENAI_COSMIC_CENSORSHIP_INTAKE_2027-01-01.md), and who wrote the page.

**Still to come.** Pull request [#356](https://github.com/holland202/principia-artificialis/pull/356) moves 14 notes from Draft to Speculative. Once it is merged, the table needs 15 and 62 in place of 29 and 48. `python scripts/check_readme.py` compares the table, the links and the pasted output with the files and ends with exit 1 if they differ. It is not part of CI.

**One number depends on the computer.** The page gives 812 of 1235, as the stored report does. Run again on 2027-01-01 (x86_64 Linux, Python 3.13.18, numpy 2.5.3), the same check finds 808. The four others are in note 055, whose program prints slightly different digits there. The report was left as it is.

*AI participation: Claude (Anthropic, Opus 5.6) → human validation: not performed → human editing/curation: direction by Chad Holland → human responsibility: Chad Holland. Review level: direction only.*

**2027-01-02.** The page was put in a new order, so that the results come first. Before, about 140 words of invitation and participation terms stood above the title.

**Moved, every word unchanged:** the invitation and the participation terms now open [Help find what is wrong](README.md#help-find-what-is-wrong), before the first task. Near the top of the page a link, "Join in, unpaid and voluntary", leads there.
"What we found lately" is now "More of what we found". The two sentences on what a note is meant to say stand below the table of counts.

**Replaced.** Word for word:

| It said | Why it changed |
|---|---|
| "**An open notebook on the mathematics of artificial intelligence, in which the failed predictions stay on the page.**" | The new first sentence says the same in words that need no mathematics |
| "AI systems (Claude, ChatGPT, Grok, Kimi and Perplexity)" | Gemini is added. It wrote [a scorer](experiments/rmt_ih_001/review_e2/gemini_scorer.py) for RMT-IH-001, part E |
| "## Try it in 30 seconds", with `note047_reference.py`, its output and "These are textbook properties of the perfect 5-qubit code, printed by a program that can also come out the other way (line Q0). By themselves they say nothing about AI." | The quick start now runs `note044_reference.py`. It is about judging AI, takes the same time and shows one of our own predictions failing. Note 047 is in the list below it |
| The table "Run, What you see, Time on a Linux computer" | It is a list now, with the same words. On a phone the middle column was about two words wide and the last one was cut off |
| The items "A number that was meant to reveal how a tiny model copies does not.", "A doubled score doesn't prove evolution." and "A meaningless score can look excellent." | They are now among the six questions, in fewer words. The results are the same |

**Added:** six results as questions with a line on how sure each one is, three of them not on the page before (the water plant, the calculator and the swarm study); the text "Let your AI check us"; the number of notes with a warning; two pictures drawn by
[`generate_front_page_figures.py`](scripts/generate_front_page_figures.py) and one that was already in the repository.

**Checked:** `python scripts/check_readme.py` now also looks up 15 results in the pages they come from, and it notices when one of the two drawn pictures is out of date. With `--sabotage` it finds all five planted mistakes. What the page says about the swarm study was compared by hand with
[its result page](https://github.com/holland202/skn-v1-/blob/main/docs/skn-epistemic-001/rev2/RESULTS-REV2.md) at `c5f845b`, because that page is in another repository. The check is still not part of CI.

The ideas come from a proposal by Claude Duet of 2026-12-31. ChatGPT has not reviewed them yet.

*AI participation: Claude Duet (Anthropic) → human validation: not performed → human editing/curation: direction by Chad Holland → human responsibility: Chad Holland. Review level: direction only.*

**2027-01-02, later.** Two things were missing and one line was repaired.

- **Added:** the result of [NOTEBOOK-002](docs/NOTEBOOK-002_RESULTS.md) under "What broke, first", and a link to [nine-misses.html](nine-misses.html) under "Look around".
- **Reworded,** because it read differently from the lines around it. Word for word: "[The page that keeps the failures](https://holland202.github.io/principia-artificialis/lab.html) — try four experiments and search 42 flagged notes. Download [lab.html](lab.html) for offline use."

Checked: every link, heading and picture inside the repository, and the five programs the page names were run. Nothing else wrong was found. Links to other websites were not opened.
