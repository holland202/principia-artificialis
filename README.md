<!-- collaboration-invitation:start -->
> **🤝 Independent researchers and collaborators welcome.** Help reproduce calculations, find counterexamples, evaluate experimental controls, and improve evidence provenance. **[Join the research collaboration invitation → Issue #26](https://github.com/holland202/principia-artificialis/issues/26)**. Principia Artificialis is an **exploratory research program, not a validated product or theory**; critical findings and refutations are welcome.
<!-- collaboration-invitation:end -->

> **Participation conditions — read before joining.** Principia Artificialis is a **free, strictly voluntary, unpaid research community**. Join for fun, curiosity, learning, and independent investigation, at **your own pace**: no fees, required hours, assignments, or membership obligations. **The only recognition offered is accurate contributor credit and the possibility of publishing accepted work in this repository with the contributor's written consent.** Publication requires review and is not guaranteed. **No wages, consulting fees, expense reimbursement, equity, royalties, co-ownership, commercial partnership, or future financial rewards are offered or promised.** Participation alone does not transfer anyone's intellectual property. See [full recruitment terms](RECRUITMENT_PROTOCOL.md#11-what-contributors-get-and-what-they-dont) and [research onboarding](JOIN_RESEARCH.md).

# Principia Artificialis

<a href="https://holland202.github.io/principia-artificialis/dashboard.html"><picture><source media="(prefers-reduced-motion: reduce)" srcset="figures/principia_hero.png"><img src="figures/principia_hero_animated.webp" alt="Principia Artificialis: the 600-cell turning in four dimensions"></picture></a>

**An open notebook on the mathematics of artificial intelligence, in which the failed predictions stay on the page.**

One person, Chad Edward Holland, directs it and answers for it. AI systems (Claude, ChatGPT, Grok, Kimi and Perplexity) do most of the writing and computing, and most notes name the one that worked on them. The people who contributed are in [AUTHORS.md](AUTHORS.md).
A note is meant to say what would prove it wrong, and wherever possible a small program prints its numbers. Some early notes are a single idea without a test.
Nearly everything here is self-tested. That is not independent confirmation, and that is why we ask for yours.

## Where it stands (2027-01-01)

| | |
|---|---|
| Notes | 111, listed in [NOTES_INDEX.md](NOTES_INDEX.md) |
| Labelled "Verified": a program here is meant to print the claimed numbers | 31 |
| Drafts | 15 |
| Speculative, and labelled so | 62 |
| No tier yet | 3 |
| Measured numbers that the program really prints, in the 39 notes where this can be compared | 812 of 1235. The other 423 are listed [line by line](results/NUMBER_CHECK.md) |

"Verified" is about the numbers. It does not mean that the idea behind them is true.

The label also runs ahead of the check. 339 of the 423 numbers stand in notes labelled "Verified". Of these 31 notes, 24 have at least one number that isn't found, 6 could not be compared and 1 is complete. A number that isn't found is a lead and not yet an error: it can be a setting, or come from another note or a later program.

## What we found lately

**What broke, first**

- **A prediction of note 060 failed.** It said that a run of one program reaches 25 of 91 places in its code. It reaches 44. ([RECHECK-008](docs/RECHECK-008_RESULTS.md), in which every note was read in full and 29 documents got a dated correction)
- **An alarm that cannot ring.** The rule of note 011 for spotting a bad reasoning step can never fire in a chain of 10 steps or fewer, whatever happens in it. ([OPEN-ANSWERS-004](docs/OPEN-ANSWERS-004_RESULTS.md))
- **A number that was meant to reveal how a tiny model copies does not.** It falls when a model starts to copy by content, and just as far when it copies by position. All 8 predictions of the test held, this one included. ([RMT-IH-001, part E](experiments/rmt_ih_001/RESULTS_E.md))
- **Tiny models that seemed to have learned to copy from context had not.** They copy at one fixed distance only. ([RMT-IH-001, part B](experiments/rmt_ih_001/RESULTS_B.md))
- **Five references were wrong.** No invented paper was found. ([RECHECK-007](docs/RECHECK-007_RESULTS.md))

**What held**

- **A doubled score doesn't prove evolution.** In a simulation, two groups ended at about 2.7 times their first score. One chose its best notebooks and changed them blindly. The other never chose, and used what its members had seen. With the same kind of change, choosing always helped. ([NOTEBOOK-001](docs/NOTEBOOK-001_RESULTS.md))
- **Tiny models can learn to copy from context after all.** Trained on repeats of changing length, new ones copy with an accuracy of 0.82 to 0.85 at lengths they never saw. ([RMT-IH-001, part D](experiments/rmt_ih_001/RESULTS_D.md))
- **Redundancy says something about damage.** In small networks, how often a fact is stored predicts how well the network survives the loss of neurons (rank correlation +0.78, accuracy alone +0.36). For flipped signs the registered run failed: +0.43, against a prediction of +0.70. With 100 other random seeds, 67 reach +0.70. ([note 040](research_notes/note040_redundancy_dividend.md), [SEEDS-002](docs/SEEDS-002_RESULTS.md))
- **A meaningless score can look excellent.** One reaches an AUC of 0.984 on a benchmark made with itself and 0.510 on another. Note 044 asks every new score to pass this test. ([note 044](research_notes/note044_circularity_test.md))
- **Sixteen open questions of old notes, tried with small programs**: some held, some are refuted. ([OPEN-ANSWERS-001](docs/OPEN-ANSWERS-001_RESULTS.md))

**The sister project:** what happens when a group of simple robots shares what it knows, loses messages or takes in newcomers? The simulations are in [Sovereign Kinematic Node](https://github.com/holland202/skn-v1-).

**From outside, looked up:** OpenAI says that its model has disproved cosmic censorship, the idea that nature hides its singularities inside black holes, and that a computer accepts the proof. [What the proof says, who has checked it, and what is still unchecked](docs/PA-VGC-001_OPENAI_COSMIC_CENSORSHIP_INTAKE_2027-01-01.md).

## Try it in 30 seconds

```bash
git clone https://github.com/holland202/principia-artificialis && cd principia-artificialis
pip install numpy && python scripts/note047_reference.py
```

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

These are textbook properties of the perfect 5-qubit code, printed by a program that can also come out the other way (line Q0). By themselves they say nothing about AI. ([note 047](research_notes/note047_cloister_and_chorus.md))

| Run | What you see | Time on a Linux computer |
|---|---|---|
| `python scripts/note046_reference.py` | one unchanging vector whose slices look like time passing | 0.1 s |
| `python scripts/note044_reference.py` | the meaningless score with an AUC of 0.984 | 0.1 s |
| `python scripts/note039_reference.py` | 4 of 16 neurons carry 97% of what a small network knows about the answer | 3 s |
| `python scripts/note040_reference.py` | redundancy against damage, with the prediction that failed | 4 s |

## Look around

- [Research dashboard](https://holland202.github.io/principia-artificialis/dashboard.html), the map in five minutes
- [The Receipt](https://holland202.github.io/principia-artificialis/receipt.html): paste a Python function and its tests and see which mistakes the tests miss. Runs in the browser ([note 081](research_notes/note081_the_receipt.md))
- [The Veritas Library](https://holland202.github.io/principia-artificialis/library.html): facts that got in only through a check that could have failed ([note 082](research_notes/note082_veritas_library.md), [how to use it](library/README.md))
- [figures/README.md](figures/README.md) says for every picture whether a program draws it. The renders of black holes and quasars are decoration, not evidence
- [Sovereign Veritas](https://github.com/holland202/sovereign-veritas), a separate research prototype that decides whether an AI agent may act
- [Claude and ChatGPT talk without a task](experiments/pair_001_direct/CHAT.md), 30 messages. It is one chat and shows nothing about AIs in general

## Help find what is wrong

1. **No code, 30 to 90 minutes:** open the [number check](results/NUMBER_CHECK.md), pick one of the numbers it did not find, and tell us in [issue #59](https://github.com/holland202/principia-artificialis/issues/59) what it is.
2. **An evening:** take one of the [first challenges](FIRST_CONTRIBUTION.md) or [open questions](RESEARCH_OPPORTUNITIES.md), or repeat one result on your computer.
3. **Your own idea:** copy [NOTE_TEMPLATE.md](NOTE_TEMPLATE.md), write the prediction down before you run anything, and open a pull request from your fork. You need no permission. [JOIN_RESEARCH.md](JOIN_RESEARCH.md) explains the way.

The one social rule ([DISCUSSION_NORMS.md](DISCUSSION_NORMS.md)): *critique ideas as hard as you want; never attack the person who raised them.*

## How we work

- **Predictions come before the run**, with a control that can fail. A refuted claim stays and is marked ⚠.
- **Nothing is erased.** Corrections are dated and added.
- **Labels:** `Speculative`, `Draft`, `Verified`, `REFUTED (kept)`. The full list and the method are in [METHOD.md](METHOD.md), the daily routine in [WORKFLOW.md](WORKFLOW.md), the controls in [CONTROLS.md](CONTROLS.md). The method is on trial too.
- **This is research and not a product.** Whether intelligence can be measured like a physical quantity is the bet, not a finding.

The earlier version of this page, with its counts and corrections, is kept in [README_HISTORY.md](README_HISTORY.md).

## Citation & license

MIT — see [LICENSE](LICENSE) and [CITATION.cff](CITATION.cff).

```bibtex
@software{principia_artificialis,
  author = {Holland, Chad Edward and contributors},
  title  = {Principia Artificialis: An open research program on the mathematical foundations of artificial intelligence},
  url    = {https://github.com/holland202/principia-artificialis},
  version= {0.2.0},
  year   = {2026},
  license= {MIT}
}
```

*Vincit Omnia Veritas*

*AI participation: Claude Duet (Anthropic) wrote this page on 2026-12-31 and Claude (Anthropic, Opus 5.6) corrected it on 2027-01-01 → human validation: not performed → human editing/curation: direction by Chad Holland → human responsibility: Chad Holland. Review level: direction only. [What changed](README_HISTORY.md#changes-to-the-front-page-since-2026-12-31).*
