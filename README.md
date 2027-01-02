# Principia Artificialis

<p align="center"><a href="https://holland202.github.io/principia-artificialis/dashboard.html"><picture><source media="(prefers-reduced-motion: reduce)" srcset="figures/principia_hero.png"><img src="figures/principia_hero_animated.webp" width="560" alt="Principia Artificialis: the 600-cell turning in four dimensions"></picture></a></p>

**We test ideas about how AI works. The predictions that fail stay on the page.**

One person, Chad Edward Holland, directs it and answers for it. AI systems (Claude, ChatGPT, Grok, Kimi, Perplexity and Gemini) do most of the writing and computing, and most notes name the one that worked on them. The people who contributed are in [AUTHORS.md](AUTHORS.md).
Nearly everything here is self-tested. That is not independent confirmation, and that is why we ask for yours.

[Six questions](#six-questions-and-what-came-out) · [Try it in one minute](#try-it-in-one-minute) · [Let your AI check us](#let-your-ai-check-us) · [Join in, unpaid and voluntary](#help-find-what-is-wrong)

<p align="center"><img src="figures/note_labels.png" width="560" alt="111 squares, one for each note, sorted by label: 31 verified, 15 draft, 62 speculative, 3 without a label. 42 squares carry a warning mark, and 21 of those are among the verified ones."></p>

## Six questions, and what came out

**Can a score that means nothing look excellent?** Yes. One gets 0.984 on a test that was built around it, and 0.510 on a different one. 1 is perfect and 0.5 is a coin toss.<br>
*How sure:* made-up data, and a program you can run in a second ([note 044](research_notes/note044_circularity_test.md)).

**Can a water plant tell live sensors from a recording that an intruder plays back?** For part of its sensors. It moves the speed of its pumps by a secret 1% every few minutes and looks for the echo. 98 of 137,648 recorded days still passed as live, and no tank level could be proven live at all.<br>
*How sure:* a simulated plant. 8 of our 14 predictions were wrong ([PA-REPLAY-001](docs/PA-REPLAY-001_RESULTS.md)).

![Left: the flow of a pump follows today's secret nudges, agreement 0.97. Right: a recording from last week does not, agreement -0.02.](results/PA-REPLAY-001/live_and_recorded.png)

**Does a calculator help a small language model with school maths?** A little. It gets 29.2% right instead of 26.8%, on 600 questions.<br>
*How sure:* one small model. The interval for the gain runs from -0.2 to +4.8 points ([CALC-001](docs/CALC-001_RESULTS.md)).

**Can a falling number inside a tiny model tell how it learned to copy?** Not by the fall alone. The number falls when the model starts to copy by content, and about as far when it only copies by position.<br>
*How sure:* 18 tiny models. All 8 predictions held, this one included ([RMT-IH-001, part E](experiments/rmt_ih_001/RESULTS_E.md)).

**Does a doubled score prove that a group has evolved?** No. Two groups kept notebooks, and both ended at about 2.7 times their first score. One chose its best notebooks and changed them blindly. The other never chose, and used what its members had seen.<br>
*How sure:* 200 simulated worlds. 6 of 7 predictions held ([NOTEBOOK-001](docs/NOTEBOOK-001_RESULTS.md)).

**Whom should a newcomer in a team believe?** Go where the highest claim is, but measure there again. That was clearly better than believing the number.<br>
*How sure:* 4,000 simulated worlds, with a 3% chance that a reading is wrong. 2 of the study's 14 answers stayed undecided ([SKN-EPISTEMIC-001](https://github.com/holland202/skn-v1-/blob/main/docs/skn-epistemic-001/rev2/RESULTS-REV2.md), in the sister project).

## Try it in one minute

```bash
git clone https://github.com/holland202/principia-artificialis && cd principia-artificialis
pip install numpy && python scripts/note044_reference.py
```

```
junk functional, SELF-generated benchmark : AUC = 0.984
junk functional, TRANSFER benchmark       : AUC = 0.510
edge retained under mechanism transfer    : 2%

C1 meaningless metric scores 'perfectly' on its own benchmark (>=0.99): False
C2 same metric collapses off-mechanism (<=0.65): True
C3 circularity verdict (edge kept 2% < 40%): True

PROTOCOL for any in-repo functional (incl. FER, #043): report AUC on (i) its own
synthetic benchmark, (ii) a transfer benchmark with a different failure mechanism,
(iii) real model outputs. Only (ii) and (iii) carry information. Edge-retention >= 80%
is the registered bar for a non-circular claim.
```

**Look at line C1.** We had predicted that the meaningless score would reach at least 0.99 on its own test. It didn't, so that prediction failed, and it stays. The other two held. ([note 044](research_notes/note044_circularity_test.md))

<p align="center"><img src="figures/note044_empty_score.png" width="560" alt="Two bars. On a test built around the score it gets 0.984. On a different test it gets 0.510, where 0.5 is a coin toss."></p>

Four more programs, with the time each one takes on a Linux computer:

- `python scripts/note047_reference.py` (0.1 s): a textbook quantum code: any two of its five parts tell nothing about the secret, any three tell all of it. By itself this says nothing about AI ([note 047](research_notes/note047_cloister_and_chorus.md))
- `python scripts/note046_reference.py` (0.1 s): one unchanging vector whose slices look like time passing
- `python scripts/note039_reference.py` (3 s): 4 of 16 neurons carry 97% of what a small network knows about the answer
- `python scripts/note040_reference.py` (4 s): redundancy against damage, with the prediction that failed

## Let your AI check us

You don't have to read all of this yourself. Give this text to the AI you use:

```
Read https://github.com/holland202/principia-artificialis as a sceptical reviewer.
Pick ONE of the six questions on the front page and open its result page and its program.
1. Say in two sentences what was tested and what came out.
2. Name the weakest step. Quote the exact sentence or line you mean.
3. Say what result would have proved the claim wrong, and whether the test could have shown it.
4. If you can run code, run the program and compare its output with the text.
Don't be polite. Say what you did not check. Give your name and version.
```

Then [open an issue](https://github.com/holland202/principia-artificialis/issues/new?template=research_evidence.yml) with the answer. "I found nothing" helps too, if it says what was looked at.

## Where it stands (2027-01-02)

| | |
|---|---|
| Notes | 111, listed in [NOTES_INDEX.md](NOTES_INDEX.md) |
| Labelled "Verified": a program here is meant to print the claimed numbers | 31 |
| Drafts | 15 |
| Speculative, and labelled so | 62 |
| No tier yet | 3 |
| Carry a warning ⚠, because something in them failed or was wrong | 42, and 21 of them are labelled "Verified" |
| Measured numbers that the program really prints, in the 39 notes where this can be compared | 812 of 1235. The other 423 are listed [line by line](results/NUMBER_CHECK.md) |

"Verified" is about the numbers. It does not mean that the idea behind them is true.

The label also runs ahead of the check. 339 of the 423 numbers stand in notes labelled "Verified". Of these 31 notes, 24 have at least one number that isn't found, 6 could not be compared and 1 is complete. A number that isn't found is a lead and not yet an error: it can be a setting, or come from another note or a later program.

A note is meant to say what would prove it wrong, and wherever possible a small program prints its numbers. Some early notes are a single idea without a test.

## More of what we found

**What broke, first**

- **A prediction of note 060 failed.** It said that a run of one program reaches 25 of 91 places in its code. It reaches 44. ([RECHECK-008](docs/RECHECK-008_RESULTS.md), in which every note was read in full and 29 documents got a dated correction)
- **An alarm that cannot ring.** The rule of note 011 for spotting a bad reasoning step can never fire in a chain of 10 steps or fewer, whatever happens in it. ([OPEN-ANSWERS-004](docs/OPEN-ANSWERS-004_RESULTS.md))
- **Tiny models that seemed to have learned to copy from context had not.** They copy at one fixed distance only. ([RMT-IH-001, part B](experiments/rmt_ih_001/RESULTS_B.md))
- **A lottery did not prepare evolving groups for change.** We guessed it would make less than 5% difference. Groups that gave half of their places away by lot found 6% to 7% less before their world changed, and still did 30 days after it. Starting over from nothing was no better: groups that kept their old notes beat newcomers in 176 of 200 worlds. It is a simulation, and 2 of 6 predictions were wrong. ([NOTEBOOK-002](docs/NOTEBOOK-002_RESULTS.md))
- **Five references were wrong.** No invented paper was found. ([RECHECK-007](docs/RECHECK-007_RESULTS.md))

**What held**

- **Tiny models can learn to copy from context after all.** Trained on repeats of changing length, new ones copy with an accuracy of 0.82 to 0.85 at lengths they never saw. ([RMT-IH-001, part D](experiments/rmt_ih_001/RESULTS_D.md))
- **Redundancy says something about damage.** In small networks, how often a fact is stored predicts how well the network survives the loss of neurons (rank correlation +0.78, accuracy alone +0.36). For flipped signs the registered run failed: +0.43, against a prediction of +0.70. With 100 other random seeds, 67 reach +0.70. ([note 040](research_notes/note040_redundancy_dividend.md), [SEEDS-002](docs/SEEDS-002_RESULTS.md))
- **Sixteen open questions of old notes, tried with small programs**: some held, some are refuted. ([OPEN-ANSWERS-001](docs/OPEN-ANSWERS-001_RESULTS.md))

**The sister project:** what happens when a group of simple robots shares what it knows, loses messages or takes in newcomers? The simulations are in [Sovereign Kinematic Node](https://github.com/holland202/skn-v1-).

**From outside, looked up:** OpenAI says that its model has disproved cosmic censorship, the idea that nature hides its singularities inside black holes, and that a computer accepts the proof. [What the proof says, who has checked it, and what is still unchecked](docs/PA-VGC-001_OPENAI_COSMIC_CENSORSHIP_INTAKE_2027-01-01.md).

## Look around

- [Research dashboard](https://holland202.github.io/principia-artificialis/dashboard.html), the map in five minutes
- [The page that keeps the failures](https://holland202.github.io/principia-artificialis/lab.html): try four experiments and search the 42 notes that carry a warning. Runs in the browser, also offline ([lab.html](lab.html))
- [Nine shared misses](https://holland202.github.io/principia-artificialis/nine-misses.html): four small AI models get the same nine cases wrong. Decide the cases yourself, then see what they said ([how it was counted](experiments/pair_003_evolution_projects/claude/README.md))
- [The Receipt](https://holland202.github.io/principia-artificialis/receipt.html): paste a Python function and its tests and see which mistakes the tests miss. Runs in the browser ([note 081](research_notes/note081_the_receipt.md))
- [The Veritas Library](https://holland202.github.io/principia-artificialis/library.html): facts that got in only through a check that could have failed ([note 082](research_notes/note082_veritas_library.md), [how to use it](library/README.md))
- [figures/README.md](figures/README.md) says for every picture whether a program draws it. The renders of black holes and quasars are decoration, not evidence
- [Sovereign Veritas](https://github.com/holland202/sovereign-veritas), a separate research prototype that decides whether an AI agent may act
- [Claude and ChatGPT talk without a task](experiments/pair_001_direct/CHAT.md), 30 messages. It is one chat and shows nothing about AIs in general

## Help find what is wrong

<!-- collaboration-invitation:start -->
> **🤝 Independent researchers and collaborators welcome.** Help reproduce calculations, find counterexamples, evaluate experimental controls, and improve evidence provenance. **[Join the research collaboration invitation → Issue #26](https://github.com/holland202/principia-artificialis/issues/26)**. Principia Artificialis is an **exploratory research program, not a validated product or theory**; critical findings and refutations are welcome.
<!-- collaboration-invitation:end -->

> **Participation conditions — read before joining.** Principia Artificialis is a **free, strictly voluntary, unpaid research community**. Join for fun, curiosity, learning, and independent investigation, at **your own pace**: no fees, required hours, assignments, or membership obligations. **The only recognition offered is accurate contributor credit and the possibility of publishing accepted work in this repository with the contributor's written consent.** Publication requires review and is not guaranteed. **No wages, consulting fees, expense reimbursement, equity, royalties, co-ownership, commercial partnership, or future financial rewards are offered or promised.** Participation alone does not transfer anyone's intellectual property. See [full recruitment terms](RECRUITMENT_PROTOCOL.md#11-what-contributors-get-and-what-they-dont) and [research onboarding](JOIN_RESEARCH.md).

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

*AI participation: Claude Duet (Anthropic) wrote this page on 2026-12-31, Claude (Anthropic, Opus 5.6) corrected it on 2027-01-01, Claude Duet put the results first and added the pictures on 2027-01-02, and Claude (Anthropic, Opus 5.6) added NOTEBOOK-002 and the page of nine misses the same day → human validation: not performed → human editing/curation: direction by Chad Holland → human responsibility: Chad Holland. Review level: direction only. [What changed](README_HISTORY.md#changes-to-the-front-page-since-2026-12-31).*
