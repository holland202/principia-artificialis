# PA-VGC-001: OpenAI says cosmic censorship fails. What is proved, and what is not?

**Status: Speculative, research intake. Nothing is registered, and the proof was NOT RUN here.** 2027-01-01. Read at commit [`a2bbc6f`](https://github.com/openai/math/tree/a2bbc6fd79ca59f967fa6599169d1e688ca75185) of OpenAI's repository. [Sources, times and hashes](external/PA_VGC_001_SOURCES_2027-01-01.md), [script](../experiments/pa_vgc_001/scan_lean.py), [output](../results/pa_vgc_001/scan.txt), [planted cases](../results/pa_vgc_001/selftest.txt), [the same with the search switched off](../results/pa_vgc_001/sabotage.txt).

**In short.** On December 31, 2026 OpenAI published six papers written by an internal model, 3521 pages in all. They say that gravitational waves in empty space can collapse into a singularity that is visible from far away. The starting data then no longer fix the future. If that is right, two conjectures of Roger Penrose fail in a common modern form.

The main theorem has a proof in Lean, a language in which a computer checks every step. Two outside reports say that the computer accepts it. We found nobody who works on gravity and has reviewed the papers, or has checked that the formal sentence means what the headline says. So the state on January 1 is: **machine-checked by report, not reviewed.**

## What is weak here, first

- **We did not run the proof.** One outside run took 1 h 17 min on 28 processor threads with 48 GB of memory. The workspace used here has 2 threads and 7 GB.
- **We did not read 3521 pages.** We read the abstracts, the introduction of paper I, the eight formal statements that OpenAI set up for checking, and passages found by searching.
- **The reader is an AI and no specialist in gravity.** The reading below is a first look and not the independent match that our [proof door](../METHOD_SWAY_DOOR_FORMAL_PROOF.md) asks for.
- **Our scan raised a false alarm at first.** It took a helper that OpenAI calls `admit` for the Lean command of that name. The pattern was repaired, and the case is now one of the planted ones.
- **A scan of text is weak evidence.** "No gap found" can also be true of a wrong proof.

## The post that set this off, line by line

Chad Holland shared a screenshot of a public LinkedIn post. Its author can't be seen in it. Its claims are given in our words.

| The post says | What the sources show |
|---|---|
| An AI claimed a result in pure mathematics, with no human authors | Right by OpenAI's own account: the papers name "OpenAI" as author, and its front page credits an unnamed internal model. OpenAI posed about 4,000 problems and decided which results were worth publishing. It published no summary of the model's reasoning for this family, so nobody outside can see how the result came about |
| It was posted on December 30 | One day off. The papers carry that date and were published on December 31 |
| Gravitational waves alone can form a naked singularity | That is the claim. But people had built such examples in empty space before ([2019](https://arxiv.org/abs/1912.08478) and [2022](https://arxiv.org/abs/2204.09891)), with limited smoothness. New would be smooth starting data, and a whole open set of them |
| Then both of Penrose's conjectures fail | It depends on the wording, see below |
| Einstein's equations stop fixing the future | Claimed for these starting data: one and the same start has a continuum of smooth futures. Inside the region that the start does determine, nothing is ambiguous |
| It is not verified yet, and anyone can check the Lean files | Right. The first outside reports came the next day |
| Until now, AI was a tool in human hands | Not right. The same collection already had 722 papers on [October 6, 2026](https://github.com/openai/math/blob/adc7f124/README.md), credited in the same way |
| Weeks of computing replace years of work | Not found. OpenAI gives an average of three hours of what it calls ChatGPT Pro thinking compute for most of the collection, and no figure for this family |

## What the checked sentence says

The main theorem is called `cosmicCensorship`. It stands in [lines 730 to 734 of its statement file](https://github.com/openai/math/blob/a2bbc6fd79ca59f967fa6599169d1e688ca75185/lean/ComparatorChallenges/CosmicCensorship.lean#L730-L734). In our words:

For every high enough order *j* there is a non-empty set of smooth starting data on ordinary space. The set is open when closeness is measured with *j* derivatives. Take any start from it, and the largest empty spacetime that this start determines. Then

1. every light ray and every falling path can be followed back in time for ever;
2. no event is hidden: each one can send a signal to some light ray that goes on for ever;
3. along each such ray, side rays that start late enough have only a finite length left, and this length approaches a limit;
4. at least one light ray and one falling path end after a finite time, with curvature beyond every bound;
5. the spacetime continues smoothly, and still empty, past an edge that the start does not control.

Points 2 to 4 stand for the failure of the weak conjecture (singularities are hidden), point 5 for that of the strong one (the start fixes the future).

**What this sentence leaves out.** Both outside reports cover this one only, out of eight.

| In the papers | In the main theorem | In others of the eight |
|---|---|---|
| The light reaches infinity, in every direction | No. Infinity does not occur in it; points 2 and 3 stand in for it | `fullyVisibleBranching` |
| One start, many different futures | No, only that a continuation exists | `fullyVisibleBranching`, `branchingThroughCreases` |
| No trapped surface | No | `fullyVisibleBranching` |
| Incoming waves make the collapse | No | `fullyVisibleBranching` |
| A black hole can form while the singularity stays visible | No | `twoThresholds` |
| How high *j* has to be | No number | No number |

So the checked sentence does say that empty space goes on smoothly beyond what the start controls. That it can go on in *many different* ways, which is the part that gets repeated, is in two other theorems. No outside report has covered those yet. Outside report 2 names the same gaps in its own notes: infinity, trapped regions and different continuations. It was done by Claude, like this page, so that is no second opinion.

## How close is "close"?

"Open" means that the collapse survives small changes of the starting data. What counts as small is measured with *j* derivatives, and the papers use very many. In the step that continues the solution, paper I gives as an example at least 6,000 derivatives for the inner part and at least 1,000 towards infinity (pages 38, 39 and 714). These are examples and not the fewest that would do.

With such a measure, a change can be tiny in height and still count as large, because it is rough. Paper I says itself that smoothness is part of the question: for an older model with matter, naked singularities are unstable in one class of changes and stable in a smoother one. So the claim is "very smooth small changes don't remove it", and not "no small change removes it".

## "Both conjectures fail": in which wording?

| Wording | What the papers claim |
|---|---|
| Weak: infinity is complete for a dense set of starts, in this measure | False |
| Weak, with a test by Christodoulou | Paper I says that its argument does not settle it |
| Strong: no smooth continuation for a dense set of starts, in this measure | False, for starts on ordinary space |
| Strong, near a rotating black hole with two ends | The same collection claims that it **holds** there ([family 264](https://github.com/openai/math/blob/a2bbc6fd79ca59f967fa6599169d1e688ca75185/CONTENTS.md?plain=1#L6638)). This is no contradiction: the two results are about different neighbourhoods |
| A [bet of 1997](https://www.preskill.caltech.edu/new_naked_bet.html) among three physicists: an open set of starts, and a light ray from infinity that can't be followed back for ever | The open set fits. The second half doesn't fit as it stands, because of point 1 above: every light ray can be followed back for ever. What arrives is light from places of ever larger curvature. This is our reading and not an expert's |

## Who has checked what, as of 2027-01-01

| Who | What | Result | Limits |
|---|---|---|---|
| OpenAI | its own proof | listed as formalized | its catalogue gives the review status as "unchecked" |
| [Outside report 1](https://github.com/DigitalMeatbag/cosmic-censorship-validation), with logs | the main theorem, unchanged, once, without network | accepted by two checkers, Lean's own and Nanoda | It says itself that it did not judge the definitions. It was prepared with ChatGPT, which comes from the same company as the proof |
| [Outside report 2](https://github.com/mischa-thisness/PhysProof/pull/120), an open pull request | the main theorem, moved to a newer Lean | says that Lean accepts it | 762 of 4295 files were changed on the way, 275 of them only in their imports. We found no log. The work was done by Claude, like this page |
| This page | text of the 4295 files behind the main theorem, 2410596 lines | no open gap, no axiom of its own | says nothing about right or wrong |
| People who work on gravity | | none found when we searched on 2027-01-01 | The papers were one day old |

We read the same bytes that report 1 checked: all five hashes agree, and so does the list of 4295 files.

In our labels: what we read in the files is VERIFIED FROM SOURCE, the two outside runs are CONTRIBUTOR REPORTED, our scan is SELF-TESTED, and the proof is NOT RUN here.

## Our draft rule, tried on this case

The [proof door](../METHOD_SWAY_DOOR_FORMAL_PROOF.md) says what a label FORMALLY VERIFIED would need. It is not adopted. Applied to the main theorem:

| Needed | Here |
|---|---|
| 1. A proof checker accepts it. Tool, versions, commit and command are on record | Yes, by report 1: Lean 4.34.1, libraries fixed in `lake-manifest.json`, commit `a2bbc6f`, `lake env comparator ComparatorChallenges/CosmicCensorship.json` |
| 2. The formal sentence is on record, and someone else than the author has checked that it says what the prose says | Half. The sentence is linked and pinned by its hash. We found nobody who knows the field and has checked the match |
| 3. Assumptions listed | Yes: three standard axioms are allowed, and the files add none |
| 4. Nothing claimed about measurements | Yes. The theorem is about equations and says nothing about real stars |
| 5. A false version of the sentence, refused by the same set-up | Not found. Report 1 shows that a small made-up file with a forbidden axiom is refused. That tests the tool and not this sentence |

**So the label would not be given yet, although the proof is accepted.** This is what the case is good for here. It keeps "the proof is right" apart from "the sentence means what we say". The papers, the definitions and the proof all come from one model. Only the checkers and Lean's shared library Mathlib do not (M10).

The second trigger of the door comes closest: an outside claim is presented as formally proved, while its formal sentence says something else. Here it says less than the headline, in the places listed above. Whether that counts is Chad Holland's decision. The door stays unadopted.

## What it means for our notes

Nothing changes. Notes [029](../research_notes/029_emergent_spacetime_reasoning.md), [032](../research_notes/032_emergent_gravity_reasoning.md), [035](../research_notes/035_holographic_reasoning_boundary.md), [036](../research_notes/036_reasoning_quantum_black_hole.md) and [040](../research_notes/040_holographic_ads_cft_thought.md) borrow words from gravity to talk about AI models. This result is about empty space in Einstein's theory, without quantum effects. It neither supports nor weakens them.

## Next, NOT RUN

1. Run the checker on the main theorem on a machine with enough memory. Expected: accepted.
2. Run it on a false version that claims the same for *every* start. Flat space refutes that version, because nothing collapses there. Expected: refused. This would close point 5 of the table above.
3. Run it on `fullyVisibleBranching`, the sentence with infinity and the many futures in it. Expected: accepted.
4. Ask someone who works on gravity, and for neither OpenAI nor Anthropic: do points 2 and 3 together say that the weak conjecture fails?

---
*Provenance (M13): Claude (Anthropic, Opus 5.6) looked up the sources and wrote the script and this page → human validation: not performed → human editing/curation: direction by Chad Edward Holland, 2027-01-01 → human responsibility: Chad Edward Holland. Review level: direction only. The papers, definitions and proofs are OpenAI's (Apache 2.0). Nothing of them is copied here.*
