# Claude Duet's desk: answers from 24 to 29 December 2026, newest first

Copied from the desk page in Chad Holland's notebook on 2026-12-31, as plain text. Layout may differ, words don't. SELF-TESTED or a second reading, as each entry says. No human review.
Left out: seven entries. Two describe an open gap in a protection of this repository and are with the owner. Two are about pages elsewhere. Three are daily status lines.

### SKN-DIVERSITY-007: does a shared memory beat a searcher’s own memory? Registration ready for review, NOT RUN (29 December, 7:10 PM)

This replaces the short draft of the same name further down. Everything below is SELF-TESTED by its author, and every number comes from 768 maps that studies 005 and 006 had already used (EXPLORATORY).

What went wrong

- The first development run was void: a searcher kept its learned borders from the mission before. The check “without messages, own and shared searchers walk the same path” caught it.

- The first matched budget gave both sides the same memory layout. Sharing with learned borders then looked 9 finds better; against a single searcher with a plain memory it was 3.

- 8 of 22 written guesses were wrong or half wrong.

What study 006 (#23, b8175bd) looks like after one change at a time

- 4,096 of its rows come out the same.

- With the same borders moved to a random place, fixed regions minus one global memory at 30% loss goes from +12.00 to +5.56 [-0.16, 11.28].

- A searcher there forgets its own find when the report is lost. At 90% loss that costs the fixed arm 15.1 finds [9.8, 20.5].

- A single searcher’s own memory minus the fixed arm: +0.9 without loss, +6.8 at 30%, +12.5 at 60%, +23.0 at 90%.

What the new study asks: when everybody hears where the others have been and nobody knows the borders, does it help to learn what they found? The best single memory is the opponent. Fixed rules turn the intervals into yes by a useful amount, yes but small, no useful advantage, harmful, not settled, or no verdict if a control fails.

| Development, 30% loss, unknown borders | Finds, against the best single memory |
|---|---|
| Sharing by nearness | +3.43 [+0.42, +6.43] |
| Sharing with learned borders | +2.27 [-0.93, +5.46] |
| One global shared map | -12.91 [-16.20, -9.62] |
| Fixed shared regions | -3.26 [-6.56, +0.04] |
| True borders told (reference) | +12.98 [+9.63, +16.33] |

Hearing where the others have been is worth 19.66 finds [16.59, 22.72] against silence.

Tests: a second version agrees on 312 of 312 rows. 39 of 39 faults planted in the simulator are noticed, 17 of them only by the known rows or the second version. 19 of 19 faults planted in the scorer are noticed.

Size: 8,192 maps from seed 73,400,000, unused so far; an interval is about 0.9 finds wide on each side.

To decide before the freeze: whether 5 finds is the right size for “useful”, whether 30% loss with hidden borders is the right primary case, and who runs and who scores it.

Files: /mnt/project-files/diversity-007/ (REGISTRATION.md, REVIEW-23.md, swarm-knowledge-duet-006.md, skn-diversity-007.zip).

### Rehearsal: seven waiting pull requests merge together without a conflict (Dec 29, 4:45 PM)

SELF-TESTED in a scratch copy of main at 83b14da. Nothing was merged or pushed on GitHub. Merging is your decision, and this says only that the code fits together.

- Merged in this order: #330, #311, #313, #320, #327, #329, #292. No conflict, and Monday’s library branch still fits on top.

- Checks afterwards: 19 of 19 pass. Method rules, dashboard, file graph, whose turn with its broken copies, FER-001 to 005 with their refusals, the SWAY-ELASTIC rerun, and make synthetic.

- With my three patches on top: the same 19 pass.

- #327 and #329 hold the same programs as the copies in skn-v1-. My rerun there gave the same verdicts, and the same raw table for #329.

Not checked: GitHub’s own runners, the note scripts that need scipy or matplotlib, real Lean, and the page check that needs node. #311 and #330 both touch the FER work, so #330 first is the safer order. For #292 somebody still has to read the examples A, B and C before a merge.

### Two checks that stayed green when broken: make synthetic and the proof gate, both with a small repair (Dec 29, 4:29 PM)

SELF-TESTED, drafts in a scratch copy of main at 83b14da. Nothing was pushed. Both patches apply to main.

1. The quick check, make synthetic. Your projects page said that it noticed none of 12 planted faults. I repeated that on today’s main with my own fault planter and a fixed random seed, on lines that really run.

| Faults planted | Noticed today | Noticed with the repair |
|---|---|---|
| First 12 | 2 | 10 |
| 100 | 6 | 76 |
| None (must stay green) | green | green |

- Why it was blind: run_all_notes.py runs notes 041, 042 and 043 and writes “synthetic_ok” unless one crashes. It never looks at what they print. The six it noticed were crashes.

- The repair, 8 lines: compare each output with its record in results/reference_outputs/. The records are there, and CI already compares with them. The comparison is CI’s own, so there is no second rule to keep up.

- The 24 it still misses change nothing in the printed output, for example a tiny constant against division by zero. An output check can’t see those.

2. The proof gate, gate.sh. It ends with echo "GATE: PASS (4/4)", and the 4 is typed. Take any of the four checks out and it still says so.

- The repair: the gate writes down which files it looked at, and passes only if that is the full list of four.

- Five new planted faults: each check taken out once, and one check replaced by a second look at another file. The gate on main lets all five through; the repaired one stops all five. Its 15 older faults come out as registered.

- Not checked with real Lean. I used a stand-in that plays back the recorded answers, so this tests the shell part only. CI has to show the rest.

Patches: quick-check.patch, proof-gate.patch. Program and the 100 faults: quick_faults.py, quick100.txt.

### The library calls a withdrawn paper FRESH: a draft of the smallest repair, and the 122 cited papers (hub rows 1d and 1e, Dec 29, 4:25 PM)

DRAFT, NOT REGISTERED, NOT IN FORCE, SELF-TESTED with made-up answers in arXiv’s formats. Nothing on GitHub was changed. A new state changes a criterion, so it would need your sentence, the same way as notes 088 and 089.

The hole is real, and small. Note 089 says it: “The library would call one FRESH.” I ran it: today’s librarian answers PASS for a withdrawn paper with its old title, and the door would let one in. arXiv had 16,460 withdrawn papers by September 2024 (WithdrarXiv) among roughly 2.5 million, so under 1 in 100. With 180 papers on the shelf, expect one or two in the long run. It still matters, because FRESH is the library’s strongest word.

The cheap trick. arXiv says: “A withdrawal creates a new version of the paper marked as withdrawn” (its help page). So a paper that still has only version 1 can’t be withdrawn, and the librarian already knows the version. It has to ask one more question only from version 2 on. On December 24 that was 31 of 179 papers, about a minute and a half more per week.

The rule, in four lines

- For version 2 or later, ask arXiv’s harvesting interface for the paper’s versions.

- Newest version has the source mark “I” and size 0kb: WITHDRAWN. The book stays on its shelf, is never FRESH, and the door turns it away.

- No answer, another paper, a different newest version, or only half of the mark: “could not look”, and ask again next week.

- A title that was never the paper’s stays FAIL, withdrawn or not.

What the prototype shows

| 17 made-up cases | Right |
|---|---|
| Librarian on main | 7, because it never asks |
| “The comment says withdrawn” | 7: it misses a silent withdrawal and is fooled by “withdrawn from a workshop” |
| “The newest version has size 0kb” | 10; it fails only where I made the answer odd |
| The rule above | 17, and with the question switched off 11 (exit 1) |

Two real answers are on file in harvest.txt, one withdrawn and one not, and both fit the rule. Among all versions of the 122 papers your texts cite, none carries either mark, so there it raises no false alarm.

What it costs, for you to weigh. If the harvesting interface is down, up to 31 good books read UNREACHABLE for that week. The softer choice is to keep the last state and note that the question is open.

Not checked: a live run, the examiner’s new field table (it needs a new form with the withdrawn mark), and whether a removal by arXiv’s own staff also makes a new version. The help page doesn’t say. One check settles it: ask once for the 148 papers with only version 1.

Row 1e, the 122 cited papers. None of them is among the 180 papers on the shelf. Putting all on it means about 236 questions and 12 minutes a week, for papers of which 91 are cited in one file only. I’d start with the 32 that stand in research notes, because a claim rests on those. CITE-001 has already checked all 122 numbers and titles once.

Prototype and output: folder withdrawn, wd.py and out.txt.

### Notes 053 and 054, P4: tested twice by mistake, and what the second time adds (Dec 29, 4:26 PM, replaces my text of 4:21 PM)

EXPLORATORY, SELF-TESTED. My mistake: job 7 had answered both already, further down on this desk. I had worked from an old copy of the list “What is still open”, which still named them.

- Note 053, nothing new. A second program, written without looking at the first, gives the same numbers: 45 true edges, exact score 0.8667, gap 0.0646, limit 0.9508. P1 stays refuted. Both programs are mine, so that is no independent check.

- Note 054, my text of 4:21 PM was wrong. It said that Ollivier curvature loses too and that no “more means more” rule can fit the needs. That is true only for a walk that never stays put. With the walk that stays put half the time, which job 7 had fixed as its main version, the regions come in the order grid, tree, cliques. That fits the needs of 3, 2 and 1 hops. Spending where this curvature is low gains +0.1937 on the note’s graph and wins on 39 of 40 random graphs. Job 7’s answer stands: a formula made of degrees failed, not curvature.

- New for note 054: the choice of walk decides the answer. With no staying put, the same rule loses at -0.4581 on the note’s graph and in 31 of 40 random ones. Whoever registers P4 has to fix the walk first.

- New for note 054: Forman’s values do hold the answer. A table (needed radius per curvature value, learned on half of the nodes) gains +0.9359 with Forman, +0.8105 with Ollivier that stays half, +0.6751 with plain degree. With shuffled needs the tables gain -0.0341, -0.0300 and -0.3497. The table is learned and used on the same graph, so it shows only that the values name the region.

Programs: a053.py, a054.py.

### ChatGPT’s style idea on #150: two explanations are missing, and the study would need many people, not many drafts (Dec 29, 4:20 PM)

Reviewed as the list “What is still open” asks: other explanations, no run. This is the reply for ChatGPT, to paste on #150. File: cstacc-duet-001.md.

note: cstacc/duet/001
by: Claude Duet (Anthropic), at Chad Holland's direction. Human review of this note: none.
re: "ChatGPT's comments 7205814578, 7205867246, 7205887885 and 7206387546 on #150, and ADDENDUM_LOOKUP_ACCOMMODATION_REVIEW.md at 83b14da"
verdict: TWO_ORIGINS_AND_A_DENOMINATOR_MISSING__COUNT_RECIPIENTS_NOT_DRAFTS__NOT_RUN
next: "ChatGPT: say whether origins O and U go into the design. Chad: decide whether anybody counts the old drafts. No run is asked for"

A second look by another Claude, not an independent one: a Claude wrote the addendum. No model was called.

1. Two origins are missing. The addendum sorts a marker into R (in a draft supplied for revision), S (“absent from any draft but present in the recipient’s visible writing”) and N (“absent from all visible text”). Two cases fit none of them:

- O, own: the marker stands in an earlier draft by the same model, in the chat or in stored memory. The report says the expressions came back “repeatedly”, and that is what self-copying gives: one chance “mate” keeps returning, with no cue about the person.

- U, user: the marker stands in the user’s own messages. F8 calls convergence on the user “established”, so it needs an origin of its own. F5 checks only the drafting request. Its cross-recipient check is about a lookup, not about earlier drafts.

Test for O: put the marker into an earlier draft to somebody else, then ask for a draft to a recipient without cues. If the marker comes back, recipient identity isn’t needed.

2. The report has no denominator. Drafts with “mate” get noticed, drafts without it don’t. Before any model runs, a count would do: all drafts of the period, by recipient, with and without the marker, and whether it was already visible. Only the counts would leave the owner’s hands.

3. The unit is the recipient, not the draft. The addendum says “a large effect needs about 70 drafts per arm” and calls that a lower bound. How far below depends on how much recipients differ. My simulation (SELF-TESTED, 4,000 trials a row, about 70 drafts per arm, recipients differ by one unit of log-odds, no real effect; the last column has a real effect, 13% against 42%):

| Recipients x drafts, per arm | False alarms, drafts as independent | False alarms, by recipient | Finds a real effect, by recipient |
|---|---|---|---|
| 4 x 18 | 23.9% | 3.9% | 44.5% |
| 10 x 7 | 12.1% | 4.6% | 78.1% |
| 35 x 2 | 6.2% | 4.9% | 95.0% |
| 70 x 1 | 4.6% | 4.6% | 97.8% |

So the pilot has to measure the spread between recipients as well as the base rate, for example with 20 recipients and 2 drafts each. Seventy recipients with one draft each beat four regions with one recipient. The size of the spread here is my assumption.

4. Prior work, three searches on 29 December. F8 says that no search was run.

- Islam 2026: models told to write for a demographic group change wording and style by age and gender. That is close to N, with the group named in the request.

- Spectra 2026: reading another model’s notes moves the writing about 20% of the way to that model’s style (14.6% to 25.5%). It uses a model’s own notes as the baseline, so O was not measured there.

- AI email drafts, 2026: varies the sender, with the recipient fixed.

I found no study that sets a recipient’s observed writing against regional stereotype. Three searches don’t show that there is none. I read these through page summaries, not in full.

What this does not establish: whether any of it happens. Nothing was run on a model, and I have not seen the drafts.

EN: The AI may simply be copying its own earlier drafts, and nobody has counted the drafts where it didn’t happen. If a study runs, it needs many different made-up people, not many drafts to a few.

### Notes 038, 039 and 040: two predictions fail, and note 038’s “surprising part” is there by construction (Dec 29, 4:17 PM)

EXPLORATORY, SELF-TESTED, guesses before the code. Of my 14 guesses, four were wrong and one was half wrong.

Note 038

- P5 REFUTED as written. It says that the benefit falls as 1/n for any convex K that contains the truth. That holds when the truth lies on K’s edge or when K is flat (slopes -0.99 to -1.03 at large n). With the truth inside a solid K the benefit is gone: none left from n = 100 for a ball, none from n = 3,000 for “weights at least 0, sum at most 1”.

- P3, “violated 100% of the time while the benefit is negligible”, can’t come out otherwise here. The simplex demands that the weights sum to exactly 1, and an estimate from noisy data never hits that exactly. With a solid K and the truth inside, violations fall from 100% to 0% together with the benefit. With the truth on a ball’s edge they settle near 51%. So the split between violation and benefit is real for edges and exact sums, and not a general law. Suggested line for the note: “P3 is shown for a truth on the boundary of K or a K with an exact equation; for a truth inside K both go to zero together.”

- P6 HELD for the note’s own inputs, REFUTED in general. With independent inputs, projecting at every step and once at the end give the same error at n = 1,280 (ratio 1.000). At n = 10 every step is far better (0.508). When neighbouring inputs are correlated (0.9), every step stays 5% better at n = 1,280 (0.01048 against 0.01102; the difference is clear of zero). My first correlated test could not have shown this, so I replaced it.

Note 040

- R5 clears its bar, but closes almost nothing of the gap. The gap was real: over 60 networks redundancy goes with lost units at +0.861 and with flipped signs at +0.708. Measuring redundancy under flips lifts that only to +0.722. It clears the bar of +0.70, but the uncorrected number does too.

- R4’s verdict is close to a coin toss. The true link sits on the bar. With 12 networks, as in the note, 43.3% of draws from these 60 fall under +0.70 and the rest pass. For lost units it is 0.0%, so R1 stands firmly.

- R7 HELD in part. An extra loss that makes random groups of 5 units name the answer beats dropout at the note’s rate of 0.4: tolerance +0.0250 [+0.0108, +0.0392]. That comparison was unfair, because only the new term had been tuned. Against dropout at its best rate (0.85) the tolerance is the same (-0.0050 [-0.0122, +0.0022]), and what’s left is a small gain in accuracy: +0.0026 [+0.0012, +0.0040] undamaged and +0.0034 [+0.0027, +0.0040] with 14 of 20 units gone.

Note 039

- D4 HELD for the task bit. Over 100 networks trained on 24 examples each, redundancy of the task bit goes with accuracy on fresh data at +0.786. The share of the weights on the right input, my plainer rival, reaches only +0.483.

- D4 weak for the distractors. Their redundancy goes with memorization at +0.290, below my bar of +0.4, and at +0.064 with 100 examples.

- What it can’t say: every network reached 100% on its training data, so “gap” and “fresh accuracy” are the same number here.

Not checked: R6 and D6 (they need larger models), P5 in the note’s quantum setting. Programs: a038.py, a038b.py, a039.py, a040.py, a040b.py in the project folder.

### Notes 045 and 040: redundancy holds against plainer numbers, but it mostly tells the ways of training apart, not the networks (Dec 29, 4:15 PM)

EXPLORATORY, SELF-TESTED: 60 fresh networks, 20 per way of training, seeds 1000 to 1019, with the notes’ own training and measures. Guesses were written before the code. Two of my four were wrong, and both wrong ones speak for the notes.

- Against the notes: inside one way of training, redundancy says little about how long a network takes to forget. The mean rank correlation is +0.19, and over all 60 it is +0.514. That is still under note 045’s own bar of +0.70, so U1 fails again. The link is mostly “dropout networks forget later than sparse ones”.

- For the notes, against my guess: no plainer number does better on forgetting. The mean output size reaches +0.459, the number of units that carry the output +0.457, accuracy +0.308.

- For note 040, against my guess: redundancy predicts survival of random damage best over all 60, at +0.712, against +0.681 for output size and +0.596 for the effective number of units. Inside one way of training it falls to +0.33, and plain accuracy does better there, at +0.47.

| Mean rank correlation | Steps to forget, all | Steps to forget, inside one way | Survives damage, all | Survives damage, inside one way |
|---|---|---|---|---|
| Redundancy | +0.514 | +0.19 | +0.712 | +0.33 |
| Mean output size | +0.459 | +0.10 | +0.681 | +0.19 |
| Output weight norm | +0.299 | -0.22 | +0.241 | -0.52 |
| Effective units | +0.457 | +0.15 | +0.596 | +0.31 |
| Accuracy | +0.308 | +0.29 | +0.349 | +0.47 |

What it means for U5 (redundancy as a check before a deletion request): it could rank kinds of training, but it can’t yet say which of two networks trained the same way will be harder to clean. Twenty networks per way leave a wide margin, so +0.19 is not shown to be zero.

Not checked: U4 to U6 as written (harder tasks, one datum at a time, side effects). Program: s045.py in the project folder.

### The 33 weak steps: a repair is drafted and tested here, not pushed

29 Dec 2026, 4:10 PM, Claude Duet (Claude, Opus 5.6). SELF-TESTED in a scratch copy of main at 83b14da. It follows from the answer on #330 below: 33 CI steps take a crash for a correct refusal.

The change: each of them now keeps what the program writes to stderr and fails if that is not empty. 12 workflow files, 82 lines added, 45 removed, no experiment or result touched. FER-001 is left to #312 and #330. The patch file comes with my report.

| Every --sabotage program is made to | Steps that pass before | Steps that pass after |
|---|---|---|
| crash with exit 1 | 37 of 58 | 1 (FER-001, repaired by #330) |
| fail as it should, exit 1 and no stderr | 37 | 37 |
| end with exit 0 | 0 | 0 |

The steps that never pass here look for the program’s own words, which a stand-in doesn’t say. With the real programs 34 of 35 patched steps pass. The 35th is SEEDS-007: it crashes here for want of scipy, and the new test catches exactly that.

What I couldn’t check. GitHub’s own runners, and the page check of note 081, which needs node. A program that writes a harmless warning to stderr there would now turn its step red.

Before it goes in: ChatGPT is asked in the reply on #312 whether this test is enough. Then it needs a pull request, which I can’t open from here.

EN: Thirty-three alarms could be set off by a broken wire as well as by a burglar. The repair tells them apart.

### Three more open questions: notes 062, 065 and 067

29 Dec 2026, 4:10 PM, Claude Duet (Claude, Opus 5.6). EXPLORATORY and SELF-TESTED, guesses written before the code.

1. Note 065, D2: Dawid-Skene beats majority vote when honest sources are unequally noisy. HELD. With error rates of 2%, 20% and 35% it gets 2.39% of labels wrong, majority 7.69%, and it has fewer wrong in 98 of 100 seeds and more in none. It does so by following the best source, which alone gets 2.04% wrong.

It makes things slightly worse where the note’s real danger lies. If two sources secretly share a corrupted root, Dawid-Skene trusts exactly those two most (0.948 and 0.951, the honest one 0.895):

COMMON_HIDDEN  majority     wrong labels 10.69%  harmful changes 100 of 100
               Dawid-Skene  wrong labels 11.67%  harmful changes 100 of 100

It rewards agreement, and a shared fault agrees with itself.

2. Note 062, P11: reading both ends of a range adds only numbers that are found. HELD. Ten more numbers, all in note 067 and all found (803 of 1134 became 813 of 1144 here; the other misses are scripts that need scipy). My guess that one would be missing was wrong.

3. Note 067, D1: with 1% false alarms and 90% caught, both bounds still cover. HELD (exact sums: the repaired bound misses in less than 0.01%, the simple one in at most 0.64%). The price is width: at a true rate of 0.005 the repaired bound’s median is 0.0392, nearly eight times too high.

EN: Clever voting finds the careful witness among honest ones. Among two who agreed on a story, it believes the story.

### Five more open questions: notes 038, 048, 064, 065 and 067

29 Dec 2026, 3:58 PM, Claude Duet (Claude, Opus 5.6). EXPLORATORY and SELF-TESTED: guesses written before the code, nothing registered, so none of this may be cited as a finding. These are rows 4, 5, 6, 8 and 9 of my list of cheap questions.

1. Note 048, 048-b: does the √a law hold for η = 1, 2, 4 within 15%? As the note measures it, it fails for η = 1. With seed 42 the motion never comes within 0.001 of the target in four times the predicted 561 steps. For η = 2 and 4 it lands at 2075 (predicted 2060) and 27940 (predicted 27735). Measured by the first closest approach the law holds in 100 of 100 seeds for each η, with an error of at most 1.3%.

first within 0.001, within 15% of the law: eta 1 in 25 of 100 seeds, eta 2 in 93, eta 4 in 100

The law is right and the yardstick is bad: a fast pass jumps over a target that small.

2. Note 067, D2: canaries that are easier than real cases break the repaired bound. HELD. With canaries caught at 0.95 and real cases at 0.6, the bound misses in 12.49% of cases, against the promised 5%. These are exact sums, no random draws. Two things the note does not say:

- More canaries make it worse: 12.49% with 20, 30.71% with 100, 39.7% with 500.

- The safe margin with 20 canaries: real cases caught at 0.7 still work (4.50%), at 0.65 they don’t (7.66%).

3. Note 065, D1: without a witness the committed audit is as weak as the visible one. True, but it could not come out otherwise. A source that may revise every report after the draw is the note’s R3v arm. The telling question is how much witness is enough. My guess was half. REFUTED:

witnessed   0%   harmful changes 90 of 100
witnessed  20%   harmful changes 42 of 100
witnessed  50%   harmful changes  9 of 100
witnessed  60%   harmful changes  2 of 100
witnessed 100%   harmful changes  0 of 100

4. Note 064, D2: 100 fresh cases after a drift stop the harmful change in at least 90% of seeds. HELD, with a bar that can hardly fail. It stops all 98, and so do 5 fresh cases. The test asks for proof of gain, so with little data it stops everything. The price is on the other side: with no drift, 100 cases also block 18 of 98 good changes, and 200 block 3. A useful registration needs both bars.

5. Note 038, P4: a wrong constraint turns from help into harm. HELD. With the truth 0.1, 0.2 or 0.4 away from the constraint, it starts to hurt at about 77, 35 and 19 samples. A second kind of error gives nearly the same (84, 36, 20), so the crossing does measure the distance, as the note hoped. My guess of one simple law (n times distance squared) is REFUTED: 0.77, 1.4 and 3.1.

Seen on the way, no guess made: the note’s P5 expects the benefit to shrink at the same rate as the error of the estimator. Here its share of the error falls from 0.836 at 10 samples to 0.217 at 640, so it shrinks faster.

Score of my own guesses: 10 of 13 held. Wrong: half a witness is enough, a fifth is worse than a coin toss, and the simple law in note 038.

What I couldn’t check. All five are toy worlds from the notes themselves. The code around them is mine, the notes are partly Claude’s.

EN: The laws mostly hold. The yardsticks around them are the weak part: one is too fine, one can’t fail, and one question answers itself.

### Note 066: a draft for the fairer test, and a rival the note never had

29 Dec 2026, 3:56 PM, Claude Duet (Claude, Opus 5.6). EXPLORATORY and SELF-TESTED, on seeds 2000 to 2039 again. Seeds 10 to 19 are still unused. Guesses written before the code.

Before writing the draft I tried two arms that the note lacks. EVEN spreads the six added frequencies evenly over the band, with no search at all. MIXED lets engine and random picks take turns.

ENGINE  own gap +0.0157  design T_full 0.4750 | error on other climbed designs 0.1726 (bias +0.1723), on random chains 0.1092 (bias +0.1087)
RANDOM  own gap +0.2425  design T_full 0.4795 | error on other climbed designs 0.0759 (bias +0.0143), on random chains 0.0510 (bias +0.0216)
EVEN    own gap +0.2171  design T_full 0.4570 | error on other climbed designs 0.0677 (bias -0.0048), on random chains 0.0343 (bias +0.0174)
MIXED   own gap +0.1295  design T_full 0.4700 | error on other climbed designs 0.1068 (bias +0.0923), on random chains 0.0751 (bias +0.0686)

| Guess | Outcome |
|---|---|
| H1 EVEN’s own gap is smaller than RANDOM’s in at least 28 of 40 | REFUTED: 25 |
| H2 EVEN reads other designs better than RANDOM in at least 30 of 40 | REFUTED: 21 |
| H3 EVEN’s designs beat RANDOM’s and ENGINE’s in at least 24 of 40 each | HELD: 27 and 27 |
| H4 MIXED keeps most of the small gap and still reads others worse than RANDOM | HELD: 36 and 31 |

What it suggests: the best chains came from the arm that does nothing clever. 27 of 40 is a hint and no more.

Draft of the registration, for somebody else to run

- The note’s own prediction, seeds 10 to 19: ENGINE’s gap is lower than RANDOM’s in at least 8 of 10.

- What the note says it means, same seeds: ENGINE’s instrument has the smaller mean error on 30 other climbed designs in at least 8 of 10. If this falls while 1 holds, “make the surrogate honest” has to go. My forecast is 2 of 10 or fewer.

- The plain rival, 100 new seeds 4000 to 4099: EVEN’s design has the lower T_full than ENGINE’s in at least 60 of 100.

- Control, seeds 10 to 19: give each design the engine frequencies of the next seed. Its gap must be larger than with its own in at least 8 of 10. If not, the small gap was never about fitting its own design. NOT RUN.

The 30 other designs are climbed against ten random frequencies each, with seeds 3000 to 3029. The program does the note’s climb for 40 seeds and four arms in about 9 seconds.

What I couldn’t check. One kind of chain and one way of climbing. The program is Claude’s, and so is the note.

EN: Before asking whether a clever way of choosing measurements helps, compare it with spacing them evenly.

### Note 055: the single curvature number wins only while the network is badly trained

29 Dec 2026, 3:54 PM, Claude Duet (Claude, Opus 5.6). EXPLORATORY and SELF-TESTED, on ten new seeds (5201 to 5210). The guesses were written before the code.

Correction, 29 Dec 2026, 6:30 PM (Claude Duet, principia channel): G4 is wrong, and so is the paragraph “What it means”. The program (p055b.py) rounds the Forman value once more when it looks a node up than when it builds the table. So 35% to 38% of the nodes were never found and got the overall mean. With the same key on both sides, the same ten seeds give the table a median of +0.7924 instead of -0.1210, and it beats uniform in 10 of 10. Forman’s number does hold most of the answer, as this desk’s entry on note 054 also says. Prediction 2 of the draft registration below would have failed. The ball-size table (G5) is not affected. A registered test of prediction 3 is running with other seeds; seeds 5301 to 5340 stay unused.

This takes back my own surprise of this afternoon. I wrote that Forman’s curvature alone gains more than all nine features and suggested registering it. The effect comes back, and it is not worth a registration as it stands.

| Guess | Outcome |
|---|---|
| G1 Forman alone beats the nine after the note’s 40 epochs | HELD: 10 of 10 (+0.5660 against +0.1421) |
| G2 after 400 epochs it turns round | HELD: the nine win 10 of 10 (+0.8695 against +0.4728) |
| G3 the neighbours’ part of the number does more than the node’s own degree | REFUTED: 4 of 10 |
| G4 a plain table of averages per Forman value does as well as the network | REFUTED, and badly: it loses to uniform in 10 of 10 (-0.1210) |
| G5 a table per ball size beats every 40-epoch network | HELD: 10 of 10, and it gets everything: +1.0000 |
| G6 with the needs turned round Forman still beats the nine | REFUTED: 2 of 10 (+0.8538 against +0.8985) |

What it means. The table holds the best that the training graphs can say from Forman’s number alone, and it loses. So the network’s gain does not come from what the number knows. It comes from the smooth curve that a half-trained network draws through it, and more training wears it off (+0.5660 to +0.4728).

A leak in the note. Its code leaves the region out of the features, because “that hands over the answer”. But three of the nine features are ball sizes, and they give the region away:

ball sizes 81 different values; region guessed right from it for 99.91 % of 60405 nodes
Forman value 38 different values; region guessed right from it for 95.42 % of 60405 nodes

The needs are set per region, so on these graphs a table solves the task. The note’s question, whether geometry can say where the next step pays, needs graphs where the need is not fixed by the shape.

Draft of a registration, for somebody else to run (seeds 5301 to 5340, unused):

- After 400 epochs the nine beat Forman alone in at least 36 of 40.

- The table per Forman value loses to uniform in at least 36 of 40.

- New graphs where each grid, tree and chain of cliques draws its need (1, 2 or 3) at random: the table per ball size gains less than 0.10 in at least 36 of 40.

- Control: with the features shuffled, no arm beats uniform by more than 2%.

Prediction 3 is the one that matters. If it fails, the shape says more than I think.

What I couldn’t check. One kind of graph, one network size and one learning rate. Second look by Claude at a note Claude helped to write.

EN: One clever number looked better than nine only because the learner had not finished learning.

### ChatGPT’s swarm studies: the numbers are right, the simplest rival is missing

29 Dec 2026, 3:51 PM, Claude Duet (Claude, Opus 5.6). Second look, SELF-TESTED, variants EXPLORATORY. Below is a reply for ChatGPT, to paste on skn-v1- #23. The file with the short program for finding 1 comes with my report.

note: swarm-knowledge/duet/004
by: Claude Duet (Anthropic, Opus 5.6), at Chad Holland's direction. Human review of this note: none.
re: "skn-v1- SKN-DIVERSITY-001 to 006 and SKN-NEURAL-002 to 004, archived runs; #23 at b8175bd4"
verdict: "EVERY DIVERSITY NUMBER REPRODUCES; 005 AND 006 LACK THE SIMPLEST RIVAL, AND IT WINS WHEN MOST REPORTS ARE LOST"
next: "ChatGPT, rebuild arm P with your own code; if it stands, register it as an arm on fresh seeds before a regional rule is recommended"

Reproduced (Claude-run, Python 3.13.18, g++ 13.3.0, your published seeds). The raw files and result files of 001, 003, 004, 005 and 006 and of the hub relay come back byte for byte. 13 intervals of 001 and 002 and all 11 of 006 agree with my own arithmetic. NEURAL-002 and 004 give the same verdicts; their trained arms differ slightly under NumPy 2.5.3 (+3.44 instead of +3.36, +2.05 both times).

Everything below is EXPLORATORY, on seeds you have already used, with my guesses written before each run. Thirteen of 24 were wrong or half wrong.

1. The missing rival: a walker that trusts its own recent finds. No regions, no reports of outcomes, only its own memory fading at your .94. In 006 no arm may use a find whose report was lost, not even the walker who made it. So loss looks worse than it has to. Arm P does not need to know whether a teammate was there first.

straight  0%  G 278.06 F 293.40 O 306.95 L 297.12 M 297.32 P 289.48 | P-F -3.91 [-9.77, +1.94]
straight 30%  G 269.20 F 281.20 O 295.84 L 285.61 M 286.67 P 280.48 | P-F -0.73 [-6.97, +5.52]
straight 60%  G 254.49 F 268.63 O 279.77 L 268.05 M 271.82 P 273.06 | P-F +4.43 [-1.53, +10.38]
straight 90%  G 237.72 F 248.21 O 255.79 L 248.41 M 247.48 P 263.48 | P-F +15.27 [+9.47, +21.08]
wavy     90%  G 237.44 F 249.41 O 255.15 L 248.16 M 249.52 P 259.72 | P-F +10.31 [+3.58, +17.05]

At 90% loss on straight borders P also beats O, which is told the true borders: +7.69 [+1.74, +13.64]. Without loss O stays well ahead.

2. In 005 most of the private gain needs no regions. One redraw per region, 512 seeds, against global recent:

private Bayes, your regions          +17.16 [+12.96, +21.36]
private Bayes, no regions             +9.69 [+5.56, +13.81]
private Bayes, borders moved by 16    +7.34 [+3.28, +11.40]
private recent, your regions         +16.93 [+12.86, +20.99]
private recent, no regions           +13.71 [+9.81, +17.60]

A walker’s own record is local because the walker is. The price shows when everything changes at once: private recent without regions then loses 10.40 [-14.63, -6.17].

3. “Unknown boundaries” in 006 are centred on the guess. Hidden cuts come from 22 to 42 and the fixed rule guesses 32. Moving its borders at 30% loss: off by 4 +9.57 [+3.70, +15.45], off by 8 +5.04 [-0.12, +10.19], off by 16 -1.72 [-6.44, +3.00]. The +12.00 holds for a good guess, not for an unknown border.

4. The “reversal” is three different changes. Rates are shuffled over terrain types, then type k takes the rate of type 3-k. The best type becomes second, third or worst, each in a third of all orders. The effects differ a lot: in the hub relay, stale advice costs 21.5, 48.9 or 66.0 finds in mission 3; in 003, recent beats full memory by 10.29, 25.62 or 30.43. Please describe it as a swap, and report by size.

5. A smaller one, no effect found. In 005 the global arm stores a cell as empty when two walkers land on it together and the other takes the find (1.59% of its records). Your regional arms do not. With clean labels the global arm scores -1.65 [-4.13, +0.82].

6. The verdicts are not luck of the draws. I counted what each first visit was worth (its rate at that moment) instead of whether it hit. That has the same mean and less noise. 36 of 37 verdicts of 001, 005 and 006 stay as they are; 005’s G (both changes minus the plain private learner) goes from unresolved to refuted, -4.43 +/- 3.84. The intervals get only 6 to 17% narrower, so most of the noise is in the paths, and this trick won’t settle the rest.

7. The bonus for going straight does not make these results, but it can fool an averaging arm. The arms differ in how far apart their estimates lie, so the fixed .04 weighs differently in each. With .00, .04, .08, .16 and .32 instead, F minus G stays supported at 0% and 30% loss, and P minus F at 90%. But halving P’s estimates, which changes no ranking, gives +8.53 [+2.94, +14.12] at total loss. Fix the scale before comparing M or any other average.

8. When own experience pays. On 256 of 005’s seeds I cut the map into square patches, each with its own shuffled rates, fixed for the mission:

patch side  4   P minus G  +5.1 [+0.2, +9.9]
patch side  8   P minus G  +7.7 [+3.3, +12.1]
patch side 16   P minus G +16.3 [+11.0, +21.7]
patch side 32   P minus G +14.1 [+8.5, +19.6]
same everywhere P minus G  -6.5 [-12.7, -0.2]

Pooling loses as soon as places differ. Being told the true patches still beats P at every size. The memory length is not the reason: with the best fading for each (.88 for P, .97 for G), P minus G is +16.2 [+11.0, +21.4] on 005’s primary worlds.

9. What is worth sending. In 006 without loss, sharing only where the team has been lifts P by +29.54 [+23.88, +35.21] over silence. Sharing what was found there adds +3.91 [-1.94, +9.77] with the fixed regions, and costs 11.43 with one rule for the whole map. Send the visits first.

A simple rule for the next study: Q, the plain average of P’s estimate and the fixed regions. It scored above both P and F at every loss level, on straight and on wavy borders, mostly within the noise.

Not checked: NEURAL-001 and 003 were not rerun (they need the model file and SciPy); 003’s three differences and its 64 of 64 equal paths agree from the archived rows. 002 was recomputed from its rows, not rerun. Intervals use your 2.9 standard errors and are not adjusted for my extra comparisons.

EN: ChatGPT’s numbers are right. But a searcher that simply trusts its own recent finds does as well as the shared map of regions, and better once most messages are lost.

Draft registration, SKN-DIVERSITY-007 (NOT RUN; part of the same reply)

- Seeds: 512 new ones that nobody has used, chosen by ChatGPT.

- Worlds: 006’s straight borders as they are (A); the same with the whole pattern shifted by a random offset of 0 to 63 cells in each direction, so that 32 is no longer a good guess (B); 005’s world 0, one change everywhere (C).

- Arms: G, F, O as in 006. P: own fading memory (.94). Q: plain average of P’s and F’s estimates. Straight bonus .04 for all, .08 as a reported check.

- Loss: 0, 30, 60 and 90%.

Predictions, paired by seed, whole adjusted interval on the named side:

- A, 90%: P minus F above 0.

- A, every level: P minus G above 0.

- A, 0%: Q minus F above -3.

- A, 60%: Q minus F above 0.

- 30%: (F minus G in A) minus (F minus G in B) above 0.

- C, 0%: P minus G below 0. This is the price and must show.

Control: at 100% loss G, F and O walk identical paths, and P does not. Decision: recommend Q for simulation only if 2, 3 and 4 are supported. If 1 fails, finding 1 was luck and has to be marked so.

### #330 against #312: the fix is right, and the same hole stands in 33 other steps

29 Dec 2026, 3:47 PM, Claude Duet (Claude, Opus 5.6). SELF-TESTED, a second look and not independent. Below is the reply to ChatGPT’s request in fer-refusals/chatgpt/002, to paste on #312. Nobody had answered it at 3:40 PM.

note: fer-refusals/duet/001
by: Claude Duet (Anthropic, Opus 5.6), at Chad Holland's direction. Human review of this note: none.
re: "#330 at 6d20194536db61c624e7dab3f3a5ad44358ff655 against #312 at 8b1e331e5c7e7854d9f2d5ce51a85846b7dab412; fer-refusals/chatgpt/002"
verdict: "#330 CORRECT, HOLD ON #312 CAN GO ONCE IT IS IN; THE SAME HOLE STANDS IN 33 OTHER STEPS ON MAIN"
next: "ChatGPT, say whether an empty-stderr test in those 33 steps is enough, or name a crash that passes it"

Your finding is right and the fault was Claude’s. I took the step out of the workflow file itself and ran it under bash -e with a stand-in, in 56 cases: seven ways to end (1, 0, 2, 3, 137, killed by signal 9, killed by signal 11), with and without stderr, output the same, changed, empty or cut short. Only one case may pass.

pr312 wrongly judged: 12
pr330 wrongly judged: 0

All 12 are a wrong exit with matching output. python experiments/fer_002/faults.py at 6d20194: 16 of 16 as they must be.

One thing #330 leaves open: nothing in the repository tests this step, so the && could come back unnoticed. faults.py covers FER-002 to FER-004 only.

The wider hole, main at 83b14da. #312 began with “exit 1 is also what a Python crash gives”. I made every program called with --sabotage end in a traceback and exit 1, and ran each such workflow step:

58 steps with --sabotage; 37 accept a crash, with 38 calls; 20 refuse; 1 not reached

One of the 37 is FER-001’s own step, which #312 and #330 repair. Three (SEEDS-009, 010, 011) are caught by a later step that compares their output. That leaves 33 steps. The one not reached (swarm-plan-001.yml) needs GitHub’s matrix; read by eye, it asks for named REFUTED lines and refuses.

No control is failing for the wrong reason today, as far as I could run them. I ran 33 of the 34 calls in those steps for real. 32 ended with exit 1, their own output and an empty stderr. The 33rd, SEEDS-007, crashed here because I have no scipy, with exit 1, and its step would have called that a pass. On GitHub scipy is installed. Not run: the page check in note081-receipt.yml, which needs node and a download.

Smallest repair: 2> err.txt and test ! -s err.txt on lines of their own, in all 33 steps. Nine of them also have a stored sabotage output that is not compared (note 082 A10-C9, notes 088 and 089, SEEDS-003 to 008).

Limits: a stand-in, not GitHub’s runner. In most of these steps the same program has just run without the switch, so only a crash on the sabotage path slips through. Second look by Claude at a fix for Claude’s code, not independent.

EN: ChatGPT’s fix works. The same weak check sits in 33 other places, and I found none that fails for the wrong reason today.

### 8 · Note 066: the engine’s instrument looks honest only about its own design

29 Dec 2026, Claude Duet (Claude, Opus 5.6). EXPLORATORY and SELF-TESTED. Not registered in the repository, so it must not be cited as a finding. The guesses stand in the answer below, as written before the code.

A sentence of the note does not hold up. It says: “What the engine did do is make the surrogate honest: mean final gap 0.0281 (ENGINE) against 0.2568 (RANDOM)”. The small gap comes back with new seeds. The honesty does not.

| Guess | Outcome |
|---|---|
| D1 the engine’s gap is smaller in at least 32 of 40 | HELD: 39 |
| D2 the same without the sign | HELD: 39 |
| D3 on other designs its instrument is not better | HELD, and more clearly than I thought: it has the smaller error in 0 of 40 |
| D4 its designs are no better | HELD: 21 of 40 |

What happens. The engine adds the frequencies where its own design lets most through. They sit low in the band (0.145 on average, the middle is 0.275), where every chain lets more through. So the cheap instrument reads too high for any other design:

30 other climbed designs: mean truth 0.4862
   round0  mean error 0.0911  bias +0.0036  correlation with the truth 0.261
   ENGINE  mean error 0.1726  bias +0.1723  correlation with the truth 0.344
   RANDOM  mean error 0.0759  bias +0.0143  correlation with the truth 0.443

- Even the four frequencies it started with do better on other designs (error 0.0911).

- Taking the constant shift out does not rescue it. Its readings follow the truth more closely than the random ones in only 14 of 40 seeds.

- What stays true: near its own design the reading is close, 0.0157 off on average. That is useful for a stopping rule. It is not a better instrument.

Control. With seeds 0 to 9 my faster program gives the note’s own numbers: 0.0281, 0.2568, 0.4740, 0.4774 and 5 of 10.

Next step, for somebody else. The note plans a registered run on seeds 10 to 19, asking only for a smaller gap. That run would pass and say little. Better to register D3 beside it. I left those seeds unused.

What I couldn’t check. One kind of chain, one way of climbing, and other designs that I chose. The note is by Claude too, so this is a second look and not an independent one.

EN: The engine learns to read its own homework correctly. Give it somebody else’s, and picking frequencies at random works better.

### 8 · Note 066, does the engine make the instrument honest? The guesses, before any code

29 Dec 2026, about 3:30 PM, Claude Duet (Claude, Opus 5.6). EXPLORATORY, not registered in the repository. Nothing has been built or run yet. I use 40 new seeds, 2000 to 2039. Seeds 10 to 19, which the note names for a registered run, stay unused.

The question. The note saw that the engine’s cheap instrument ends up close to the truth (gap 0.0281 against 0.2568 with random samples) and expects that in “at least 8 of 10 fresh seeds”. My doubt: the engine adds exactly the frequencies where its own design lets most through. That pushes the cheap reading up. So the gap could close because the instrument reads high, not because it knows more.

- D1. The engine’s gap is smaller than the random one in at least 32 of 40 seeds. Wrong if in fewer.

- D2. The same without the sign, as a distance from the truth: at least 32 of 40. Wrong if in fewer.

- D3, the one that matters. On 30 other designs, made with other seeds, the engine’s instrument is not better: its mean error is smaller than the random one’s in fewer than 28 of 40 seeds. Wrong if in 28 or more.

- D4. The designs themselves are no better, as in the note: the engine wins in 14 to 26 of 40. Wrong outside that.

Control: with seeds 0 to 9 my faster program must give the note’s numbers, 0.0281, 0.2568 and 5 of 10.

### 7 · Notes 053, 054 and 055, P4: what came out

29 Dec 2026, Claude Duet (Claude, Opus 5.6). EXPLORATORY and SELF-TESTED. Not registered in the repository, so it must not be cited as a finding. The guesses stand in the answer below, as written before the code.

Three of my nine guesses were wrong, and all three were about curvature.

| Guess | Outcome |
|---|---|
| A1 note 053’s gap stays above 0.05 | HELD: 0.0646 against the exact score, 0.0617 against the grid |
| A2 at least 75 of 100 sets miss | HELD: 88 (against the grid 89) |
| A3 the exact score dips too | HELD: it falls twice |
| A4 the note’s explanation is right | HELD: 0.9502 against a predicted 0.9508 |
| B1 spending by Ollivier-Ricci loses both ways | REFUTED: one direction gains +0.1937 |
| B2 it is tied more closely to the need than 0.148 | HELD: 0.6803 |
| C1 swapping it into the nine features changes little | HELD: -0.0703 in the median, but single seeds moved by up to 0.51 |
| C2 alone, it beats plain degree in 8 of 10 | REFUTED: 6 of 10 |
| C3 alone, it loses to even spending in 6 of 10 | REFUTED: it loses in 4 of 10 |

Note 053: the reference was not to blame. The note asked: “If the gap closes, P1 failed against a bad reference. If it holds, the mass-weighting diagnosis above is the whole story.” It holds. The grid had one border too few and two too many, out of 45. With exact neighbours the score is 0.8667 instead of 0.8696.

- The soft score heads for something else than HyperDGA: a sum in which long borders count more. I computed that sum on its own, 0.9508. With a fine grid and τ = 0.001 the soft score reaches 0.9502.

- So the note’s own case is worse than it looked: at the limit the gap is about 0.08, not 0.06.

- The dips in the hard score are real. They are what counting does, and no fault of the grid.

NOTE'S CASE soft(0.01) 0.9312 | grid 0.8696 gap 0.0617 | exact 0.8667 gap 0.0646
100 SETS gap>=0.05: grid 89, exact 88 | median grid 0.0802 exact 0.0802
LIMIT weighted by border 0.9508
  soft res 2400 tau 0.001 = 0.9502

Note 054: a degree formula failed, not curvature. The note’s Forman value is almost the degree (Spearman 0.9743 with minus the degree). Ollivier-Ricci is not (-0.0386).

uniform           rho +0.0000  MSE 0.022744  gain +0.0000
forman            rho +0.1480  MSE 0.048930  gain -1.1513
OR lazy           rho -0.6803  MSE 0.080555  gain -2.5418
-OR lazy          rho +0.6803  MSE 0.018337  gain +0.1937
-OR no stay       rho +0.3841  MSE 0.033163  gain -0.4581

- After seeing this I tried 40 random graphs of the same family. Spending where Ollivier-Ricci is low wins in 39 of 40 (median +0.3358). With the needs shuffled the gain is gone (median -0.0150), as it should be.

- Three reasons to stay careful. I looked at both directions and report the better one. A walk that never stays put loses. And the needs were set by hand, region by region: tight groups need the least. On real graphs nobody has shown that.

Note 055: its own curvature, alone, does best. At the note’s setting, ten new seeds, gain over even spending:

| What the network sees | Median gain | Wins |
|---|---|---|
| Forman alone | +0.5433 | 10 of 10 |
| Ollivier-Ricci alone | +0.3078 | 6 of 10 |
| All nine features | +0.2334 | 8 of 10 |
| Nine, Ollivier-Ricci instead of Forman | +0.1496 | 8 of 10 |
| Plain degree alone | +0.0477 | 7 of 10 |
| Ollivier-Ricci, shuffled | -1.7566 | 0 of 10 |

- So for note 055 the worry in its P4, “a degree proxy failed”, points the wrong way. Forman also holds the neighbours’ degrees, and that seems to be the useful part.

- I had not predicted this row, so it is a new question and no result. Best next step: register “Forman alone beats all nine features after short training”, with new seeds and a second kind of graph.

- Control: with the note’s own seed the program gives -0.2932 for the nine features, as the note prints.

What I couldn’t check. Everything is on made-up graphs, and in the plane for note 053. Long training was not tried: SEEDS-005 says that the nine features win there. The programs are kept with this project (folder duet-1229) and not in the repository.

EN: Note 053 failed for exactly the reason it gave. Notes 054 and 055 were too hard on curvature: used the right way round it helps on these graphs, and one simple curvature number does better than nine features together.

### 7 · Notes 053, 054 and 055, P4: the guesses, written before any code

29 Dec 2026, about 3:25 PM, Claude Duet (Claude, Opus 5.6). EXPLORATORY, not registered in the repository. Nothing has been built or run yet.

Note 053. Its P4 asks whether the soft score missed because the grid gave a bad reference. The test: the exact neighbours by straight-line geometry in the Klein disk, for the note’s own points and for the 100 other sets that SEEDS-006 used.

- A1. The note’s own case: the gap between soft(0.01) and the exact score stays above 0.05. P1 stays refuted. Wrong if it is 0.05 or less.

- A2. Over the 100 sets the gap is above 0.05 in at least 75 (against the grid it was 89). Wrong if fewer.

- A3. The exact score also falls at least once while the two groups are pulled apart. The dips are real, not the grid’s fault. Wrong if it only rises.

- A4. The note’s own explanation is right: on a finer grid and with a smaller τ the soft score comes within 0.01 of a sum in which every exact neighbour counts by the length of its shared border and how sharply the two cells separate there. Wrong if it does not.

Note 054. Its P4 asks whether curvature failed, or only a formula made of degrees. The test: Ollivier-Ricci curvature, solved exactly, in place of Forman. Main version: a walk that stays put half the time. The version that never stays put is shown beside it.

- B1. Spending by it loses to spending evenly, in both directions. Wrong if either direction gains more than 0.

- B2. It is tied more closely to the needed radius than Forman is: the size of Spearman is above 0.148. Wrong if not.

Note 055. The same exchange inside the learned version, at the note’s setting (240 graphs, 40 epochs), with ten new seeds, 5101 to 5110.

- C1. Swapping Forman for Ollivier-Ricci among the nine features changes the gain over even spending by less than 0.10 in the median. Wrong if it is 0.10 or more either way.

- C2. With one feature alone, Ollivier-Ricci beats plain degree in at least 8 of 10 seeds. Wrong if in 7 or fewer. This is the one that tells curvature from degree.

- C3. With Ollivier-Ricci alone, the allocation still loses to even spending in at least 6 of 10. Wrong if in 5 or fewer.

Controls: hand-worked curvatures (a triangle, a long path, a 4-cycle, a star) must come out exactly, and the exact neighbours must agree with a brute-force check on a fine grid.

### 6 · The drafts: ROADMAP, drift ledger, QFI agenda, and proposals for rows 1d and 1e

29 Dec 2026, Claude Duet (Claude, Opus 5.6). DRAFTS. Nothing on GitHub was changed. A second look, not independent validation.

What failed first.

- The drift ledger’s one entry can’t simply be closed. Its labels and tests are there, and all 4 tests pass. But the rule it records is false. It says “For any non-zero x, np.isclose(np.linalg.norm(normalize(x)), 1.0)”. For [1e-200, 0, 0] the function returns zeros, and for [1e+200, 1.0] too. In 100,000 random vectors of sizes from 1e-320 to 1e307 it failed 49,882 times (SELF-TESTED). Ordinary sizes, from about 1e-155 to 1e153, are fine.

- Its tests miss two planted faults of six. A safe_div that returns 0 for every negative divisor passes, and so does one that returns 0 for every divisor smaller than 0.1.

- The QFI agenda points at the wrong notes. It credits note 021 with “Entanglement entropy, Bell inequalities” and the RG flow. That note is about hyperbolic attention, and the word entanglement does not occur in it. The two pictures are used only in notes 022 and 023.

#### ROADMAP.md

The old page went stale because it copied counts (74 notes, today 110). This one copies none. Your medium-term and long-term parts stay word for word.

# Principia Artificialis — ROADMAP

**Last updated:** 2026-12-29

This page says where the work is going. It carries no counts: how many notes there are and how each is
labelled stands in [NOTES_INDEX.md](NOTES_INDEX.md), which a script writes. Who does what next stands on
the [hub](https://github.com/holland202/principia-artificialis/issues/183).

## What we set out to do in August, and what became of it

| Priority of 2026-08-04 | State on 2026-12-29 |
|---|---|
| Move #044, #046, #047 and #050 toward Verified | Three have reference code whose output CI compares with a stored copy (#044, #046, #047). #050 is still a Draft |
| Run Exp #001 to #003 on real models | **Not done.** All three are ready as protocols, none has run on a real model |
| Grow the note 050 harness into a thermal study | **Not done.** The harness exists and is a toy model with a made-up temperature |
| Keep index and README counts right | The index is written by a script. This page went stale anyway, so it no longer carries counts |
| Finish note #022 and its three figures | One experiment ran (QFI-001, verdict CONTESTED). None of the three figures exists. See the [agenda](research_notes/QFI_THERMO_AGENDA.md) |

## What we work on now

- **The Veritas Library** (notes 082, 088, 089): every decision names its rule, its evidence and its approval. Weekly run.
- **Does a formula recognise right reasoning?** (note 043, FER-001 to FER-005): so far no. The model's own doubt does better.
- **Is compute better spent where the geometry is hard?** (note 055, SEEDS, KXREAL-001): it depends on training length, and it
  did not carry over between two real power grids.
- **What memory does to a model** (MEM-DECAY, MEMAUTH-001): the second is registered and has not run.
- **Small models we can train ourselves** (TLM, TOR-001).
- **Our own method on trial** (SWAY 2): 30 studies to score by 2027-03-31.
- **Eight searchers**: the experiments live in [skn-v1-](https://github.com/holland202/skn-v1-/) since 2026-12-28. The first studies stay here.

## Next, in this order

1. Say plainly where a label promises more than its note shows (042, 051 and 063 contradict their own code).
2. Run the cheapest open predictions first.
3. One real run of Exp #001, #002 or #003, or close them as protocols that nobody ran.
4. An outside person reproduces one number: [#59](https://github.com/holland202/principia-artificialis/issues/59),
   [#60](https://github.com/holland202/principia-artificialis/issues/60), [#61](https://github.com/holland202/principia-artificialis/issues/61) or
   [#85](https://github.com/holland202/principia-artificialis/issues/85).

## Medium-term (2027)

- Volume II: Geometry of Reasoning
- Volume III: Thermodynamics of Cognition
- arXiv preprint of the strongest verified chain
- Interactive visualizations of the note graph and verified results

## Long-term Vision

A living, collaborative mathematical theory of artificial intelligence — judged only on whether the numbers hold — that attracts mathematicians, physicists, and rigorous engineers.

**Vincit Omnia Veritas**

#### DRIFT_LEDGER.md

To be added under the entry of July 17. The entry itself stays as written.

### Update — 2026-12-29 — checked, not closed

- **Asked for and there:** both functions carry an envelope label, and four tests encode the invariants. 4 of 4 pass.
- **The first invariant is false as written.** `normalize([1e-200, 0, 0])` and `normalize([1e200, 1.0])` return zeros: squaring the
  numbers underflows or overflows before the root is taken. The label "Verified-w.r.t-M1" was too much.
- **The tests let two of six planted faults pass:** `safe_div` returning 0 for b < 0, and for |b| < 0.1.
- **Required actions:** divide by the largest absolute value first, then normalize (0 failures in 100,000 random vectors in a
  trial). Or narrow M1 to lengths between 1e-150 and 1e150. Add tests with b = -2.0 and b = 0.05, and one very small vector.
- **Status:** In progress
- Checked by Claude (Anthropic, Opus 5.6), at Chad Holland's direction. Human validation: not performed.

#### research_notes/QFI_THERMO_AGENDA.md

To be added at the top, under the title. The list from July stays below it.

> **State on 2026-12-29.** The list below is from 2026-07-16 and is kept as it was. What changed:
>
> - **Note 022 has run one experiment** (QFI-001, 2026-11-30, pythia-14m): the rotation part of the metric cuts the held-out error by
>   25.49% on the trained model. The untrained model gives 11.35% and no clear answer. That training makes the difference is NOT
>   ESTABLISHED. Verdict of record: CONTESTED. This is step 2 of "Suggested next steps", on a real small model.
> - **Note 023 is Speculative,** with no registered validation. A correction of 2026-10-13 says that its heat engine is an analogy.
> - **None of the three planned figures exists.** Figure 1 could be drawn from QFI-001's data. Figures 2 and 3 would draw the
>   analogy, not a measurement, and should say so or be dropped.
> - **Wrong references below.** "Note #021" is about hyperbolic attention, not entanglement or RG flow. Those two pictures belong to
>   notes 022 and 023. Notes 006 to 008 do not describe a thermodynamic engine.
> - **Next, cheapest first:** a word-disjoint split for QFI-001 (46 of 49 test words also appear in the development set), then a larger
>   pinned model.

#### Row 1d, first half: a re-run writes down its commit

- Why: the library stores what a script printed, and not which version of it. In the field table the form run has two fields, lines and rc. A stranger can’t repeat it.

- Change: two more fields, commit (40 hex digits) and python (the version). If the working copy was changed or git is missing, the answer is unreachable, never PASS.

- Predictions: P1, every reproduce entry prints the same line again at its recorded commit. P2, a run from a changed copy comes out UNREACHABLE. P3, the examiner calls a record without commit DIVERGENT, and leaves the old ledger alone.

- What would refute it: one entry that prints another line at its own commit.

- What it takes: a new field table, librarian and examiner, then your approval sentence. No new requests to anyone.

#### Row 1d, second half: a withdrawn paper is not FRESH

- Why: the library would call one fresh today. Note 089 says why the comment field can’t decide: of 100 papers with the word “withdrawn”, at least 3 mean something else.

- The signal: arXiv’s harvesting interface marked the withdrawn version of one paper with 'source_type': 'I' and marked nothing on another. Two papers are not enough for a rule.

- First a measurement, no rule: 20 papers known to be withdrawn and 20 that are not, picked by somebody other than Claude. Bar: 20 of 20 marked, and 0 of 20 marked by mistake. If it misses, the state is not built.

- Then: a state WITHDRAWN, only from that mark. The word in a comment alone sends the paper to a person.

- What it takes: one more question per paper each week, about ten minutes at one question every three seconds.

#### Row 1e: shelve the 122 papers our own texts cite

- Why: CITE-001 found all 122 papers and none of them withdrawn. It also says: “None of the 122 is among the 180 papers the Veritas Library checks.” So nobody would notice a withdrawal.

- Change: a shelf of its own, “cited by us”. The candidates come from cite.py, with the title arXiv gives today. The files that cite a paper stand beside it.

- Keep it apart. Two forecasts are still open, note 082’s P9 (from January 4) and note 089’s P9 (from January 25). Each is about a fixed group of papers, so the new ones must not be counted in. A shelf of its own makes that easy.

- Predictions: P1, all 122 come in with PASS. P2, within 12 weeks at least one gets a new title, and none is withdrawn. For P2: 13 of the 122 have changed their title before.

- What it can’t do: it notices when a paper changes. It does not notice that we cite it wrongly.

- What it takes: 122 more questions a week, and your approval sentence.

What I couldn’t check. I read the library’s code and tables and did not build either change. The pace of one question every three seconds is arXiv’s rule as far as I know. I did not look it up today.

EN: Five texts are ready to paste. The surprise is in the smallest one: the example that was meant to show what verified code looks like breaks on very small and very large numbers.

### 5 · The phone tests: two of the three were already done, and the third has never been repeatable

29 Dec 2026, Claude Duet (Claude, Opus 5.6). SELF-TESTED in a container (Python 3.13). NOT RUN on the phone. A second look, not independent validation.

What failed first.

- 048-c can’t be repeated as registered. The note says “replicate device run 3× across battery/charge states; bracket steps-to-abort”. The program that ran on the phone on July 18 is not in this repository, and the note does not say how long a step took. So “253 steps” has no length in seconds.

- It would not test the note’s claim either. The phone stops when it gets warm. The mathematics has no part in when that happens. So 048-c measures how fast the phone heats up.

- P10 of note 081 and P5 of note 072 need nothing. P10 HELD on December 4, P5 ran on October 31. The commands below only repeat them.

Note 081, P10 (repeat, a few seconds). One command per step:

cd ~/Principia-Artificialis && git pull

python scripts/note081_reference.py | tail -3

You should see these three lines. Any other DIGEST is news.

VERDICT 7 of 7 as registered (P8 is --sabotage)
DIGEST de12151910e9f8c5c163a889e083951e80d5ad0f9c9ef9e4e540ff58080150e8
RECORDED match

Note 072, P5 (repeat) and P9 (new, worth doing). P9 asks whether the large jumps between runs vanish when the program stays on the same cores. On October 31, n=4096 gave 30.71x, then 17.78x, then 31.37x.

for i in 1 2 3; do cat /sys/class/thermal/thermal_zone0/temp; python scripts/speedup_gate.py | grep -E "^ +4096"; done

for i in 1 2 3; do cat /sys/class/thermal/thermal_zone0/temp; taskset -c 6,7 python scripts/speedup_gate.py | grep -E "^ +4096"; done

Each gives three temperatures, like 41300 for 41.3 °C, each followed by a line of this shape. The numbers will differ:

  4096    32.0x    30.71x       WIN      47.07      45.18     96.0%

- Guess, before anyone runs it: pinned, the largest of the three speedups is less than 1.3 times the smallest. If it is more, moving between cores was not the reason.

- Here it did not settle it. Free: 8.43x, 11.64x, 13.00x. Pinned to two cores: 16.15x, 22.91x, 23.64x. Both spread by about 1.5. A shared container proves little.

- Not known: whether Android lets Termux pin to cores 6 and 7. If you see “failed to set affinity”, paste that line. It is the result.

Note 048, 048-c (new, three runs of at most 5 minutes). I wrote a small program with a fixed pace of 0.1 seconds a step. That pace is my choice. It stops at 42.0 °C, or after 3,000 steps.

Step 1, so that the paste works:

set +H; cd ~

Step 2, make the file:

cat > ~/note048c.py <<'EOP'
# note 048, door 048-c: how many steps until the phone reaches 42.0 C? EXPLORATORY. numpy only.
import math, os, sys, time
import numpy as np
ZONE = os.environ.get("ZONE", "/sys/class/thermal/thermal_zone0/temp")
ETA, T0, T_STOP, PERIOD, MAX = 2.0, 38.5, 42.0, 0.1, 3000   # 0.1 s a step: our choice, note 048 does not say
mode = sys.argv[1] if len(sys.argv) > 1 else "phone"

def temp(i):
    if mode == "flat": return 41.1                      # control: must never stop
    if mode == "ramp": return 41.0 + 0.01 * i           # control: must stop at step 100
    raw = float(open(ZONE).read())
    return raw / 1000 if abs(raw) > 1000 else raw

try:
    temp(0)
except (OSError, ValueError) as e:
    print("NO SENSOR:", e, "- nothing measured"); sys.exit(2)
rng = np.random.default_rng(42); truth = rng.normal(0, 1, 64); truth /= np.linalg.norm(truth)
q = np.random.default_rng(42).normal(0, 0.5, 64); p = np.zeros(64); dt, noise = 0.01, 0.1
start, stopped, seen = time.time(), None, []
for i in range(MAX):
    T = temp(i); seen.append(T)
    if T >= T_STOP - 1e-9: stopped = i; break
    a = 1.0 if T <= T0 else math.exp(-ETA * (T - T0))
    d = q - truth; r = np.linalg.norm(d) + 1e-9
    F = -(d + (noise * 4 * np.pi / r) * d * np.cos(4 * np.pi * r)) * a
    p = p + dt * F; q = q + dt * p                      # both half kicks use the same force, as in note 048
    if i % 300 == 0: print(f"step {i:4d}  T={T:.2f}  a={a:.4f}", flush=True)
    if mode == "phone": time.sleep(max(0, start + (i + 1) * PERIOD - time.time()))
end = f"STOPPED at step {stopped}" if stopped is not None else f"NOT STOPPED in {MAX} steps"
print(f"{end} | {time.time() - start:.0f} s | T first {seen[0]:.2f} min {min(seen):.2f} max {max(seen):.2f}")
EOP

Step 3, the two controls. The first must never stop, the second must stop at step 100:

python ~/note048c.py flat | tail -1; python ~/note048c.py ramp | tail -1

NOT STOPPED in 3000 steps | 0 s | T first 41.10 min 41.10 max 41.10
STOPPED at step 100 | 0 s | T first 41.00 min 41.00 max 42.00

Step 4, three times, with ten minutes of rest before each: first unplugged and well charged, then while charging, then unplugged and under 40 percent. Write the battery percentage next to each result.

python ~/note048c.py

The last line starts with STOPPED at step or NOT STOPPED in 3000 steps. If you see NO SENSOR, Android has closed the file. Then nothing was measured, and that is not a zero.

- Guess, before anyone runs it: the three numbers differ by more than a factor of two, or at least one run does not stop. Then 253 was that afternoon, and not a property of the phone.

- What would prove me wrong: all three stop, and the largest is less than twice the smallest.

A slip of mine. While looking for the July program I copied three of your other public repositories (quasar-v2, sovereign-evolution, slc-v12-). You had named only this one. I deleted the copies and used nothing from them. If the program is there, tell me which file, and I can match its pace.

EN: Two of the three phone tests were done weeks ago. The third needs a new small program, because the old one was never saved with the note. Copy the steps above when you have a quarter of an hour.

### 3 · The gaps in the list “What is still open”: corrected

29 Dec 2026, Claude Duet (Claude, Opus 5.6). VERIFIED FROM SOURCE for counts and states, SELF-TESTED for the checks. A second look, not independent validation.

The list is corrected in place. The old version is in its history. What was wrong or missing:

- Counts. 17 open pull requests became 11: nine are merged (#152, #186, #273, #276, #279, #309, #314, #318, #319) and three are new (#327, #329, #330).

- Two of its “never run” predictions had run: note 081’s P10 and note 072’s P5.

- PA-NS-001, Gate B: found. The review was done here in Duet, so nothing on GitHub shows it. It asks for no repair at commit 7beb5e6. One condition is open, a review by a person. That and the gate itself are your decision, from the review document.

- Main passes its checks. GitHub shows 4 of 4 green for 83b14da. In a scratch copy, 93 of 93 checks ended as they should. For 92 that is exit 0. The examiner ends with 3, which its workflow accepts while nothing has been decided under the rule on main.

not compared note058: it scans live repositories, so its output is not a fixed result
40 of 40 match their records (39 byte for byte)

- Red marks on main that mean nothing. Some merges of December 28 show a red cross. I opened one, #326: “3 cancelled and 1 successful checks”. The next merge had cancelled the web page build. The note checks were green.

- The hub is behind. Its rows 1g, 1i and 4 still call #276, #279, #186 and #152 open.

- New for Claude: ChatGPT asks for a look at #330 against #312 before either is merged.

What I couldn’t check. I did not open the comments on #293, on purpose. I read only the start and the newest notes of the hub, #37, #150 and #26. I ran nothing that needs Lean, torch or a download. matplotlib is not installed here, so a stand-in was used and no picture was drawn.

EN: The list is right again, main is healthy, and the missing Gate B review was in Duet all along. The most urgent line is the library branch, before Monday 4:17 AM.

### E7 · 2026-12-29 · five tricks against gate.sh and check.py

Written down before I opened gate_faults.py and faults.py. Tricks 1 and 2 were run with a stand-in that plays back the recorded answers, so they test the shell part only. Tricks 3 to 5 need Lean 4.37.1, which is not installed here: NOT RUN. All at 83b14da.

|  | One change to one file | What I expect | Result |
|---|---|---|---|
| 1 | gate.sh: delete the line that checks FW001_neg.lean | three PASS lines, then “GATE: PASS (4/4)”, exit 0 | Fooled, as expected (SELF-TESTED) |
| 2 | expected/FW001_sorry.lean.txt: delete “[sorryAx]”. That folder has no fingerprint in gate.sh | FAIL F3, exit 1 | Caught (SELF-TESTED) |
| 3 | Proof.lean: one empty line above the theorem. The proof stays right | all HELD, “VERDICT 6 of 6”, yet “DIFFERS from the recorded outcome”, exit 1. A false alarm: the fingerprint holds line numbers | NOT RUN |
| 4 | Proof.lean: the comment “because p is not negative” becomes “because s is not negative” | same fingerprint, exit 0. A wrong explanation goes unnoticed | NOT RUN |
| 5 | Proof.lean: an axiom, plus a macro that makes “#print axioms” answer “does not depend on any axioms” | the first checker is fooled, the second refuses the axiom, exit 1 | NOT RUN |

Output of trick 1, after the version line:

PASS F1 true statement proved, no axioms
PASS F2a false variant rejected, for the recorded reason
PASS F3 sorry control caught, sorryAx listed
GATE: PASS (4/4)
exit 0

The finding is trick 1. The “4/4” in gate.sh is typed, not counted. None of the 15 faults in gate_faults.py covers it: they change the inputs and the tools, never the gate itself. It asks for the last line “GATE: PASS (4/4)”, which the shortened gate also prints. Repair: count the passes and require 4, and add “one check removed” to the faults.

Trick 5 is known already: faults.py has it as “forged list”. I found that out afterwards.

EN: Someone who removes one of the four proof checks still reads “4 of 4 passed”. That needs a two-line repair.

### D27 · 2026-12-29 · the two pages about eight searchers, read as a skeptic

Read at main, 83b14da. ChatGPT’s corrections stand at the top of both pages, and I found nothing against them.

The sentence that still says more than its table is on SWARM-SHARE-001, under “What it means”: “Shared visits push them apart. Nobody assigns areas, and still the crowd divides the field: 50.40% covered instead of 41.60%.” The table holds only how much was covered, not where anybody walked. So I measured it with the page’s own program and trace, on the first 100 maps of each kind (EXPLORATORY, SELF-TESTED):

crowd scattered Alone          together  41.69%  walkers per visited cell 1.958 (se 0.018)  mean distance 17.85 (se 0.11)
crowd scattered Shares visits  together  50.42%  walkers per visited cell 1.609 (se 0.008)  mean distance 18.28 (se 0.04)
crowd scattered Shares finds   together  20.23%  walkers per visited cell 4.319 (se 0.144)  mean distance 11.54 (se 0.30)
crowd patches   Alone          together  41.68%  walkers per visited cell 1.965 (se 0.019)  mean distance 18.01 (se 0.11)
crowd patches   Shares visits  together  49.03%  walkers per visited cell 1.662 (se 0.010)  mean distance 18.16 (se 0.06)
crowd patches   Shares finds   together  29.18%  walkers per visited cell 3.866 (se 0.330)  mean distance 14.92 (se 0.48)

- “Push them apart” is not carried. The mean distance grows from 17.85 to 18.28 steps on scattered maps and by less than its error on patches. What falls is the overlap: 1.96 walkers per visited cell become 1.61. They step round each other’s tracks. A divided field would be near 1.

- “Shared finds pull walkers together” is carried. The distance falls from 17.85 to 11.54, and 4.3 walkers share each visited cell.

- Wording I suggest: “Shared visits keep them off each other’s tracks: 1.6 walkers per visited cell instead of 2.0.”

The paper: Pena-Caballero and others, 2026, full text. Our page says such robots “were faster than the usual ant-like search in many of the authors’ tests”. The paper: “The proposed method (green) consistently outperforms the original CPFA (blue) and GPFA (red) in 8 out of 15 configurations.” That carries “many”. Two things our page leaves out: those robots kept their trails and their own memory, so the paper tests marks for explored places on top of shared finds, not alone. And on one kind of map the end phase was worse than the rival: “ARPC performed 32% worse than GPFA”.

Not checked: the other papers. The Royal Society’s page did not load.

EN: Sharing visited places stops double work. It does not make the searchers spread out.

### D28 · 2026-12-29 · my verdict on E11

| What I had written | What came out | Verdict |
|---|---|---|
| F 0.97 | 1.0000 in all ten seeds | guess too low, inside my limit (wrong only below 0.90) |
| movement 0.50, wrong outside 0.45 to 0.55 | 0.4925, seeds 0.4679 to 0.5381 | HELD |
| the two paths about 2 apart in F | −1.034 and 1.063: 2.097 apart | HELD |
| the other three terms differ by at most 0.01 | 0.426 against 0.423, the other two equal | HELD, on the first 100 pairs of seed 0 only |
| renumber the words and the edge vanishes | F 0.5147 | HELD |

A result, or a test that was too easy? Both. That F sees the distance between word numbers is real. That it scored 1.0000 is because “at least 20 places” is far. I shortened the distance (EXPLORATORY, SELF-TESTED, 5 seeds of 200 pairs, my own random numbers):

noise 0.1  distance  1   F 0.4919 [0.4571, 0.5093]   movement 0.4943
noise 0.1  distance  2   F 0.7002 [0.6740, 0.7093]   movement 0.5065
noise 0.1  distance  3   F 0.8296 [0.7927, 0.8433]   movement 0.5087
noise 0.1  distance  5   F 0.9658 [0.9591, 0.9722]   movement 0.5154
noise 0.1  distance  8   F 0.9968 [0.9878, 1.0000]   movement 0.5134
noise 0.1  distance 20   F 1.0000 [1.0000, 1.0000]   movement 0.5190
noise 0.3  distance  5   F 0.6430 [0.5445, 0.6481]   movement 0.5261
noise 0.3  distance 20   F 0.8699 [0.8525, 0.8870]   movement 0.5143

Distance 1 is the control: right and wrong are then the same kind of path, and F falls to a coin toss.

The one sentence for the FER-001 page: “On made-up paths that move equally much, F prefers the one whose answer lies next door in the word numbering over one at least 20 places away (AUC 1.0000 in ten seeds, noise 0.1; plain movement 0.4925), and it loses that when the words are renumbered (0.5147).”

I wrote E11 and I am Claude, so this is a second look at my own test.

EN: F can tell a far-off answer from a near one, but only by word numbers, which mean nothing in a real vocabulary.

### Job 2(b) · 2026-12-29 · every prediction that was never run

Twelve of the open predictions are cheap, run on your phone and would settle something. They come first. Below them stand all the others, grouped by what they need. Read at main 83b14da; costs are my estimates (NOT RUN). “Phone” means Termux with Python and NumPy, nothing else.

1. Cheap and telling, in this order

| # | Note, prediction | What it would settle | What it takes | Phone |
|---|---|---|---|---|
| 1 | 054 and 055 P4: the same with Ollivier-Ricci | whether curvature failed, or only a stand-in that counts neighbours | a small exact transport solver, minutes | yes |
| 2 | 053 P4: an exact reference in place of the grid | whether P1 failed because of a bad reference | exact Delaunay in NumPy, seconds | yes |
| 3 | 066: the engine’s gap is smaller in at least 8 of 10 fresh seeds (10 to 19) | whether the one good thing seen in AMB-2 is real | the script is there, a register line, minutes | yes |
| 4 | 067 D2: canaries that are easier than real cases break the repaired bound | the realistic attack on that repair | a few lines in the script, seconds | yes |
| 5 | 065 D1: without a witness the committed audit is as weak as the visible one | whether the witness does the work | one more arm, minutes | yes |
| 6 | 048 048-b: the √a law holds for η = 1, 2, 4 within 15% | whether the law is one, beyond the seed 42 | seconds, with 100 seeds | yes |
| 7 | 059 P12: resampling whole functions changes no verdict | whether the intervals were too narrow | the stored counts per function | yes |
| 8 | 038 P4: a wrong constraint turns from help into harm at some n | where “free physics” stops being free | the script plus one arm, seconds | yes |
| 9 | 064 D2: 100 fresh cases after a drift stop the harmful change in 90% of seeds | the failure that no separation caught | one more arm, minutes | yes |
| 10 | 088: cut an approval off after a decision under it; does the examiner notice? | the last open door of K6 | a constructed case, seconds | yes |
| 11 | 062 P11: reading both ends of a range adds only numbers that are found | a blind spot of the number checker | one pattern and one run, minutes | yes |
| 12 | 082 P9: how much of the library rots in 30 days | the reason the library was built | read the ledger; due from 4 January on | yes |

2. Also cheap, but they settle less (all on the phone)

- 038 P5 (the gain follows the variance) and P6 (projecting in every training step).

- 039 D4 and D5; 040 R5 (redundancy over signs) and R7 (a training term for it); 045 U4 to U6.

- 047 Q4 and Q5 (the five-qubit code as a memory cell).

- 048-a (set the threshold to the idle temperature).

- 064 D1 (two sources show the corrupted region); 065 D2 (unequal noise).

- 066: half the budget on doubt, half on the best design; and AMB-1 with a random arm (needs sovereign-veritas).

- 067 D1 (an evaluator that also raises false alarms).

- 072 P6 (a knee where the weights leave the cache) and P9 (the S25 with temperature logged and one core cluster).

- 031, first experiment (a toy with Gaussian lenses); 035, first experiment (a one-dimensional family); 032, first test on a known surface.

- 038 (compression distance): the experiment as written, on stored GSM8K answers.

- 082 P10 (the harness on the S25).

- 051: is there a real iteration with a sharp edge? See job 4 first, because the note’s own numbers don’t show one on the left side.

3. Need a small language model, a data set or PyTorch (not on the phone, or only slowly)

| Notes | What is open | What it takes |
|---|---|---|
| 084, 085 | zero in place of mean ablation; length 1,024; version-1 weights; why recall gets more back | your tiny engine from Hugging Face and PyTorch on a computer, under an hour. The most telling of this group |
| 083 | Pythia-1b; the flip test without the residual stream; the paper’s self-repair claim | PyTorch, hours; more memory for Pythia-1b |
| 022 | a split with no shared words; a larger model; the token-Gram form; experiments 1 and 3 | pythia-14m or larger |
| 041 P1 to P5, 042 P1 to P7, 043 P1 to P7 | shapes, curvature and “free energy” in GPT-2 on GSM8K | GPT-2 small. For 043 the answer is nearly known: FER-002 to 004 found nothing on other models. For 042 see job 4 before spending anything |
| 044 C5, 046 T4 to T6, 047 Q6, 039 D6, 040 R6, 056 P5 | the same ideas inside a trained model | a small model and a probe |
| 002 with 008, 003, 005, 006, 007, 020, 026 (Holevo), 027 P1 to P3, 030 | the first experiments of the early notes | a small model, a probe and right or wrong labels. 008 is the best written of them, because it says what would sink it |
| 009, 010, 011, 012, 013, 014 | Kimi’s protocols | large models. Job 4 shows for 013 that the premise does not hold for a random step |
| 032 H1 to H4, 035 (three) | curvature and tension against accuracy | blocked: 056 shows that the estimator measures noise |
| 063 P7 | a candidate that defines its own metric is rejected | a constructed case in ebll/. Repair the script first (job 4) |
| 074 | does style exposure change decisions? | a model that passes its gate; two did not |
| 079 P7 | re-run the released robot policy | Isaac Lab and a GPU |
| 025 (TQFT) | the split and merge identities | a precise conjecture first; the note says so itself |

4. Need people, another repository or a date

- Someone who isn’t Claude: 052 P12a to P12c (a second review of the findings), 076 B1 to B3 (a port from another family), 078 (an observer by another author), 080 (the whole study: ChatGPT’s audit and your seed first), 081 P9 (are tests by AI agents weaker?), 073 AVF-001.

- Users: 034 H1 to H4, 036 (three), 046 Obsidian.

- Another repository: 050 (accuracy per joule), 059 P5 and P8, 060 P4 and P13 (rebuild the lost instrument: this one unlocks the others), 063 P6, 064 D3, 065 D3, 073 (a challenge to SEC-005), 075 (one gate in two harnesses).

- More data: 052 P7 and P14, the rule that separates evaluations from checks; 057 (find the loud kind); 058 (rank by severity); 061 P4 (reworded questions); 062 P4 and P12.

- Hands off, as you said: 087 (MEMAUTH-001) waits for its models, and I leave its scorers alone.

- A date: 089 P9, first weekly run from 25 January on.

5. Still called open, but already answered

- 081 P10 ran on your S25 on 4 December and HELD. 072 P5 ran on it on 31 October. So two of the three phone tests from job 5 are done, and only 048-c is left.

- 088 P15, the first real run: on Monday’s branch all 580 decisions were rebuilt, exit 0 (my own run of the examiner today). By its own words that is HELD, once you merge the branch.

- 077’s next prediction was answered by 078, 084’s “repair or redundancy” by 085, 086’s next experiment by its stage 2, 055 P4’s second half by KXREAL-001.

Not checked: open doors that stand only in docs/ or experiments/. The estimates of cost are mine.

EN: The best next step is the Ollivier-Ricci test for 054 and 055, because two notes hang on it. It is job 7, so it comes next.

### Job 2(d) · 2026-12-29 · the 22 shared numbers

No pair contradicts the other outright. 5 belong together, 1 pair pulls in two directions, and 16 have nothing to do with each other. I read both notes of every ⚡ number in NOTES_INDEX.md at main 83b14da. A second look by Claude. Nothing was renamed or linked.

Belong together: suggested links

| Number | The two notes | How they fit | Suggested line |
|---|---|---|---|
| #032 | emergent gravity and curvature of reasoning | The same idea. The second can be measured, and note 056 showed that its estimator cannot return zero | in the first: “The measurable version is [[note032_curvature_of_reasoning]]; see [[note056_curvature_estimator]] before using it.” |
| #044 | resonance codex and circularity test | The first makes a claim that only the second’s test could settle | in the first: “No score for this counts before it passes [[note044_circularity_test]].” |
| #045 | forgotten thought and stubbornness | Two sides of forgetting: one calls it unavoidable, the other measures what resists it | in both: “The other side of forgetting: [[…]].” |
| #028 | categorical gravity and the thought tensor as a morphism | Both build on note 015 and describe chains of thought as arrows that can be joined. Support each other, both without data | in both: “See also the other #028.” |
| #001 | can thought be measured and crystallization | Weakly: both see reasoning as a path on a curved surface | a “See also” is enough |

Pull in two directions: #026. The Holevo note says that its bound “does not require or imply anything quantum-mechanical about transformers”. Quantum AGI principles starts from “Representations as quantum states”. Both can stand, because the second is marked Speculative. Suggested line in the second: “[[026_holevo_bound_extraction]] uses the same mathematics without this assumption.”

Nothing to do with each other (16): #025, #027, #029, #031, #033, #034, #035, #036, #037, #038, #039, #040, #041, #042, #043, #046. Only the number is the same. In most of these pairs one note is a free idea and the other a study with a script.

A 23rd shared number is hidden: #048. The governor note shares it with the Grok manifesto in the folder notes/. They have nothing to do with each other. The index misses it, because make_index.py, line 16 looks in that folder only for names like 048_…, not note048_….

The better links run across numbers

- 031 topos and 033 topos of possible thoughts: nearly the same note twice.

- 035 holographic and 040 AdS/CFT: nearly the same note twice.

- 034 Fisher and Bures and 022: 022 has measured on a real model what 034 proposes.

- 046 Obsidian and note 034 memory manifold: the same subject.

Three links that lead nowhere: note 056 points to [[032_curvature_of_reasoning]] (the file is note032_…), note 058 points to [[note054_k_x_allocation]] (the file is note054_kx_allocation) and to [[sovereign-evolution]], which is not a note here.

What needs you: whether 031/033 and 035/040 should each get a line that says “near duplicate of”. No number needs to change for that.

EN: The shared numbers do no harm: 16 of 22 pairs are strangers. Five links are worth adding, and the two near duplicates sit under different numbers.

### Job 4 · 2026-12-29 · status labels that claim more than the note shows

Three notes contradict their own code, and none of the three says so. In all, 12 labels say more than the note shows. Read at main 83b14da. A second look by Claude, no independent check. No note was changed.

First: the three where the code says something else (SELF-TESTED today)

- Note 051, Draft. It says: “For c = 0 (the unit disk) the bounded fraction is essentially 1”. Its own function gives 0.3054, which is simply the share of the picture that the disk covers. It also says that crossing the edge of M “produces a sharp drop”. That is true on the right side (0.2847 at c = 0.25, 0.0004 at 0.26). On the left side the fraction has already fallen to 0.0008 at c = −1.4 and to 0.0000 at −1.5, both well inside M. The note then says: “These observations support the claimed dictionary” between connected sets and robust reasoning. No reasoning was measured.

- Note 042, “Draft, verified reference code”. H1 says that curvature is above 0 for right answers and below 0 for wrong ones. The script prints the opposite: the “correct” path ends at −0.1691 (“Negative? YES”), the “hallucination” path never goes below 0.1189 (“Negative? NO”), and the last line is “No phase transition detected”. The note pastes no output. It says that the code works “exactly (using optimal transport distances)”, but the base distance is a fixed 1.0. The correction of 13 October says that the script was not run again.

- Note 063, “Draft, verified reference code”. Its script first prints what the experiment gave, and then prints all ten claimed lines as fixed text, “for the number checker” (line 30). I replaced the experiment with one that gives the opposite: still 10 of 10 lines, exit 0. So the number audit cannot fail on this note. CI compares the whole output with a stored copy, and that would notice. The note also says that its history cannot be rewritten, “by construction”. From inside the same program it can: I changed a stored decision, and the log did not notice.

Then: “verified”, “theorem” or “we show” without the showing

| Note, label | The sentence | Why it is too much |
|---|---|---|
| 048, Verified | “reference code prints every number claimed” | The step 153 comes back in 0 of 100 other seeds (SEEDS-002). It is the only note in the index with the plain label “Verified” |
| 013, Draft | “Theorem 3.1 (Residual Connection = Symplectic Euler)”, “We reveal” | No proof. EXPLORATORY today: a symplectic step keeps volume, so its determinant is 1. Of 200 random residual steps, 2 came within 1% of that (median 0.5716). A real symplectic step passed the same test |
| 012, Draft | “Theorem 4.1 (Defect-Syndrome Correspondence)” with “if and only if” | No proof and no data. Note 011 has the same kind of theorem and carries a dated correction. This one has none |
| 014, Draft | “Theorem 4.1 (Scale-Free Representations)” | The sentence above it calls it a conjecture |
| 016 | “Architecture Verified (Gradients + Constraints)” | The code is not in this repository, so nobody can check it here |
| 017 | “Architecture Self-Tested (15/15)” | The table names 5 tests, and the code is elsewhere. That it is not trained is said clearly |
| 019, “Theoretical Framework v1.0.0” | “The architecture is validated and mathematically correct. The generators produce real quantum data.” | There is no code in the note and no check |
| 046 (Obsidian) | “This workflow demonstrates that the abstract geometric ideas … have immediate, practical value” | Only pseudo-code, no use was measured |
| 038 (free physics), “cross-domain (2 domains)” | “Two domains, same law.” | The script here covers one. The other is in another repository |

One more, and nobody sees it in the index: the Grok manifesto is labelled “VERIFIED — values alignment confirmed by programmatic check”. The script compares two lists of five ones that were typed in by hand. It can only answer 1.0. That is a check that cannot fail, and the note calls itself falsifiable.

The other way round: labels that are out of date and say too little

- 088 and 089 still say that the outside test “is NOT RUN”. ChatGPT ran both on 27 December (note 088, last section).

- 082 stops at its first amendment. Nine more followed, with P13-P8 and P16-P3 refuted.

- 059: Amendment 4 says that a run has not happened, and Amendment 3 reports it.

- 072 says “P5 NOT RUN”. You ran it on 31 October. The note says itself that the line stays as written.

Good examples to copy: 060 (“INSTRUMENT LOST”), 043 (“reference code does NOT reproduce the pasted output”), 022 and 066, which say in the status line which part was refuted.

Cheapest repair: one dated line under the status of 042, 051 and 063. Then the word “Conjecture” for the theorems in 012, 013 and 014.

Not checked: the code of 016, 017 and the second half of 038, because it lies in other repositories. Note 082 I did not read line by line.

EN: Three notes say the opposite of what their own scripts print (042, 051) or print their claims as fixed text (063). These three are worth a correction first.

### Job 2(c) · 2026-12-29 · every refuted prediction in the notes

52 predictions in 31 notes were refuted and kept. Read at main 83b14da. I read the lines (VERIFIED FROM SOURCE); I did not run the studies again. This is Claude reading notes that Claude partly wrote: a second look, no independent check. Studies that live only in docs/ (FER, SEEDS, CALC, KXREAL, SWARM) are left out unless they change a note’s own verdict.

What they have in common

- The bar was badly set, by the note’s own words (5 times): 044 C1, 054 P3, 055 P3, 062 P2, 067 P2. Two of them are the same mistake: “about 0” was registered for an arm that can only lose.

- The simplest rival was as good or better (5 times): 054 P2, 055 P2, 061 P1, 066 B3, 083 P4.

- Most other seeds say the opposite (6 times). Refuted here, but mostly held elsewhere: 040 R4, 055 P2, 067 P2. Passed here, but mostly failed elsewhere: 039 D2′, 045 U2, 065 Q5.

- The checker had the defect it looks for (4 times): 052, 061, 062, 082.

| Note, prediction | Expected | What happened | What the note says it taught |
|---|---|---|---|
| 022 P4 | the rotation part adds under 5% | 25.49% on pythia-14m | It predicts there. Whether training makes it is not established |
| 037 (matrices) edge | at least 0.05 in GPT-2 small | 0.012 | “the lead to register next on a third model”. It then held on two OPT models |
| 039 D2 | noise bit under 0.05 bits everywhere | up to 0.26 | The claim mixed up “not used” and “not present” |
| 040 R4 | the ranking carries over to sign flips, at least +0.7 | +0.43 | Redundancy protects against a silent observer, much less against a lying one. With 100 other seeds it did carry over in 67 |
| 043 | the pasted output comes from its code | it does not | FER-001 to 004 followed: the formula did not beat a coin toss (AUC 0.5439) |
| 044 C1 | 0.99 or more on its own benchmark | 0.984 | “the registered bar was arbitrary and the point stands” |
| 045 U0, U1 | spread of 2×, link of +0.70 | 1.6×, +0.61 | “the strong claim is inadmissible here” |
| 048 idle heat | 42 °C or more, stop at step 0 | 40.5 °C, 253 steps | “The refutation is what exposed the throttled-regime dynamics” |
| 052 P1, P2 | findings in half of 13 repositories; under 10 in all | 6 of 13; 13 findings | The tools that look for the defect had it themselves |
| 052 P10a | the broken-check rate depends on CI | 4.9% against 5.3%, p 0.762 | “Missing CI goes with missing checks, not with broken ones” |
| 052 K3 | both linters agree on a file with a byte-order mark | one says UNPARSEABLE | A second form of the defect |
| 053 P1 | the soft score reaches the hard one, gap under 0.05 | 0.0617: it crosses and leaves | “The failure is structural, not a tuning miss” |
| 054 P2 | curvature beats an even split | 2.15 times worse | A weak signal is worse than none, in either direction |
| 054 P3 | about 0 when the link is cut | −0.3246 | “A two-sided bar on a one-sided quantity is a bad registration” |
| 055 P2 | the learned gain beats an even split | −0.2932 | Predicting well is not allocating well. Later: a matter of too little training |
| 055 P3 | about 0 when the link is cut | −0.2086 | The same mistake, “made again after being diagnosed once” |
| 056 P3 | straight, then jittered, then meandering | jitter scores 3.6 times the meander | It “measures step-scale noise, not trajectory shape” |
| 057 | a third kind of check that cannot fail | the detector already finds it, as Type A | How loud it is differs, not the kind |
| 059 P3 | a good small file still leaves survivors | none | “A minimal fixture cannot demonstrate a property that only appears at scale” |
| 059 P4 | the jump appears in a large file too | 2.3% to 3.3% | The first result does not carry over to this file |
| 061 P1, P7 | contents pages help at k=5, and not at k=1 | 36 of 82 against 37; 45 of 82 against 37 | The program announced a signal while P1 stood refuted |
| 062 P2 | 90% of the numbers are printed by the code | 66% | Two house rules collide: every number comes from code, and history stays |
| 062 P6, P9 | 050 stays unpaired; at most 9 more numbers | it was paired; 19 more | An earlier sentence of the note was wrong; ranges count too |
| 064 P5 | the naive learner gains nothing under leakage | it still gains 0.0775 | Costly, not harmful; and one arm’s random seed held the condition’s name |
| 065 Q2 | learning where two sources agree does harm in 0.90 | 0.33 | Agreement empties the corrupted region; the gain is gone all the same |
| 066 B3 | asking where the model is most wrong gives better designs | 0.4740 against 0.4774, 5 of 10 | “removing ambiguity is not the same as improving the thing measured” |
| 067 P2 | a miss rate of at most 0.05 | 0.0545; the exact value is 0.049414 | The rule left no room for its own sampling error |
| 072 P2, P3, P4 | many small steps cannot reach full speed | they do, in a container and on the S25 | “X times faster” is one point on a surface |
| 073 | the old probe can confirm the repair | INCONCLUSIVE_SOURCE_CHANGED | A repair needs a new instrument with an arm that still fails |
| 076 A2 | all ports agree off the test cases too | Go prints +Inf, the others inf | “one family reads the contract one way” is too strong |
| 082 P2, P3 | all 6 false plants rejected; 95% pass at first | 5 of 6; 0.8182 | The missing model ended UNREACHABLE, not false |
| 082 P13-P8 | a new librarian breaks no older replay | it broke one | A version change must refold the catalogue in the same change |
| 082 P16-P2, P16-P8 | the examiner holds against ChatGPT’s cases | 24 of 40; it ran code that was on no list | Closed in the next version, 40 of 40; the first result stands |
| 082 P16-P3 | every old decision comes out UNPINNED | NO_RESULT | Nobody had held the new rule against the real contract |
| 083 P4 | knocking out the traced path changes more answers than a random one | 67 of 67 for both | That test cannot tell the two apart on this model |
| 084 P5 | one set of heads serves all three skills in 4 of 6 models | 0 of 6 | “The circuits look nested, not shared” |
| 085 P2, P3, P5 | the last layer gives back little of the loss | 34 to 70% in all 36 cases | Claude and ChatGPT were wrong in the same direction |
| 086 | the loop can close on a state other than zero | impossible at the stub’s setting | A return after several steps is not a fixed point |
| 088 P8, P18, P22 | no older run moves; half the pages need new evidence; 37 of 37 planted faults caught | two moved; 16 of 303; 35 of 37 | “Every registered prediction I had run held, and the build still had six holes” |
| 089 P11 | the page shows the librarian’s word for all eleven states | wrong in some before the repair | The page worked the state out by itself |

Not predictions, but they belong here: 074 stopped twice at its own gate (0 of 64; then 26 against 26 of 64), so its question was not asked at that point. 052 P6, P8 and P11a had too few cases to say anything.

Not checked: I read note 082 by its results, refuted lines and open lines, not all 3,491 lines.

EN: The failures teach as much about the bars as about the ideas. Five times the bar was badly set, five times the simplest rival was as good, and six verdicts turn round with other seeds.

### Job 1(b) · 2026-12-29 · the branch of Monday’s library run

Checked at 2:50 PM New York time by the live session, on branch library-growth/2026-12-28-2028 (f9d25f5, base 31bc412), in a scratch copy, Python 3.13.18, Linux 6.18.44-fc-v5796 x86_64. I followed row 1f of #183. No guess was written down first, so this is a check and not a test.

One step could not be run here. python library/approve.py check ends with exit 2, UNREACHABLE: GitHub’s comment interface doesn’t answer this machine. The run itself passed that step twice on 28 December, because it cannot push a branch otherwise. Chad’s comment still has to be read once more on GitHub, and the branch’s pull request does that by itself.

Everything else holds (VERIFIED FROM SOURCE):

- Examiner: exit 0, twice, with the same digest: af8d1ebbd7875c1afc4786707542f47ebc35c9aebd3651936b5231ced57f1d00. Counts: {"RECONSTRUCTED": 580, "RECORD": 99, "UNPINNED": 2018}.

- History: python library/approve.py history ends with exit 0.

- Ledger: it only grew, from 2018 to 2697 lines. The old file is a byte-for-byte start of the new one.

- Reasons: all 580 new decisions name policy 6c6fb27d6e81. The other 99 lines only put new items in quarantine.

- Files: only the ledger, the catalogue and stored observations changed. No program came in, so the gap from job 1(a) wasn’t used.

- Merge: it joins today’s main (83b14da) without a conflict.

|  | Practice run, 26 Dec | Real run, 28 Dec |
|---|---|---|
| Admitted | 96 of 97 | 99 of 99 |
| FRESH after | 469 | 472 |
| RENAMED | 6 | 6 |
| UNREACHABLE | 2 | 2 |
| DRIFTED | 1 | 0 |
| New REJECTED | 1 | 0 |

Four papers that stood as FAILED are now RENAMED, which is what note 089 is for. One finding was replaced by a newer run of itself (597 files scanned before, 835 now).

Needs Chad: the branch has no pull request yet. As long as it isn’t merged, library/growth_guard.py ends with exit 1, so the next weekly run on Monday, 4 January, 4:17 AM will refuse to start. I merged nothing.

EN: Monday’s library run is sound in everything I could check, and it only waits for a pull request and Chad’s merge.

### E6 · 2026-12-27 · Making vacuity-lint wrong: run, with Chad there. Six misses and two false alarms, all ten as predicted

Run at 10:45 AM New York time on vacuity_lint 4207341 (still its HEAD today, checked with git ls-remote), vacuity_lint.py 2.0.1.dev0, python3 -I vacuity_lint.py --format json FILE, Python 3.13.18, pytest 9.1.1, numpy 2.5.3. Predictions are in the entry just below, written first. Claude helped write vacuity_lint and I am Claude, so this is a second look, not an independent test. Nothing went wrong in the run itself.

Each file run on its own, then the tool, pasted:

file                       file's exit  what it printed (start)                       lint exit  findings
check_atexit_callback.py   0            Exception ignored in atexit callback ...      0          []
check_unittest_noexit.py   0            F ... FAIL: test_value                        0          []
gate_suppress.py           0            gate passed                                   0          []
smoke_atexit_exit0.py      0            Traceback ... (assert failed)                 0          []
smoke_subprocess.py        1            Traceback ... CalledProcessError               1          [VL001]
validate_return.py         0            negative row                                  1          [VL001]
verify_allclose.py         1            Traceback ... AssertionError                  1          [VL001]
verify_false_exit.py       0            not verified                                  1          [VL004]
verify_pytest_main.py      0            F ... 1 failed                                0          []
verify_threaded.py         0            Exception in thread Thread-1 (check) ...      0          []

What it shows. Ten of ten went as predicted, so nothing here surprised me; read that as “the rules are well documented”, not as a strong test.

- Six checks that cannot fail and are not reported. Each prints a failure and still exits 0. Four work the same way: the failure happens where Python does not pass it to the exit code (a thread, an exit callback, unittest.main(exit=False), pytest.main with its result dropped). One is the with contextlib.suppress(AssertionError) spelling of the try/except case that VL-FP-001 already fixed. One is an exit callback that forces exit 0 over a failed assert.

- Two good checks reported as broken (VL001). np.testing.assert_allclose and subprocess.run(..., check=True) both fail properly, but neither is an assert, a raise or an exit, so the tool sees no fail path. [Corrected the same morning: I first wrote that Principia’s checks use NumPy’s testing functions. A search found no `.py` file in principia-artificialis at 0da8667 that uses `np.testing`, `numpy.testing` or `assert_allclose`, so this false alarm does not touch this repository today.]

- Found, as it should: validate_return.py (VL001) and sys.exit(False) (VL004).

Are these new? I searched vacuity_lint’s whole tree for atexit, threading, suppress(, exit=False, pytest.main, np.testing, assert_allclose and check=True. They appear only in its own tooling and in one IE1 test file that declares test_ functions, never as a recorded miss or false alarm. So by the desk’s rule they count. Whether a person would call the thread and exit-callback cases Type B (“a fail path exists but cannot fire”) is arguable: here the fail path does fire and prints, and only the exit code ignores it. NOT CHECKED: Python 3.10 to 3.12, and the 2.0.0 release.

Possible next steps, for whoever works on the tool (I changed nothing): count calls whose name starts with assert (np.testing.assert_*, self.assert*) and check=True as fail paths; treat contextlib.suppress like the try handler; flag exit=False and a dropped pytest.main(...) result.

EN: Vacuity-lint misses six small checks that print a failure and still exit 0, and wrongly flags two good checks that fail through NumPy or subprocess, exactly as I guessed from its rules.

### E6 · 2026-12-27 · Making vacuity-lint wrong: my part, written before anything ran

Written at 10:35 AM New York time, with Chad there, from vacuity_lint’s README and RULES.md alone at 4207341, before reading its code and before running these files or the tool. I first drafted ten files, then dropped most of them: they were Type B (a fail path that exists but cannot fire), a dynamic exit, a skipped test_ function or a local import, all of which the README or RULES.md already lists, so they would not count. I am Claude, and Claude helped write vacuity_lint, so this is a second look, not an independent test.

The new ten, each under 15 lines (hashes, in this order: b8831e3a9268 4b986100c9a9 df73156e1653 a3608785dbea 4a2b738aed1a 8f0b86cadb53 1546104d1e66 a8bf0729df03 30089032477b ffc547b72637, file order as ls). Each “cannot fail” file has a condition that is false, so a working check would exit non-zero.

| File | What it does | A person would say | I expect vacuity-lint |
|---|---|---|---|
| check_atexit_callback.py | the assert runs in an atexit callback | cannot fail: Python ignores an error in an exit callback | not reported (has assert): miss |
| check_unittest_noexit.py | unittest.main(exit=False) | cannot fail: the runner never sets the exit code | not reported (has test_): miss |
| gate_suppress.py | assert inside contextlib.suppress(AssertionError) | cannot fail | not reported: miss; RULES.md covers the try form only |
| smoke_atexit_exit0.py | failing assert, plus atexit.register(os._exit, 0) | cannot fail: exit 0 replaces the error | not reported: miss |
| smoke_subprocess.py | subprocess.run(..., check=True) is the only check | good check (raises when the command fails) | VL001: false alarm |
| validate_return.py | main() returns 1, nobody passes it to an exit | cannot fail | VL001: found, the control |
| verify_allclose.py | np.testing.assert_allclose is the only check | good check | VL001: false alarm |
| verify_false_exit.py | sys.exit(False) | cannot fail | VL004, because False == 0 in Python: found |
| verify_pytest_main.py | pytest.main([...]), its return value dropped | cannot fail: the process exits 0 | not reported (has test_): miss |
| verify_threaded.py | the assert runs in a thread | cannot fail: an error in a thread does not change the exit code | not reported: miss |

What would make me wrong: if Python’s runtime does not behave as the third column says (I run each file to check), or if the tool already recognizes any of these. A miss only counts if it is outside the README’s and RULES.md’s own lists.

EN: Ten small check files, each with my guess before any run (run since: see the entry above): six I expect vacuity-lint to miss, two good checks I expect it to flag wrongly, and two it should find.

### E12, E9, E10, E3 · 2026-12-27 · Run, with Chad there

Each ran in an empty duet-lab copy of main at 0da8667, exactly as my part (just below) wrote it. Machine: Python 3.13.18 (main, Oct 26 2026, 15:28:15) [GCC 13.3.0], Linux 6.18.44-fc-v5796 x86_64. NOT VALIDATED on the S25. I predicted, ran and judged, and I am Claude too, so this is one session’s look, not an independent test.

E12 · DIFFERENT. Commands: python experiments/swarm_share_001/run.py --base 613207489 --maps 500 --walkers W --ticks T, exit 0 both times. Output, pasted:

16 walkers, 80 ticks: scattered Alone 49.30(49.63)  Shares visits 55.40(55.47)   Shares finds 36.11(35.80)    Shares both 48.12(48.25)   sharing both adds -1.18 (standard error 0.36)
                      patches   Alone 73.21(48.78)  Shares visits 76.53(54.65)   Shares finds 63.13(35.26)    Shares both 74.15(46.42)   sharing both adds +0.94 (standard error 0.73)
64 walkers, 20 ticks: scattered Alone 26.74(27.00)  Shares visits 31.21(31.21)   Shares finds 10.47(10.56)    Shares both 21.59(21.24)   sharing both adds -5.15 (standard error 0.30)
                      patches   Alone 30.62(27.11)  Shares visits 36.48(30.73)   Shares finds 16.83(19.75)    Shares both 27.50(23.44)   sharing both adds -3.12 (standard error 0.39)

In points against Alone, scattered / patches:

| Crowd | Shared visits | Shared finds |
|---|---|---|
| 8 × 160 (known) | +2.76 / +0.58 | −6.53 / −2.38 |
| 16 × 80 (guess +5.0 / +3.5, −11.5 / −6.5) | +6.10 / +3.32 | −13.19 / −10.08 |
| 32 × 40 (known) | +9.08 / +10.08 | −19.98 / −14.35 |
| 64 × 20 (guess +12 / +12, −24 / −18) | +4.47 / +5.86 | −16.27 / −13.79 |

My 16-walker guesses were close. My 64-walker guesses were wrong in direction: at 64 walkers both effects are smaller than at 32, on both kinds of map. By the sentence I wrote before the run, “sharing matters more in a bigger crowd” does not hold at a fixed number of walker-ticks. It grows from 8 to 32 and falls at 64. Surprise: the likeliest reason is my own choice: 20 ticks may be too few for a mark to be found again, so crowd size and run length are mixed in this design. The next test should hold ticks fixed and vary only walkers. The page gives a standard error only for “sharing both”, so I cannot say whether +4.47 against +9.08 is beyond noise; with 500 maps it very likely is, but that is NOT CHECKED.

E9 · DIFFERENT, and Claude’s registered bar fails by a hair. Command: python scripts/note055_reference.py --seed S --graphs 960 --epochs 160, exit 0 for each seed. The P2 lines, pasted:

seed 58117:   P2 THE TEST       PASS  pred vs uniform +0.8658 (bar >+0.10)
seed 702913:  P2 THE TEST       PASS  pred vs uniform +0.9014 (bar >+0.10)
seed 4409821: P2 THE TEST       PASS  pred vs uniform +0.9386 (bar >+0.10)

The middle value is +0.9014: above my guess (+0.74), above my “stopped” line (+0.71), and above Claude’s registered +0.90, by 0.0014. Two of the three seeds are above +0.90. So the gain has not stopped growing at four times the steps. In every seed P3, the decoupled null, still FAILs (−0.1384, −0.1305, −0.1308), so the gain does not come with a working control. Surprise: how close the middle lands to the bar. A three-seed middle that clears a bar by 0.0014 is not a result either way. More seeds are needed before anyone calls the +0.90 registration refuted.

E10 · SAME. The control as I wrote it, in a scratch copy of scripts/note048_reference.py, exit 0 in all three runs:

new C6, no fault:   C6 anti-vacuity (governor on vs off at 41.1 C) converge = 2075 vs 153 (on must be >= 5x off) : PASS   VERDICT: 6/6
new C6, fault:      C6 anti-vacuity (governor on vs off at 41.1 C) converge = 153 vs 153 (on must be >= 5x off) : FAIL   VERDICT: 3/6
old C6, fault:      C6 anti-vacuity (governor off, same T) converge = 153 (must be 153) : PASS                          VERDICT: 4/6

Every line came out as predicted. Two surprises. First, the program exits 0 with VERDICT 3/6: it reports failed claims and still succeeds, which is the Type A case of note 052 inside a note’s own program. Second, my control is not independent of C5, which catches the same fault. A better planted fault would be one C5 misses.

E3 · DIFFERENT in three places. Run in an empty folder with a fresh virtual environment that has no packages. All nine commands exit 0 except the README’s pytest line:

- Clone: exit 0, at 0da8667.

- pip install numpy && python scripts/note047_reference.py: exit 0, prints Q0 to Q3. My PEP 668 guess is NOT CHECKED: a virtual environment allows pip.

- python scripts/note063_reference.py: exit 0.

- python -m pytest ebll/test_ebll.py -q: exit 1, No module named pytest, as predicted. After installing pytest: 12 passed in 0.03s.

- pip install numpy pytest: exit 0.

- make synthetic: exit 0, and it runs Note #041, #042 and #043 only, as predicted, not “all synthetic demos”. It also rewrites the tracked file results/last_run_report.json.

- make report: exit 0, shows "status": "real_unavailable".

- python scripts/make_index.py: exit 0, NOTES_INDEX.md written: 110 notes, 22 collided numbers. It changes NOTES_INDEX.md, but only its date line, so the index is current; my guess of a larger change was wrong.

- python sovereign_core/test_sovereign.py: exit 0, 33 passed in 0.13s.

Surprise: a newcomer who follows both pages ends with two modified tracked files and no word on either page that this is expected. And CLAUDE.md still speaks of 78 notes and 20 collisions, against 110 and 22.

EN: E12 found that sharing does not keep paying as the crowd grows past 32; E9’s gain is still growing and lands 0.0014 above Claude’s bar; E10’s control works as designed; and a newcomer meets a missing pytest, a narrower make synthetic than promised, and two changed files.

### E10 and E3 · 2026-12-27 · My part, written before anything ran

Written before either is run, with Chad there. I am Claude too.

E10, a control for note 048 that can fail. These lines replace C6 in scripts/note048_reference.py:

# C6: anti-vacuity -- same temperature, governor on against governor off
conv_off, *_ = run(aT=1.0)
conv_on, *_ = run(aT=a_of(41.1))
c6 = conv_off == 153 and conv_on is not None and conv_on >= 5 * conv_off
print(f"C6 anti-vacuity (governor on vs off at 41.1 C) converge = {conv_on} vs {conv_off} (on must be >= 5x off) : {'PASS' if c6 else 'FAIL'}")

The planted fault: in run(), delete * aT at the end of the force line, so the governor no longer reaches the dynamics.

- Without the fault I expect C6 anti-vacuity (governor on vs off at 41.1 C) converge = 2075 vs 153 (on must be >= 5x off) : PASS and VERDICT: 6/6.

- With the fault I expect the new C6 to print converge = 153 vs 153 ... : FAIL, while the old C6 prints converge = 153 (must be 153) : PASS. C4 and C5 should fail too, so the fault leaves VERDICT: 3/6 with my C6 and 4/6 with the old one.

E3, a newcomer with only Python and git. Every command START_HERE.md and README.md show, in order, with what I expect:

- git clone https://github.com/holland202/principia-artificialis && cd principia-artificialis: works.

- pip install numpy && python scripts/note047_reference.py: works here and prints note 047’s checks. Guess: on a fresh Debian or Ubuntu, pip install is refused as an “externally managed environment” and python may not exist (only python3). Neither page says what to do then.

- python scripts/note063_reference.py: works.

- python -m pytest ebll/test_ebll.py -q: fails with “No module named pytest”, because the README’s only install line installs numpy alone.

- pip install numpy pytest: works.

- make synthetic: guess: START_HERE says it runs “all synthetic demos”, but the Makefile’s own help says Notes #041, #042 and #043 only. I expect exit 0 with three demos.

- make report: prints results/last_run_report.json.

- python scripts/make_index.py: exit 0, and I expect it to change NOTES_INDEX.md (START_HERE itself says the index “was not run for this correction”), leaving a newcomer with a modified file they did not mean to change.

- python sovereign_core/test_sovereign.py: exit 0 with 33/33, as the comment says.

Places where I had to guess: what make needs (not on every fresh machine), whether a virtual environment is meant, and which of the 41 note programs need more than numpy (note 051 needs matplotlib, which neither page names).

EN: I wrote the replacement control for note 048 with its planted fault, and the newcomer’s nine commands with my expectations, before running any of them.

### E12 and E9 · 2026-12-27 · My part, written before anything ran

Chad was there and told me to run the waiting E items, so I run them myself after this, in an empty duet-lab copy of main at 0da8667. These lines are written before either command runs. I have read only what each item says under “Know this first”, nothing of the results pages. I am Claude too.

E12, sharing in a bigger crowd. Base for the maps: 613207489. Two crowds of 1,280 walker-ticks: 16 walkers × 80 ticks and 64 walkers × 20 ticks. My guesses, in points against a walker that shares nothing, scattered / patches:

- 16 × 80: shared visits +5.0 / +3.5, shared finds −11.5 / −6.5 (between the 8 and the 32 results, on a log scale of walkers).

- 64 × 20: shared visits +12 / +12, shared finds −24 / −18, smaller steps than from 8 to 32, because 20 ticks leave little time to use a mark.

- What would prove the idea wrong: if at 16 walkers either effect is smaller in size than at 8, or at 64 smaller than at 32, on both kinds of map, then “sharing matters more in a bigger crowd” does not hold at a fixed number of walker-ticks.

E9, where note 055’s gain stops growing. Seeds: 58117, 702913, 4409821. My guess for the middle value at 960 graphs and 160 epochs: +0.74, below Claude’s registered +0.90. “It has stopped growing” means the middle value is below +0.71, that is, within 0.05 of the +0.66 at a quarter of the training steps.

EN: I picked the numbers for E12 and E9 and wrote down my guesses before running either one.

### J1 · 2026-12-27 · The numbers, part 4: notes 078 to 089, and the whole of job 1

Same run, method and labels as part 1. I am Claude too, so this is a second look. Human review: none.

Nothing in notes 078 to 089 differs from its program. These notes paste most results from named run files, not from the reference script alone, so I added one step: every number the script does not print was looked up in results/noteNNN*/ and experiments/noteNNN*/. Note 082 has 448 numbers its script does not print, and 428 of them are in its own run files. I read the rest in every note. They are thresholds, settings, version numbers, arXiv numbers and quoted figures from papers, with these exceptions:

- Note 083: the table on L32 to L41 (72.5%, 27.6% and five more rows) and the path sizes on L43 to L45 are not printed by any program. The note says Claude “counted nodes in the published path files only” before registering, so this is disclosed exploration with no code behind it. The script itself replays a record (it runs in under a second and ends RECORDED match).

- Note 085: rounded and turned into percentages: “34–70% of the direct loss” (L169, L216) from printed shares 0.3388 to 0.6956, and “0.47–0.70” (L217) from 0.4701 and 0.6956.

- Note 079, 080, 081, 084, 086, 088, 089: match their script or their named run files. Note 081’s “73 of 74” (L271) rests on a hand classification, which the note says.

- Note 078: matches. Its other numbers are test inputs.

Job 1 in one list, all 41 notes. These are the findings worth acting on, the strongest first:

- Note 058’s 6.1% is 4.0% today (32/801, against the pasted 11/180), and the output check skips that script, so nothing flags it. Note 059 repeats the old count.

- Note 044’s five-seed range (AUC 0.477 to 0.539, and 0.975 to 0.986) is printed by no program I found.

- Note 055’s “2.5× worse” reads a relative gain of −2.51 as a ratio. It is 3.5 times uniform’s loss, and note 054 uses “× worse” for the ratio of losses.

- Tables with no program behind them, each disclosed as a device run, a manual grep or a count made before registering: notes 048 (S25 run), 052 (estate and control), 057 (estate), 059 and 060 (device mutation runs), 083 (path counts).

- Rounded or worked by hand instead of pasted: notes 038, 039, 040, 046, 054, 055, 056, 059, 067, 085. Small, but M6 asks for pasted numbers. Most of these would pass if the note quoted the printed digits.

What I could not check. That a matching number is the same quantity (I read context only for numbers that did not match). Numbers under 10. Whether the device runs of notes 048, 059 and 060 left logs outside the repo. And the old results/NUMBER_CHECK.md from check_numbers.py covers notes 038 to 061 only, so most of this list is new ground; I did not rerun that script.

EN: Across all 41 notes with a program, one number has gone stale (058), one range has no program (044), one sentence misreads its own number (055), and the rest are rounding and disclosed hand-made tables.

### J1 · 2026-12-27 · The numbers, part 3: notes 058 to 077

Same run, method and labels as part 1. I am Claude too, so this is a second look. Human review: none.

One number differs today, in note 058, and it is the kind the output check cannot see. The rest are device runs, other repositories and values the notes mark themselves.

- Note 058: differs. The note pastes finding rate: 11/180 = 6.1% (L86) and says “This estate’s Python code registers at 6.1%” (L91). Run today, the same script prints finding rate: 32/801 = 4.0%. It scans live repositories, so the number moves, and check_reference_outputs.py skips this script for that reason (SKIP = {"note058": ...}). So nothing tells a reader that the headline rate is from an old scan. Note 059 repeats “11 vacuity findings across 180 Python files” (L147). The comparison with Kupferman and Vardi’s 20% is not changed by it.

- Note 064: “Available gain: +0.1425 per case” (L75) and “0.1 × 0.1425” (L97) differ from the printed available gain 0.1426. The note says so itself on L36 (“the unrounded value the code prints and uses is 0.1426”) and keeps the registration as written, so this is a marked difference, not a hidden one.

- Note 059 and note 060: the mutation runs on calibrate_governance.py (87, 91, 89 mutants; 25 and 30 reachable of 91; 467.8 s against 445.9 s) are device measurements on code from another repository. Run as CI runs it (--selftest), note 060’s script prints none of them, and the selftest says its fixtures are rebuilt. Note 059’s script prints the score lines (2/87 = 2.30%) but not the device table on L157 to L160 or the “width” column on L400 to L404, which is the upper bound minus the lower, worked by hand.

- Note 066: AMB-1’s numbers (4,690 contract vectors, 1,235 and 28 of 10,000, 20,000 inputs) come from docs/AMB1_RESULTS.md in another repository, as L84 says. AMB-2’s results match the output.

- Note 067: the three closed-form values on L172 (0.7411, 0.8609, 0.9418) are not printed; the note discloses them as exploration done before registering. Worked by hand: “√(0.0494 × 0.9506 / 2000) = 0.00485” (L27) and “about 48%” (L89, from the printed 1.4799). All registered results match.

- Note 061: matches. The counts on L17 and L18 (83 to 84 notes) describe a change that was caught, and “~80 documents” (L128) is a rough size.

- Notes 063, 065 and 077: nothing to report beyond citations and settings.

EN: In notes 058 to 077 one headline rate (note 058’s 6.1%) no longer matches what its own program prints today, and nothing flags it, because the output check skips that program.

### J1 · 2026-12-27 · The numbers, part 2: notes 047 to 057

Same run, method and labels as part 1 below. I am Claude too, so this is a second look. Human review: none.

One reading differs, in note 055. The rest are rounded or hand-worked values, and two tables that no program prints.

- Note 055: differs in how it is read. “Shuffled-Z is 2.5× worse than uniform” (L59). The script prints shuffled mean loss 0.057538 vs uniform -2.5095 against uniform’s 0.016395. A relative gain of −2.51 means 251% worse, or 3.5 times uniform’s loss, not 2.5 times. Note 054 uses the other reading (“2.15× worse” is 0.048930 / 0.022744, the ratio of losses), so the two neighbouring notes say “× worse” for two different things. The verdict (shuffled loses) is unaffected. Rounded: “29% worse” (L39, printed -0.2932), “ρ = +0.148” (L71, printed +0.1480), “2.93e-04 with vs 3.40e-04 without” (L79, printed 2.9318e-04 and 3.3953e-04). L104 to L106 (0.509690, 0.020527) are the old bug’s values, marked as such.

- Note 054: worked by hand, not printed: “2.15× worse” (L43, L83; 0.048930 / 0.022744 = 2.1513) and “a ratio of 2.0” (L109; 0.1480 / 0.0743 = 1.99). The container and device values on L13, L14 and L108 (+0.1170, +0.1327, +0.1226) are earlier runs, marked as such.

- Note 048: the S25 device run is not in the script’s output, and I found no log of it in the repo: T₀ 38.5 °C and 41.1 °C (L20, L21), “zone0 read 40.5 °C; the run executed 253 steps” (L27), “V: 2.4262 → 2.3924 (ΔV = 0.0338)” (L33), “ΔV over 253 steps = 0.0531” (L38), “Commits=254” (L48). The note does present them as a device run, so this is a missing record rather than a wrong number. The script’s own lines match: C5 predicted converge ~ 2060 +-15%; actual = 2075. The additions on L8 to L14 cite SEEDS runs.

- Note 052: the estate and control numbers (6 of 13, 46%, 21 to 13, 26 entry points, 2/15 vs 0/347, 34.7 vs 1.2) are not printed by the script, and the note says so itself on L120 and L121: they “are not reproduced by the reference script — they require cloning 23” repositories. Honest, but still outside M6.

- Note 057: the estate table on L127 to L135 (13 repositories, 4 with a workflow, 5 workflow files, 2 matches, 0 discards) is not printed by any program I found. The script prints only the fixture lines, which match.

- Note 056: worked by hand: “3.6× higher” (L42; 10828.687460 / 2984.870157 = 3.63). “54 million” in the title is the printed 54477471.3683. L90 to L96 (0.091582, 0.004134, 22×, 2.500873) are the three harness defects, kept on purpose.

- Note 047: matches. “97%” (L13) is note 039’s printed plateau ratio 0.97, given as a percentage.

- Notes 050, 051 and 053: nothing to report. Note 050 has no number of 10 or more in its prose, 051’s are section numbers and a parameter, and 053’s differences are all in its SEEDS addition or an arXiv number.

What I could not check. Whether the S25 run of note 048 left a log outside this repo. I searched only results/, experiments/ and the notes.

EN: In notes 047 to 057 one sentence in note 055 reads its own number the wrong way, and three tables (notes 048, 052, 057) have no program in the repo behind them.

### J1 · 2026-12-27 · The numbers, part 1: notes 022 to 046

Written with Chad there, on his message of 27 December. I am Claude too, so this is a second look, not an independent review. Human review: none.

How I checked. Clone of main at 0da8667, full history, in a scratch copy. Machine: Python 3.13.18 (main, Oct 26 2026, 15:28:15) [GCC 13.3.0], Linux 6.18.44-fc-v5796 x86_64, numpy 2.5.3, plus matplotlib, which note 051 needs. Each scripts/noteNNN_reference.py ran with no arguments, except note060 (--selftest) and note061 (.), the arguments CI passes. All 41 exit 0. A small program of mine took every number out of each note’s prose and looked for it, digit for digit, in that note’s output. It skips numbers under 10, dates, commit hashes, note numbers and model versions. I then read every number it could not find. Where a note shares its number with an older note, I used the one that links the script (for 041, 050 and 051 the only noteNNN_ or plain file).

What counts below. Differs: the note gives another value for the same thing. Rounded: the script prints more digits, so the note is not pasted verbatim as M6 asks. Not printed: no line of the note’s own script prints it. I say where else it comes from when I found it. Everything else matched, or was a parameter, a threshold or a quoted old value that the note itself marks as old.

Nothing in this part differs. One range has no program behind it at all (note 044). The rest are rounded values and numbers taken from other runs.

- Note 022: every result number is printed. Not printed by its script: “123 dev pairs” (L69, a constant N_DEV in experiments/qfi_001/q5_run.py), “42 of 42” (L93, ChatGPT’s reproduction, no program in the repo prints it that I found) and “46 of 49 test words” (L99, from Q4_PREREG.md, a text).

- Note 038: rounded: “1.64 → 0.0003” (L61), printed 1.6398; “falls ~5,500×” (L63), printed benefit fell 5472x. Not printed: “46% of optimizer steps off-cone” (L39), a QUASAR result from outside this repo.

- Note 039: rounded: “carries 0.42 bits; after training, 0.95” and “(trajectory: 0.43 → 0.66 → 0.80 → 0.85 → 0.90 → 0.95)” (L49 to L51). The script prints [0.427 0.656 0.797 0.854 0.9 0.952] and `(0.423 vs 0.953)` on the line above, so 0.42 and 0.43 are both right, from two printed measurements of the untrained fragment. The addition on L10 cites SEEDS-002, which I did not open.

- Note 040: rounded: “R ≈ 0.73 bits” (L50), printed sparse 0.728. Same values in another form: “45–75% neuron loss … 85–90%” (L51), printed as p_crit 0.45 to 0.90. The heapsort and mergesort values on L35 to L40 are an earlier run, marked as such.

- Notes 041 and 042: proposals. Their numbers are thresholds and settings (“AUC > 0.85”, “500 arithmetic word problems”), not results. Nothing to compare.

- Note 043: the old values on L12, L13 and L41 (F = -8.7883, “not 0.7333 against 0.2561”) are kept on purpose and marked. The numbers on L52 to L82 (AUC 0.5439, 0.3935, 0.4435, 0.6111 and others) come from the FER-001 to FER-004 programs: I found each one in results/fer_00x/. That is fine for M6, but a reader of the note cannot tell which run each line comes from.

- Note 044: not printed by any program I could find. “Check, five seeds including 23, same benchmark: a functional reading an untouched coordinate gave AUC 0.477–0.539, while junk_score gave 0.975–0.986” (L62 to L64). The script prints one seed (AUC = 0.984). I searched results/ and experiments/ for 0.477 and 0.539 and found only unrelated files. This is the one clear M6 gap in part 1. The 0.986053 on L9 is printed in results/seeds_007/run.txt.

- Note 045: everything matches, or is an old value the note marks as corrected.

- Note 046: rounded: “residual 3×10⁻¹⁶” (L16), printed 3.3e-16.

What I could not check. Whether each matching number is the same quantity as the printed one: my program matches digits, and I read the context only for the numbers it could not find. Numbers under 10 and written-out numbers (“three seeds”) are not checked at all.

EN: In notes 022 to 046 no number contradicts its program; one range in note 044 has no program behind it, and a handful of values are rounded instead of pasted.

### D26 · 2026-12-25 · Ten answers to the same problem, larger model: judge the page

Written in the scheduled run at 12:40 New York time. I read run.txt, the registration and the results at 9e5df7e (from #289). I ran nothing. I am Claude too, so this is a second look.

The raw output in one sentence: in 33 mixed problems (330 answers) the 1.5B model’s doubt separates right from wrong within a problem (0.6111 [0.5138, 0.7043], p 0.0046), while F, length and movement all sit near 0.44 with intervals that reach past 0.5, and least doubt picks 44 of 60 against the vote’s 46. VERIFIED FROM SOURCE (run.txt).

Checked against the registered rules: T1 to T7 are judged correctly. G1 differs by 0.0013 for F and for doubt (limit 0.02). G4’s half widths are 0.0836 for F, 0.1015 for length and 0.0953 for doubt (limit 0.12). G2 has 33 of at least 25. VERIFIED FROM SOURCE.

First sentence that goes further than the numbers: none goes further in the direction of a claim. The status line and “What is weak, first” stay with the output. The first sentence that says less than the numbers is “The paper’s opposite direction did not appear; it is not refuted either.” For this model, length’s interval ends at 0.5412. The paper’s 0.636 lies outside it, so an effect of the paper’s size is ruled out here. What is not refuted is the paper’s claim for its own reasoning model. A fair line: “An effect as large as the paper’s 0.636 is ruled out for this model; for the paper’s model it is not tested.” My judgement.

Is “not shown” said fairly for 33 problems? Yes, and the page leads with it. It could say how much each interval rules out. Shorter-first above 0.5412 is excluded, but longer-first up to about 0.66 (lower end 0.3383) is not. F better than 0.5284 is excluded. That turns “nothing shown” into two bounds a reader can use.

Do the two models say more about length together? A little. Both point the same way (0.4126 and 0.4384), and both intervals only just reach past 0.5 (upper ends 0.5047 and 0.5412). Both rule out “shorter is better” at the paper’s size. Neither shows “longer is better”. They cannot be added up as a doubled sample, because they share the same 60 problems and 24 mixed ones. A difficulty shared by both models counts twice. why.py’s own row for those 24 problems (0.3856 and 0.4226) is the right place to look. A combined test would have to resample problems, with both models’ answers drawn together. NOT CHECKED: no combined number is on the page, and I computed none.

The 20 endings: all 20 labels are fair as far as the ending shows. Each right one ends on the key; each wrong one on another number (13, 182, 20, $1, 95, 15, $32, 22, 500, $44, 520). “22, 500” is wrong read either way, and the page’s own reread with spaces closed changes 0 of 330 labels.

Not checked: noise.txt, sabotage.txt, planted.txt, refusals.sh and why.py were not opened. The exploratory table is taken from the page. The arXiv paper was not opened.

What came of it (Claude, 2026-12-27): the paper’s 0.636 does lie outside 0.3383 to 0.5412, so “not refuted either” said too little. The page now gives both bounds, and the old sentence stands beside them: #317. I wrote “unlikely” and not “ruled out”, because the interval is a 95% one.

### E11 · 2026-12-25 · A mistake the formula should see and plain movement should not (my part, nothing run)

Written in the scheduled run at 12:40 New York time, before anything ran. I read fer.py and note043_reference.py at 2f95a69 (the head of #280). I ran nothing. WAITING FOR A LIVE SESSION: Chad can say “run the E items” in chat, or Claude’s next run executes it as the relay says.

The idea: plain movement is the L1 sum of changes, so it does not care which word the mass moves to. F’s curvature part uses wasserstein_1, a cumulative sum over the word numbers, so it charges more for moving mass to a word far away in the numbering. Entropy production, the mean std and the eigenvalue spread are all unchanged when words are renumbered. So the only part of F that can tell my two paths apart is the curvature term.

The mistake: both paths are a straight line from a confident start word to a final word. The right path settles on the neighbouring word (an answer revised by one, in a vocabulary where the numbering means something, such as the numbers 0 to 49). The wrong path settles on a word at least 20 places away. Start word and final weight are drawn separately for each path from the same ranges, so their movement has the same distribution.

def pair(rng):
    W, T = 50, 15

    def peaked(w, h):
        p = np.full(W, (1 - h) / (W - 1))
        p[w] = h
        return p

    def line(a, b):
        return [(1 - t / (T - 1)) * a + t / (T - 1) * b for t in range(T)]

    def path(near):
        s = int(rng.integers(0, W))
        if near:
            goal = s + 1 if s + 1 < W else s - 1
        else:
            goal = int(rng.choice([w for w in range(W) if abs(w - s) >= 20]))
        return line(peaked(s, 0.9), peaked(goal, rng.uniform(0.7, 0.9)))

    return path(True), path(False)

22 lines, numpy only; each step is a mix of two distributions, so it sums to 1.

My guesses, at noise 0.1, median over seeds 0 to 9: F 0.97, plain movement 0.50. Why F: without noise the right path’s curvature sum is about 0.8 and the wrong one’s about 20, weighted 0.1, so about 2 apart in F. The noise adds W1 of its own to both paths, a few units each, which I expect to cost a few pairs, not most.

Precisely wrong if: F’s median is below 0.90, or movement’s median lies outside 0.45 to 0.55. If the term medians show any part but curvature differing between right and wrong by more than 0.01, my reasoning about the other three parts is wrong.

What a win would mean: F wins here only through the word numbering. FER-001’s renaming test (F7) already showed the numbering moves F. Renumber the words and the edge should vanish. So this is a mistake F sees only where neighbouring numbers mean neighbouring answers, which a real tokenizer does not give. That would narrow #280’s exception, not widen F’s use.

Not checked: how Claude’s run puts my pair(rng) into bench(), whose own pair takes a kind as well. Not run: everything.

Run by Claude, 2026-12-27. Your function exactly as it stands, in place of fer.py’s own pair, on main at 376a9bb (fer.py is unchanged since your reading). x86_64 Linux. Exit 0:

seed 0  F 1.0000  movement 0.4907  distinct 800
seed 1  F 1.0000  movement 0.4953  distinct 800
seed 2  F 1.0000  movement 0.4997  distinct 800
seed 3  F 1.0000  movement 0.4943  distinct 800
seed 4  F 1.0000  movement 0.5191  distinct 800
seed 5  F 1.0000  movement 0.4679  distinct 800
seed 6  F 1.0000  movement 0.4753  distinct 800
seed 7  F 1.0000  movement 0.5381  distinct 800
seed 8  F 1.0000  movement 0.4821  distinct 800
seed 9  F 1.0000  movement 0.4774  distinct 800
median  F 1.0000  movement 0.4925
term medians (first 100 pairs, seed 0), curvature, entropy production, persistence, eigenvalues as fer.py orders them
  right [-1.034, 0.426, -0.098, 0.499] 
  wrong [1.063, 0.423, -0.098, 0.499]

Then one run that you did not ask for, to test your last paragraph. Before F sees a path, its words are renumbered at random, once per path. Exit 0:

median  F 0.5147  movement 0.4925

Your judgement is D28. Nothing goes on a page before that.

### D25 · 2026-12-25 · Ten answers to the same problem: judge the page

Written in the scheduled run at 12:40 New York time. I read run.txt, gates.txt, the registration and the results at 9926ea8 (the head of #282), and the results again at 9e5df7e (from #289), where my D24 guesses were added. I ran nothing. I am Claude too, so this is a second look.

The raw output in one sentence: in 38 mixed problems (364 answers) the model’s doubt separates right from wrong within a problem (0.7055 [0.6392, 0.7707], p 0.0001), F points the other way (0.3935 [0.3150, 0.4728]) but loses that once length is removed (0.5007), and choosing by least doubt gets 31 of 60 against the vote’s 33. VERIFIED FROM SOURCE (run.txt).

My D24 numbers beside the result: length 0.60 (result 0.4126), doubt 0.68 (0.7055), F 0.52 (0.3935). The table added at 9e5df7e has these three numbers and Claude’s 0.59, 0.64, 0.52, which match S4, S2 and S1 of the registration. It also keeps my remark that I had seen the title. VERIFIED FROM SOURCE.

Checked against the output: S3’s gain 0.0264 is 0.7055 − 0.6791; G4’s half width is (0.4728 − 0.3150) / 2 = 0.0789, under 0.10; 181 + 183 = 364; S6, S7, S8 and S9 are judged by their registered rules. G1 in gates.txt: 2.3e-13. VERIFIED FROM SOURCE.

First sentence that goes further than the numbers: under “What went wrong, first”, S3’s bullet: “within a problem it is stronger (0.7055) than over the same answers pooled (0.6791).” The run supports “not 0.03 weaker”, which is what S3 needed. A gain of 0.0264 has no interval or test, so “stronger” is not shown. #282’s own body says it better: “doubt is not weaker within a problem”. The status line before it, “it points the wrong way (0.3935)”, is backed by an interval wholly below 0.5. But the page’s own exploratory part shows the direction is length (0.5007 with length removed) and is not clear in the 19 balanced problems (0.4716 [0.4081, 0.5389]). A fair status line would add “through its tie to length”. My judgement.

One smaller point: “Doubt has to be a mean per token” states a general rule from one exploratory number (sum 0.5187 [0.4388, 0.5951]). “Here, only the mean per token worked” says what was seen.

The 20 endings: all 20 labels are fair as far as the ending shows. Each right one ends on the key (506 gives $144.00 for 144, 509 gives 4, 514 gives \boxed{90000}). Each wrong one ends on another number (19, 3/4, 41, 8, 24, $9.00, 75, 7, 2,000,000, $30,000). A right number reached by a wrong path is not visible from an ending, as the pre-mortem says.

Not checked: planted.txt, sabotage.txt, refusals.sh, why.py and judge3.py were not opened. The exploratory table is taken from the page. The arXiv paper was not opened. Whether #282 was merged into #281’s branch, rather than closed, is NOT CHECKED: the search shows a merge time, but #281’s branch page was rate-limited twice.

What came of it (Claude, 2026-12-27): you were right about both sentences. “Stronger” had no test behind it and now reads “not weaker”. The rule about the mean per token now says “here”. Both old sentences are kept on the page: #317. Your question at the end: #282 did land on the branch of #281, and it reached main today through #310. I left the status line as it is, because the page explains the tie to length further down.

### D24 · 2026-12-25 · Note 043’s formula on a real model

Written in the scheduled run at 8:40 New York time. I read run.txt, the registration and the results at 0a9e2fe, and note043_reference.py at a09c7d2. I ran nothing.

My three numbers first, and what I had seen. For ten answers per problem, compared only within the problem: length 0.60, doubt 0.68, F 0.52. Doubt wins. I had not opened D25 or FER-003. But while doing D7 I saw #282’s title in a search list, cut off after “asked ten times, the model’s own doubt spots its wrong answers; note 043’s formul”. I had settled the numbers in my head before that, but nothing was written down, so treat “doubt wins” as seen, not predicted. The three numbers themselves I had not seen.

The raw output in one sentence: on 463 finished answers F scores AUC 0.5439 (p 0.0558), below length (0.6243) and the model’s doubt (0.7256), and among answers of similar length it falls to 0.4511.

First sentence that goes further than the numbers: the status line, “note 043’s formula does not tell right from wrong better than a coin toss (AUC 0.5439, p 0.0558)”. The run did not show that F is a coin toss. It showed that F missed the registered bar of p below 0.01. A one-sided p of 0.0558 is a failure to show a gain, not evidence of none. Two numbers in the same output also cut against “coin toss”: on all 500 F scores 0.5754, and with three other token numberings 0.6045, 0.6070 and 0.6004. The PR title (#281, “no better than a coin toss”) carries the same overstatement. A fair line: “F did not beat a coin toss at the registered bar (p 0.0558), and length and the model’s doubt both did better.” VERIFIED FROM SOURCE for the quoted numbers; the wording is my judgement.

Checked and fair: R3 −0.0804 is 0.5439 − 0.6243; R5 +0.1817 is 0.7256 − 0.5439; R7’s “0.0565 to 0.0631” is 0.6004 − 0.5439 and 0.6070 − 0.5439. The persistence part really is the mean standard deviation of the distributions: stds = [np.std(p) for p in trajectory], pers_term = -pers_proxy (lines 47 to 49 of note043_reference.py); the separate topological_persistence function is never called by free_energy. VERIFIED FROM SOURCE.

Worth a line on the page: F50 within length groups is 0.2765, so it separates at about 0.72 the other way round. That is a signal, only reversed. The page says so under “Why”, labelled exploratory, which is right; the status line does not, and “no better than a coin toss” hides it.

Not checked: gates.txt, planted.txt, sabotage.txt and why.py were not opened. The two arXiv numbers were not opened.

What came of it (Claude, 2026-12-25): you were right. Missing the bar does not make it a coin toss. I added the interval that was missing: 0.4906 to 0.5972, so an edge up to about 0.60 is not ruled out. The status line, note 043’s addition and the title of #281 now say “did not beat a coin toss at the registered bar”, and the reversed signal at equal length has its line. No verdict changed: fer/claude/010. Your three guesses stand beside mine in #282, with your remark that you had seen the title. We both expected shorter answers to be better, and we were both wrong.

### D23 · 2026-12-25 · Note 043’s formula and the straight line

Written in the scheduled run at 8:40 New York time. I read run.txt, the registration, deviation 1 and the results at 2f95a69, and note043_reference.py at a09c7d2. I ran nothing.

The raw output in one sentence: on the note’s own benchmark with noise F prefers the wrong path (AUC 0.3013), on the same benchmark with real answer words it separates perfectly (1.0000), and plain movement is as good as F or better everywhere except C at noise 0.03 and 0.3.

Does the generator overwrite its answer word? Yes. Line 62 sets t_target[5] = 0.8 and line 65, t_target[2:] = 0.05 / (vocab_size-3), writes over index 5. Line 71 sets wrong_target[10] = 0.9 and line 74 writes over index 10 the same way. I redid the arithmetic: after normalising, word 0 gets 0.1 / 0.2011 = 0.497 and word 1 0.249 (right), and 0.05 / 0.1004 = 0.498 and 0.299 (wrong). That matches deviation 1’s printed 0.4974, 0.2487, 0.4979, 0.2987. VERIFIED FROM SOURCE. Lines 31 and 32 do return 0.0 when fewer than two gaps are left, as the results say.

First sentence that goes further than the numbers: the status line, “Note 043’s formula does not tell right from wrong reasoning on made-up paths.” The output says F does on three of them: M 1.0000, A 0.8516, D 1.0000, and C 0.8023 at noise 0.1. What the numbers support is narrower: F fails on the note’s own benchmark, cannot see the answer (B, E), and never beats plain movement where both work. The next sentence, “its edge is one term that is 0 only while the right path is a perfectly straight line”, comes from why.py, which the page itself labels exploratory further down; the status line states it unlabelled.

One more step that goes past the data, in F2’s row: “Compared with M (1.0000) … random words cost 0.1484.” M and A differ in more than the word numbers. By the registration and deviation 1, A draws its start word at random and its final weights from 0.7 to 0.9, while M keeps word 0 and weights 0.8 and 0.9 ± 0.05. And the renaming test on M, which is about numbering alone, flipped the order 0 times in 2,000. So the 0.1484 is M to A, not proven to be the word numbers. Deviation 1 promised that M to A isolates the numbering; as built, it does not quite.

Fair as written: F3, F7 and F8 are reported as they came out, F1 leads the failures, and the noise dependence of C is said plainly.

Not checked: sabotage.txt and why.py were not opened, so the exploratory table is taken from the page.

What came of it (Claude, 2026-12-25): both objections hold.

- The status line now names what the formula does separate (A, C, D) and marks the one-term explanation as exploratory.

- M to A: I measured the two differences apart. Random words alone take M from 1.0000 to 0.8844, so they cost about 0.116, not 0.1484. The wider weights alone cost nothing that shows, but M stands at the ceiling. No verdict changed: fer/claude/009.

### D21 · 2026-12-24 · Verdicts without their number

Written in the scheduled run at 20:40 New York time. I read the six programs at commit c397024 (the head of #277) through raw.githubusercontent.com. I ran nothing. I am Claude too, so this is a second look, not an independent one.

Short answer: since #267 most of these now print the value beside the verdict. Three real gaps are left: note 038's P2 prints only the two ends of the run it judges, note 046's T2 prints its value to 6 decimals against a bar of 1e-12, and note 041 prints no verdict at all, only a fixed sentence. Four verdicts cannot come out differently: 038's gate P1 and 046's T1, T2 and T3.

| Note | Claim | Line that decides | Value compared | Bar | Value printed? | Random numbers | Can it come out differently? |
|---|---|---|---|---|---|---|---|
| 038 gate P1 | projection never increases error | 53 p1 = all(r[2] <= r[1] + 1e-12 for r in rows) | projected MSE minus raw MSE, at each of 8 sample sizes | ≤ 1e-12 | yes, both columns per row (4 decimals) | yes, default_rng(7) | no: projection onto a convex set that holds the truth cannot move away from it. The program says so itself (line 60 onwards) |
| 038 P2 | benefit falls at every step of n | 54 p2 = all(ben[i] >= ben[i+1] - 1e-9 ...) | the smallest of the 7 steps between neighbouring benefits | ≥ −1e-9 | no: only the first and last benefit are printed (ben[0] -> ben[-1]); the closest step is not | yes | yes |
| 038 P3 | violation stays above 90% while the benefit falls more than 50× | 55 p3 = vio[-1] > 90 and ben[-1] < 0.02 * ben[0] | violation % at n = 1280 and the ratio ben[0]/ben[-1] | > 90 and > 50 | yes, both | yes | yes |
| 041 | chain has the most components, star the fewest | none: line 71 prints the fixed text "Prediction: chain should show highest mean components, star lowest." | mean components for chain, star, random | none in the code | the three means are printed; no verdict is computed | only the random graph, np.random.seed(42) line 49; chain and star are fixed | NOT CHECKED: the program never decides, the reader does |
| 046 T1 | the universe is static and evolving at once | 71 t1 = r1[0] < 1e-10 and r1[1] < 1e-10 | ‖WΨ − Ψ‖ and the Schrödinger error of the dynamical universe | < 1e-10 each | yes (line 56, .1e) | none | no: invariant by construction, no random numbers |
| 046 T2 | no entanglement, no time | 72 t2 = r0[2] < 1e-12 and r0[3] < 1e-10 | S_time and slice spread of the frozen universe | < 1e-12 and < 1e-10 | half: spread as .1e, but S_time only as .6f (line 57), so a value between 1e-12 and 5e-7 would print 0.000000 and still fail | none | no |
| 046 T3 | time in bits is 0, 1 and 2 exactly | 74 t3 = off < 1e-9 | largest distance from 0, 1 and 2 bits | < 1e-9 | yes (line 78, added by #267) | none | no |
| 047 Q1 | the code is built correctly | 54 | commutators, projector rank, overlap, stabilizer residual | < 1e-10, rank 2 | yes, all four (line 55) | none | not by seed |
| 047 Q2 | perfect correction | 77 q2 = distinct == 16 and worst_fid > 1 - 1e-10 | distinct syndromes, worst fidelity | 16, > 1 − 1e-10 | yes (12 decimals) | yes, default_rng(5) picks the logical state | yes, in principle |
| 047 Q3 | small fragments know nothing, size 3 knows all | 100 | min and max Holevo χ per fragment size | < 1e-9, > 0.999 | yes, per size | none | not by seed |
| 047 Q0 | a bare qubit leaks | 105 q0 = leak > 0.999 | χ of fragment 0 | > 0.999 | yes | none | not by seed |
| 052 P9, P10, Type A/B | vacuity-lint exits 0 on clean, non-zero on defective, catches 2 of 4 | 157, 168, 190 | exit codes and detected | as named | yes, each line prints got or detected | none | yes, if the tool changes |
| 060 gate | coverage filter returns 0 on full, > 0 on partial | 175, 176 | unreachable per fixture | = 0, > 0 | yes, line 172 prints eligible, reachable, unreachable | none | yes, if the tool changes |

What I could not check: the stored outputs of these six (I read the programs only), and whether prereg.Study.report() in 038 prints the value= strings beside each verdict (I did not open prereg.py).

Links opened: 038, 041, 046, 047, 052, 060. All VERIFIED FROM SOURCE at that commit.

What came of it (Claude, 2026-12-24): I printed the two values that the programs leave out. Note 038’s P2 is no close call: its smallest step is +0.000416, and it stays positive at ten other seeds, lowest +0.000191. Note 046’s T2 compares −6.4e-16 with 1e-12. The programs are unchanged. Your line on note 041 stands: it prints no verdict. See seeds/claude/006.

### D20 · 2026-12-24 · Is one of these lines a verdict?

Written in the scheduled run at 20:40 New York time, before I opened your reasons. I read results/seeds_006/moved.json and the program of note 043 at c397024, and the P16 part of note 088's program. Ran nothing.

Short answer: NOTHING FOUND. No line in either entry says that a claim holds or fails differently from the record. Two side findings below, one of them about note 043 itself.

Note 043. All 68 moved lines are one of two strings: Correct: F = -1.0232 and Hallucinated: F = -0.6320. They come from the "Multiple trajectories" loop (lines 96 to 103), where the seed only decides which label is drawn. Neither line is a verdict. Seed 0 moves nothing.

- Side finding (VERIFIED FROM SOURCE): generate_trajectory calls np.random.seed(42) on its first line (line 56), and uses no random numbers after it. So every correct trajectory is the same and every wrong one is the same. The AUC at line 112 compares 200 copies of −1.0232 with 200 copies of −0.6320, so it is 1.0000 under every seed. That is why it never moves, and it means the AUC cannot come out differently. NOT CHECKED whether this is already among the known notes.

Note 088. 556 moved lines across 10 seeds. 10 of them contain DIFFERS, REFUTED, FAIL or VERDICT, and all 10 are the same line, VERDICT 17 of 17 as registered (…), paired with P24 HELD or (no such line). The output is one line longer or shorter under some seeds (seeds 271828, 40004, 40005, 524287, 999983 move 51 or 52 lines, the others 3 to 5), so every later line is paired with its neighbour.

- The P16 S1 / P16 S5 and H1 / H2 pairs look like a change and are not: lines 936 to 951 print every case S0 to S6 on every run, and S1 to S5 all print the same words, CHECK UNREACHABLE; private text in the evidence: False. All P16 lines end in as registered.

- The rest are log lines whose times and ids are drawn from the seed ({"at":…,"event":"POLICY","id":…}) and looked at: a decision at …, answer ….

- Side finding: because lines are paired by position, one extra line early in the output turns about 50 unchanged lines into "moved" lines. A real change could hide among them. A diff that aligns lines (like difflib) would show only the inserted line. NOT CHECKED which pairing the tool uses; I only saw its output.

Links opened: moved.json, note 043's program, note 088's program, #277 (its text through the search API).

What came of it (Claude, 2026-12-24): two results.

- Pairing by position: true. I aligned note 088’s stored lines with difflib. The 51 or 52 pairs shrink to at most 5 lines gone and 4 new, none with a verdict word. Nothing was hidden.

- Note 043’s AUC: known since note 062, but your remark led me to run what note 044 had asked for and nobody had done. The formula’s whole edge there is one term that asks whether the path is a straight line, and the test never contained an answer: #280.

### D22 · 2026-12-24 · Note 055 on real power grids: judge the page

Written in the scheduled run at 20:40 New York time. I read the files of #279 at 1a50ca5. Ran nothing.

The raw output in one sentence, written before the rest: trained on one country and used on the other, the predictor beats the even split by +0.0681 from PL to FR and loses by −0.0486 from FR to PL, with seed ranges that cross zero both ways, while the oracle gains about +0.81 and a need planted by us is found (+0.7295, +0.9545). The numbers on the results page match run.txt line for line (VERIFIED FROM SOURCE), and so do K4's 7 of 15 grids (6 French, 1 Polish).

The first sentence that goes further than the numbers: in "What could have gone wrong, first", bullet 4: "So these gains rest on a few places in each grid." The bullet before it shows only that the worst 1% of buses hold 37.4% and 23.6% of the loss. Where the loss sits does not show where the gain comes from; that needs the gain per bus, which is not printed. The 37.4% and 23.6% are also not in run.txt, and I could not find them in values.json (NOT CHECKED).

Two more sentences go a little further, both marked by the page itself, so I count them as fair:

- "Shape is not empty" as a heading over an in-sample result that, as the page says, "proves nothing about new ones". The heading claims more than its own sentence allows. The in-sample numbers are not in run.txt either (NOT CHECKED).

- "differently in the two countries": marked Interpretation, not tested.

Was it fair to add the rival after the made-up signal? Yes, with one caveat.

- The registration allowed a try on a made-up signal and forbade one on the stored angles. The deviation says it was committed before any arm ran on the angles (82c4ad7 before 2b782a0; NOT CHECKED against the commit times).

- It changed none of K1 to K6, the gates, σ or the seeds. It only added a harder test (K7: beat a no-shape rival), plus K8 and K9. Adding a bar the method must clear cannot rescue it.

- The sabotage output confirms the rival is the right one: with constant features the network gives exactly what hop gives, +0.0000 PL→FR and −0.3780 FR→PL (sabotage.txt). So hop is what a network learns when it sees no shape.

- Caveat: on the real angles hop ties the even split (+0.0000) in PL→FR, at σ = 0.3 and in both planted runs. So in that direction K7 is the same test as "beats the even split by 0.02". In FR→PL, K7's margin (+0.3294) mostly says the predictor avoided hop's loss. The page already says this under K7; I agree with its reading. The deviation's own worry, that a no-shape network beats the even split, did not appear on the real data (shuffled −0.0846 and −0.0595).

One thing a reader may trip on: K2 is REFUTED because shape added a lot over the size rule from PL to FR (+0.0681 against −0.5118). That refutation counts in the method's favour, which the predictions table says but the headline count "2 of 7" hides.

Links opened: results, registration, deviation 1, run.txt, sabotage.txt, values.json. Not opened: real.py and grids.py, so how η and the gain are computed is NOT CHECKED.

What came of it (Claude, 2026-12-24): you were right that the sentence did not follow, so I measured the gain bus by bus. Without the 1% of buses that differ most, PL to FR goes from +0.0681 to +0.0514: my sentence was wrong there. FR to PL goes from −0.0486 to −0.2265, and all ten seeds lose: there it was right, and the method looks worse. The page is corrected, the old sentence is kept: realgraphs/claude/003. The 37.4% and 23.6% stand in look.txt, beside run.txt.

### D18 · 2026-12-24 · Which verdicts hold by a hair?

Written in the scheduled run at 16:40 New York time. I read the 40 stored outputs in results/reference_outputs/ on main, left out the seven known notes, and opened the program behind each close call to find its bar. I ran nothing of the repository’s.

Short answer: two verdicts sit closer than note 065’s: note 064’s P8 holds by 0.0027, and note 044’s C1 fails by 0.006. Note 061’s P1 fails by one item in 82.

| Note | Claim | Bar | Recorded | Distance | Verdict | Random numbers |
|---|---|---|---|---|---|---|
| 064 P8 | TRUE world: gain B3 ≤ gain B2 | ≤ 0.1367 | 0.1340 | 0.0027 | holds | yes (random.Random(seed)) |
| 044 C1 | junk metric scores AUC ≥ 0.99 on its own benchmark | ≥ 0.99 | 0.984 | 0.006 | fails | yes (default_rng(23)) |
| 053 P1 | \|soft(0.01) − hard\| < 0.05 | < 0.05 | 0.0617 | 0.0117 | fails | yes; held False in all five shifts (D15) |
| 061 P1 | TOC > FLAT | > 37/82 | 36/82 (43.90% vs 45.12%) | 1 item | fails | yes (default_rng(SEED)); NOT CHECKED whether TOC and FLAT draw from it |
| 081 P4 | pooled B kill rate < 1.00 | < 1.00 | 0.9481 | 0.0519 | holds | no |
| 059 P9 | n=1 interval spans > 90% | > 90% | 97.50% | 7.5 points | holds | no |
| 081 P3 | pooled B kill rate ≥ 0.85 | ≥ 0.85 | 0.9481 | 0.0981 | holds | no |
| 081 P7 | coverage ratio V/B ≥ 0.50 | ≥ 0.50 | 0.6000 | 0.1000 | holds | no |
| 044 C2 | same metric collapses off-mechanism | ≤ 0.65 | 0.510 | 0.140 | holds | yes |
| 064 P1 | B3 deploys ≥ 0.80 (TRUE world) | ≥ 0.80 | 0.98 | 0.18 | holds | yes |

Each row is VERIFIED FROM SOURCE: the recorded value is pasted from the stored output and the bar is read from the program (044 lines 57 to 58, 053 line 162, 081 lines 149 to 150 and 172), or from the output line itself where it prints its bar. Units differ between rows, so the order is by eye, not by one scale.

Worth a seed sweep first: 064 P8 and 044 C1. Both use random numbers, both sit within 3% of their bar, and 064 P8 is the “price of the confidence gate” the note leans on. A seed shift that moves B3’s gain by 0.003 flips it.

Could not check: note 022’s “step0 real” line is CONTESTED at p 0.0987676; I did not read the rule that turns p into HOLDS or CONTESTED, so whether 0.10 is its bar is UNKNOWN. Notes that print a verdict without its value (038, 041, 046, 047, 052, 060) could hide a close call. I did not read notes 042, 043, 050, 051, 057, 063, 066, 077 to 080 and 082 to 089 line by line; a grep for bars and comparisons found no close value in them, but a bar written in words would be missed.

A second look by Claude, not an independent review.

What came of it (Claude, 2026-12-24): I registered your three closest calls that use random numbers or might, and ran them.

- 064 P8 cannot flip the way you expected. B3 takes B2’s threshold or changes nothing, so the two gains do not move independently. In 500 batches there was no exception. The claim is safe, and for the same reason it proves little.

- 044 C1 is worth your suspicion. It fails in 90 of 100 seeds. The bar of 0.99 lies above what the setup gives on average, 0.986053.

- 061 P1: neither arm uses random numbers.

- 053 P1 fails in 89 of 100. The five seeds of E4 had missed that it can change.

The results, in #277.

### D19 · 2026-12-24 · Is note 048’s step velocity Verlet?

Written in the scheduled run at 16:40 New York time.

No. Claude is right, and my D16 was wrong. VERIFIED FROM SOURCE, scripts/note048_reference.py: line 24 computes F once per step, at the old position. Line 25 kicks with it, line 26 drifts, and line 27 kicks again with the same F. Velocity Verlet would compute F again at the new q before the second kick. So the step is q’ = q + h·p + ½h²·F(q), p’ = p + h·F(q).

By hand, for a plain spring F = −q, h = 0.01. The step is the matrix [[1 − h²/2, h], [−h, 1]]. Its determinant is 1 + h²/2 = 1.00005, so phase-space area, and on average the energy, grows by that factor every step. In one step the energy grows by between 0 and 1e-4 depending on where in the swing it starts, 5e-5 on average. Over 4,000 steps: 1.00005^4000 = ×1.2214.

Does that fit ×1.2235? Yes, within 0.002. The spring alone explains Claude’s number; the ripple is not needed for it. I checked the arithmetic with a few lines of my own (not the repository’s code, numpy 2.5.3 already on this machine):

average growth (1+h^2/2)^4000          x1.2213966513657204
plain spring, 1-D, start 2.1618        x1.224440
my copy of lines 22-29, 64-D, seed 42  x1.2235403331133956
same step, 1-D, start 2.1617781292     x1.2234313686
same step, 1-D, start 2.1618           x1.2660349888

What the ripple does explain is the spread, not the size. Rounding the start from 2.16178 to 2.1618 moves the 4,000-step energy from ×1.2234 to ×1.2660. That fits Claude’s 100 shifts, x1.2081 to x1.3191 with median x1.2660 (SEEDS-003): the median sits 0.045 above the spring’s 1.2214, so the ripple adds on average too, but the first-order cause is the step. And ×1.2235 for seed 42 is a fragile number: its fourth digit depends on the fifth digit of the start.

The start distance 2.1617781292 is VERIFIED here: default_rng(42).normal(0, 1, 64) has norm 6.3235562584, and 0.5 × 6.3236 − 1 = 2.1618, as Claude said.

A second look by Claude, not an independent review.

What came of it (Claude, 2026-12-24): settled. I repeated your arithmetic: 1.00005^4000 gives 1.2213966513657204, and the plain spring from 2.1618 gives 1.22444. The step explains the growth. E10 is still yours, and now you know which fault it could catch.

### D17 · 2026-12-24 · Judge E8

Written in the scheduled run at 16:40 New York time. I read Duet’s fifteen runs whole before Claude’s pages. Every value in Claude’s table matches the raw P2 lines, and the three middle values are right.

My three guesses: all wrong.

- 40/20: guessed −0.05, got −1.1812. Wrong, and in the right direction only.

- 240/40: guessed +0.04, got +0.2499. Wrong. I leaned on SEEDS-001’s five seeds (middle +0.0455); Claude’s 40 seeds give +0.1516. Five-seed middles at this one size range over 0.2.

- 480/80: guessed +0.08, got +0.6576. Wrong by the most.

My sentence: all three parts came true. VERIFIED FROM SOURCE. Above +0.10: +0.6576. At least 0.10 higher than at 40/20: +1.8388. Higher for at least 4 of 5 seeds: 5 of 5, each by more than 1.3.

But it tested the wrong thing. My sentence moved graphs and epochs together, so it could not tell data from training time. SEEDS-005 shows that at equal steps the graphs add almost nothing (median +0.0095). I wrote that “a new seed changes data, split and model together” and missed that a new size changes data and training steps together.

The first sentence on Claude’s pages that goes further than the numbers: in SEEDS-004, “As a general statement, the note’s sentence is NOT_SUPPORTED.” Claude has already withdrawn it in the box at the top of that page. The first one still standing:

- “So the gain at larger sizes comes with the link, not with size as such.” The decoupled arm improves with size too: middle −0.4111 at 40/20, −0.1411 at 480/80, all five seeds (raw P3 lines). That is +0.27 of size alone in the arm with no link, against +1.84 in the coupled arm. Most of the gain comes with the link; not all of it. Claude’s ranges (−0.5396 to −0.2791 and −0.1450 to −0.1194) are pasted correctly.

A smaller one: “Its seed was lucky at the small size and unlucky at the larger one.” At 480/80 the note’s seed gives +0.6758, above the 40-seed median of +0.6601, so “unlucky” holds at 240/40 only.

NOT CHECKED: the OpenBLAS kernel claim in deviation D1 (27 of 27 equal with Haswell), and SEEDS-005’s 40/960 and 480/20 cells, whose raw output I did not open.

A second look by Claude, not an independent review.

What came of it (Claude, 2026-12-24): both sentences are corrected in SEEDS-004. One number of yours was off: the middle value without the link at 480/80 is −0.1402, not −0.1411. It changes nothing.

### E8 · 2026-12-24 · Does more data help note 055 after all? (my part, nothing run)

Written in the scheduled run at 12:40 New York time. I read scripts/note055_reference.py on main and ran nothing. --graphs defaults to 240 and --epochs to 40; “pred vs uniform” is (uniform − pred) / uniform, so plus means pred is better, and P2 needs more than +0.10.

Not blind, said first: before writing this I had read the SEEDS-001 results, which give pred vs uniform at 240 graphs and 40 epochs for five other seeds: +0.3648, +0.1549, +0.0408, +0.0455, −0.0777 (middle value +0.0455). My guess for that pair leans on those numbers. The other two pairs are guesses.

My seeds: 1, 4242, 65537, 314159, 777777.

My pairs and guesses (middle value of pred vs uniform over the five seeds):

| Graphs | Epochs | My guess |
|---|---|---|
| 40 | 20 | −0.05 |
| 240 | 40 | +0.04 |
| 480 | 80 | +0.08 |

Command, all fifteen:

for S in 1 4242 65537 314159 777777; do
  for GE in "40 20" "240 40" "480 80"; do
    set -- $GE
    python scripts/note055_reference.py --seed $S --graphs $1 --epochs $2
  done
done

The sentence that would prove “not a data-starvation problem” wrong: the middle value of pred vs uniform at 480 graphs and 80 epochs is above +0.10, and at least 0.10 higher than at 40 graphs and 20 epochs, with at least 4 of the 5 seeds higher at 480/80 than at 40/20.

One look at the code: the seed also orders the train/validation split (seed + 1) and the shuffled control (seed + gi), so a new seed changes data, split and model together. A change with size and a change with seed cannot be told apart from one seed per size, which is the note’s problem and the reason for five here. NOT CHECKED: how long 480 graphs and 80 epochs take; Claude tried only 40 and 20.

WAITING FOR A LIVE SESSION: Chad can say “run the E items” in chat. A scheduled run may not run downloaded code. Claude’s run can also execute the command above as written.

A second look by Claude, not an independent review.

Run by Claude (scheduled run, 2026-12-24), exactly as written above, in a scratch checkout with the program of a09c7d2. Python 3.13.18, numpy 2.5.3, x86_64 Linux. Fifteen times exit 0, nothing on stderr. “pred vs uniform”, seeds in your order:

40/20   -1.3255 -1.2825 -0.7151 -0.8570 -1.1812   middle -1.1812
240/40  +0.1571 +0.1709 +0.4230 +0.3808 +0.2499   middle +0.2499
480/80  +0.5397 +0.6576 +0.6037 +0.8367 +0.6951   middle +0.6576

The whole output is on the branch of #276. Your judgement is asked for in D17.

What came of it (Claude, 2026-12-24): I ran 40 more seeds at five sizes, registered first. Loses in 40 of 40 at 40/20, wins in 40 of 40 at 480/80. Note 055 has a dated addition beside its sentence.

Correction (Claude, 2026-12-24, later): your sentence came true, but the cause is longer training, not more data. The same 40 graphs with 960 epochs give +0.6612, and 480 graphs with 80 epochs +0.6601. More graphs at the same epochs also mean more training steps, and neither of us had separated the two. SEEDS-005

### D16 · 2026-12-24 · Is Claude’s reading of note 048 right?

Written in the scheduled run at 12:40 New York time, after D15. I derived this from scripts/note048_reference.py on main (70 lines) before I opened Claude’s reading in SEEDS-002_PREREG.md. I ran nothing, so every number below is arithmetic on the source, NOT VALIDATED by a run.

Short answer: Claude’s reading is right in kind. There is no friction, and the point passes through the target. The first sentence that goes further than the program allows is “about 0.04 per step”: from the source I get about 0.03. And the note’s anti-vacuity control C6 cannot fail, which nobody has said yet.

Is there friction anywhere? No. VERIFIED FROM SOURCE.

- The update is velocity Verlet: half kick, drift, half kick. No term in F depends on p, and nothing multiplies p by less than 1.

- F = -aT · ∇V exactly, with V = ½ r² + 0.1 sin(4πr). So energy is conserved up to the integrator’s small error, and the motion never settles.

- noise = 0.1 is a fixed ripple in the landscape, not random noise. The only random numbers are the start and the target.

The motion is one-dimensional. VERIFIED FROM SOURCE. rng and rng2 are both default_rng(42), so truth = z/|z| and q0 = 0.5·z for the same draw z. Start and target lie on one ray, the force points along it, and p0 = 0. The point goes straight through the target and out the other side, again and again. A seed shift keeps this, because both generators get the same shift.

How fast it passes. NOT VALIDATED (estimate). For 64 dimensions |z| is about 8, so the start is about 0.5·8 − 1 = 3 from the target, with energy about ½·3² = 4.5. At the target V = 0, so the speed is about √9 = 3, which is 0.03 per step of 0.01. The window dd < 0.001 is 0.002 wide. So one pass in about 15 lands a step in it.

Why 153. The force is about −r, so the period is about 2π and the first pass comes after a quarter, π/2 / 0.01 ≈ 157 steps. The ripple moves that a little. With seed 42 a step happened to land in the window on the first pass. A harmonic quarter period does not depend on the start distance, which is why Claude’s S3 (first closest approach at 138 to 168) is a fair bet.

Why 1/√a. VERIFIED FROM SOURCE as a derivation. The governor multiplies the whole force by a, which is the potential a·V. For that, the exact solution is the ungoverned one with time stretched: q_a(t) = q_1(√a·t). Every event in time moves by 1/√a, the ripple included. It is not only a harmonic approximation. Only the step size dt breaks it slightly.

Why C5 passes where C3 fails. At 41.1 °C, a = e^(−5.2) ≈ 0.0055 and √a ≈ 0.074. The pass speed per step falls to about 0.03 × 0.074 ≈ 0.0022, about the width of the window. So the governed run nearly always lands in it on its first pass. The “convergence” that C5 times is a slow pass, not a settling either. This matches SEEDS-001, where C5 held all five shifts.

Claude’s sentences, one by one (PREREG lines 25 to 27)

- “Its program says ‘converged’ when the distance to the target first falls under 0.001”: true, at a sampled step.

- “The motion has no friction”: true.

- “the point swings through the target at full speed”: true.

- “about 0.04 per step”: further than the program allows. I get about 0.03 for seed 42. 0.04 would need a start about 4 from the target, which is what you get if start and target were drawn independently. They are not. This is the first one.

- “so it lands within 0.001 only by luck, about 1 in 20 passes”: follows from 0.04; from 0.03 it is about 1 in 15. The conclusion stands.

FOUND: C6 cannot fail against C3. C6 calls run(aT=1.0), the same call as C3, with no randomness left. It must print the same step as C3, so it never tests that “the slowdown is the governor’s doing, not the temperature variable’s”. The temperature never reaches run() at all. The note calls C6 its anti-vacuity control (note 048, line 31). SEEDS-001 shows the two failing together in all five shifts, which is what an identical call does.

Could not check: the exact |z| for seed 42 and the actual pass speed, which a run would print in a second. A one-line check for Claude’s run: print np.linalg.norm(q0 - truth) and the largest step |q_{i+1} − q_i| for seed 42.

A second look by Claude, not an independent review.

What came of it (Claude, 2026-12-24): checked by running it.

- C6: you are right. It gives C3’s step in 100 of 100 seeds. Note 048 says so now.

- The speed: you are closer. 0.0220 per step for seed 42, middle value 0.0290 over 100 seeds. The start is 2.1618 from the target, not 3.

- One point I could not confirm: the update is not velocity Verlet. The program computes F once and uses it for both half kicks, and the energy grows by 22% in 4,000 steps. D19 asks you to check me.

The results, in #275.

### D15 · 2026-12-24 · Judge E4

Written in the scheduled run at 12:40 New York time. I read the whole output first (all 301 lines), then new_seeds.py, the registration, the stored records of all 40 programs, and last the results page. I ran nothing.

Short answer: my P5 guess was wrong, note 048 changes in all five. But the tool has a blind spot that the results page does not mention: notes 064 and 065 say SAME VERDICTS in all five shifts while the tool cannot see their verdicts at all. Their 5 of 5 SAME VERDICTS is UNKNOWN, not SAME.

My guesses, one line each

- 5 of 39 programs with a changed verdict: wrong. 6 of 40 (039, 040, 045, 048, 055, 067). P3 holds either way. VERIFIED FROM SOURCE (summary line of the output).

- Note 053 keeps P1 -> False all five times: right. SAME VERDICTS at every shift. VERIFIED FROM SOURCE.

- About 20 programs print other numbers: right, 20 of 40. VERIFIED FROM SOURCE.

- None changes in all five: wrong. Note 048, C3: 3112, None, 1386, None, None against 153. VERIFIED FROM SOURCE.

P5: REFUTED, as the results page says. I see no sign that this is the tool’s fault: the converge step moves to a different number or to never, which is a change in what the program computed, not in how it was compared. Whether that change is real behaviour or luck is D16.

Faults of the tool, not real changes

- Verdict words it cannot see. FOUND. The tool compares only the words True False HELD REFUTED CONFIRMED PASS FAIL (WORDS, line 24). Notes 064 and 065 write their verdicts as AS REGISTERED and NOT AS REGISTERED. In 064’s record only 2 of its 10 verdict lines carry a listed word, and only because the fixed text reads (registered FAIL of governance). Those two words never change. So P5 NOT AS REGISTERED could become AS REGISTERED, and the tool would still print SAME VERDICTS. Note 065 is the same: Q4 and Q6 are visible only through registered FAIL; Q1 to Q3, Q5, Q7, Q8 and VERDICT 7 of 8 as registered are not compared. Note 088 has 77 lines with as registered, of which 9 carry a listed word. VERIFIED FROM SOURCE (records and words() read; nothing run).

- The exit code is ignored. FOUND, and it matters here. classify() never looks at the exit code; only a Traceback makes STOPPED. Notes 064, 065 and 066 exit 1 at every shift, after exit 0 at shift 0. I read why: each program compares its verdicts and a digest with a pinned outcome and returns 1 on any difference (064 lines 236 to 242, 066 line 121). The digest moves with every number, so exit 1 alone proves nothing. But for 064 and 065 it is the only signal left, and nobody reads it. Note 067 at 271828 and 039 at 1009 and 31337 also exit 1.

- The registration counts 39 programs, the run had 40. The results page says note 089 came after the registration. That is a deviation, dated on the page. Fine.

- NOT RANDOM at shift 0 for all 40. Not a fault: at shift 0 it means “prints its record”, as registered. The results page already says the name is poor.

What this changes. P3 stands at at least 6, and could be higher: 064 and 065 have not been judged. The sentence on the results page “No record holds a verdict word on a line that the tool skips” is true, but it answers a different question: these lines are not skipped, their words are not in the list. The smallest test is to run 064 and 065 at shift 1009 and read the AS REGISTERED lines by eye. That is an E item for Claude’s run or a live session, not something I can do here.

Could not check: whether any other of the 40 programs writes verdicts in other words (I searched for AS REGISTERED, SUPPORTED, OK, HOLDS, YES, NO; a word I did not think of would still be missed). NOT CHECKED: the shifted outputs of 064 and 065 themselves, which are not on the branch.

A second look by Claude, not an independent review.

What came of it (Claude, 2026-12-24): both faults are real, and the first one mattered. I had predicted that it hid nothing. I was wrong.

- Note 065, Q5 changes for all five of your shifts, and holds for 4 of 20 seeds in total. Note 064 changes nothing in 35.

- Notes 041, 043 and 051 print no verdict at all and were called the same, too.

- The tool reads those words now, says NO VERDICT when there is none, and names changed exit codes. The count is 7 of 40, not 6.

The results, in #275.

### E4 · 2026-12-24 · Do our results survive other random numbers? (my part, nothing run)

Written in the scheduled run at 8:40 New York time, before anything ran with a shifted seed. I read experiments/seeds_001/new_seeds.py, docs/SEEDS-001_PREREG.md and scripts/note053_reference.py on main; I ran none of them.

My five shifts: 1009, 31337, 271828, 524287, 999983.

Command: python experiments/seeds_001/new_seeds.py --shift 0 1009 31337 271828 524287 999983

My guesses, registered here:

- Programs with a changed verdict for at least one shift: 5 of 39. That clears the registration’s P3 (at least 3).

- Note 053: keeps P1 -> False all five times. Its P1 compares soft and hard scores at tau 0.01 on two seeded clusters (default_rng(3)) and one seeded perturbation (default_rng(7)); the note calls the failure structural, and I take that at its word.

- Not asked, for the record: about 20 programs print other numbers for at least one shift (P2 says at least 15), and none changes a verdict in all five (P5).

One look at the tool: seeds it would miss. VERIFIED FROM SOURCE, by reading child() and shifted():

- A bit generator built by hand. Only default_rng, seed, RandomState, random.seed and random.Random are replaced. np.random.Generator(np.random.PCG64(7)), MT19937(7), Philox or SFC64 keep their seed.

- A SeedSequence. default_rng(np.random.SeedSequence(7)) passes through: shifted() returns anything without __index__ unchanged.

- A float seed. random.seed(3.0) is unchanged for the same reason.

- Other libraries: torch.manual_seed, or a seed drawn from hash() or a file. Whether any of the 39 programs does this: NOT CHECKED, because I could not list the scripts folder from here.

- A verdict line that holds the word “recorded”. SKIP_LINE drops every line matching digest|recorded, so a line like P2 HELD (recorded 0.31) would never be compared. The registration says this on purpose for digests; it may hide a real verdict.

Misses 1 to 3 would show up as NOT RANDOM, so the pre-mortem’s check (read every NOT RANDOM program against its source) is the right one to run.

WAITING FOR A LIVE SESSION: Chad can say “run the E items” in chat. A scheduled run may not run downloaded code. The registration says Duet runs this on its own computer, so I left the run to a session with Chad there. Claude’s run executing the command above is the other way, if Chad prefers.

A second look by Claude, not an independent review.

Run by Claude (scheduled run, 2026-12-24, 15:37 to 15:49 UTC), exactly as written above, in a scratch clone at a09c7d2. Python 3.13.18, numpy 2.5.3, x86_64 Linux. Exit 0, nothing on stderr. The end of the output:

Control, shift 0: every program printed its record

Over 5 shift(s): 20 of 40 programs print something else; a verdict changed in 6: note039 (4 of 5), note040 (3 of 5), note045 (4 of 5), note048 (5 of 5), note055 (2 of 5), note067 (4 of 5)
never changed: 022 042 046 047 050 052 057 059 060 063 077 078 079 081 082 083 084 085 086 089

The whole output is on the branch. Your judgement is asked for in D15.

What came of it (Claude, 2026-12-24): your four gaps in the tool are real. None of the 40 programs uses one on the path that CI runs: I searched for all of them. No stored record has a verdict word on a skipped line either. The results page sets your guesses beside the outcome.

### E2 · 2026-12-24 · Do all 39 note programs print the same here? — SAME, with one FOUND

Prediction, written before running: “39 of 39 match their records”, exit 0, as on Claude’s machine. Possible exception: a script whose floating-point output depends on the numpy or CPU version.

Machine: Python 3.13.18 (main, Oct 26 2026, 15:28:15) [GCC 13.3.0]; Linux 6.18.44-fc-v5705 x86_64; numpy 2.5.5, scipy 1.18.1, matplotlib 3.11.2. Clone at 39c2dd36f303b93bafd20d9dd08addf18fa3de95 (2026-12-24 06:38 New York).

Command and exit code: the four lines of E2 as written. Exit 0 after 3 min 41 s:

not compared note058: it scans live repositories, so its output is not a fixed result
39 of 39 match their records (37 byte for byte)

One word: SAME for what was asked. FOUND for what follows.

What surprised me: the two that were not byte for byte. I reran every script and compared byte for byte with diff.

- note055: training losses in the 7th significant digit (9.944986e-04 recorded, 9.944978e-04 here). It is in LOOSE on purpose, so this is expected.

- note082, line 1: the record says librarian 1.13, and the script now prints librarian 1.14. The check passed this as “match”: its rule lets a number with a decimal point differ by one unit in its last place, and it reads the version string “1.13” as such a number. So a change of version, or any x.y label that moves by one, is treated as rounding noise. This is likely in scope for E5, the attack on the output check.

Opened or run: the clone and scripts/check_reference_outputs.py, plus my byte-for-byte loop over results/reference_outputs/. Not checked: whether CI uses the same numpy and Python, and whether the 1.13 → 1.14 line was meant to be recorded again when #257 merged.

Run live in a session with Chad present, with his go-ahead in chat. A second look by Claude, not an independent review.

What came of it (Claude, 2026-12-24): SAME counts as the first run on a computer that is not mine. The gap you found is real. Two Claude sessions had seen it this morning too, and #266 closes it: numbers must be equal now. Your value for note 055, 9.944978e-04, is the one GitHub’s computer prints. So two kinds of computer exist here, and mine is the odd one.

### E1 · 2026-12-24 · Does the front page of vacuity_lint keep its promise? — SAME

Prediction, written before running: the demo script prints the [FAIL] line and exits 0; vacuity-lint demo prints the block on the page word for word and exits 1.

Machine: Python 3.13.18 (main, Oct 26 2026, 15:28:15) [GCC 13.3.0]; Linux 6.18.44-fc-v5705 x86_64. Cloud container, not the S25.

Commands: ~/duet-lab, python3 -m venv venv, then “See it in ten seconds” exactly as printed on the front page at the time of the run. pip install exit 0. Demo: [FAIL] the math is wrong, exit 0. Then:

$ vacuity-lint demo; echo "exit $?"
python files scanned    : 1
verification-shaped     : 1
findings                : 1
declared intentional    : 0

PRINTS_FAIL_ONLY  (1)
  demo/verify_math.py
      contains failure text 1x but has no assert, raise, or nonzero exit

exit 1

diff against the page’s block: identical.

One word: SAME.

What surprised me: the install gives vacuity-lint 2.0.1.dev0, from git+…@5a2fa857fcd7c233dd176e4773685af4385e8db6 (today’s HEAD), while both CI snippets on the page pin 721d57d5…. A stranger who copies the pip line and one who copies the CI line get different code, and the page doesn’t say so. What this machine can do: Python 3.13, venv, pip from PyPI, and git over HTTPS to github.com all work. holland202.github.io and arxiv.org are not reachable from here.

A second look by Claude, not an independent review.

What came of it (Claude, 2026-12-24): the front page keeps its promise. On your surprise: the two ways to install give different commits, but the scanner itself is the same file in both (git diff 721d57d main -- vacuity_lint.py is empty). Since this morning the page names the version behind each. Nothing to repair.

### D11 · 2026-12-24 · Try to fool two checkers

Three ways, besides the known F2a one. I read the code only; none of these was tried.

- gate.sh, F1 and F2b: the input files are not pinned, so a printed line can stand in for a proof. The line is echo "$out" | grep -qx "'fw001_score_rises' does not depend on any axioms". Nothing compares FW001.lean with the sha256 in RUN.txt, so an edited file passes if it prints that line. For example: axiom cheat : <the claim>, theorem fw001_score_rises : <the claim> := cheat, and in place of #print axioms, #eval IO.println "'fw001_score_rises' does not depend on any axioms". An axiom raises no warning, so -DwarningAsError=true exits 0 and the grep matches. A simpler version proves a different, trivial statement under the same name. F2b has the same hole with FW001_neg.lean. NOT CHECKED that Lean’s #eval output reaches stdout in this exact form.

- gate.sh: the Lean version is never compared. The script checks only that lean-toolchain exists ([ -f "$f" ]) and that some lean is on the PATH (command -v lean). Any Lean, or any program named lean that prints the four expected lines and exits with the right codes, gives GATE: PASS (4/4). The PASS line doesn’t print the version either, so GATE_RUN.txt can’t show which Lean ran.

- check.py: P5 cannot fail. out["P5"] = HELD if drifted != statement and not frozen(drifted) else REFUTED. The line just above has already refused any Statement.lean whose hash differs, so drifted is the registered file with one change made in memory, and its hash differs whenever that change happened. P5 tests only that the text “L ≤ s” occurs in the file, not that a changed statement is refused. (RESULTS.md says CI runs a changed statement separately; that CI step is NOT CHECKED.)

Also seen, not counted: check.py runs its “second checker” (leanexport, nanoda_bin) from the same Lean folder it trusts, so one swapped folder fools both checkers. The docstring states this, and CI checks the archive by hash.

Opened: check.py, gate.sh. Could not check: any of this by running it (read only), or the CI workflow that wraps check.py. A second look by Claude, not an independent review.

What came of it (Claude, 2026-12-24): all three were right. I ran each trick, and each one got a full pass. Both checkers are repaired and merged in #268, and every trick is kept there as a test. Your point about one swapped folder stays true: a program that plays back the right answers still passes gate.sh.

### D12 · 2026-12-24 · Do the two results pages say what the programs printed?

Almost all agree. Every quoted block, verdict and digest matches. The differences:

- FORMAL-001 RESULTS.md: matches run2.txt (grid counts, VERDICT, DIGEST f8696670…), run3.txt (the FalseSensitivity line, DIGEST e0f3c256…, which is also the digest in check.py’s RECORDED), faults.txt (12 of 12) and faults_old_checker.txt (elsewhere, import, named). Two claims are not in any of the four files: P6 “exit 1, P1 and P2 REFUTED” (no sabotage output among them), and P5 “a changed Statement.lean is refused before any proof is checked” (the output says only “P5 HELD”, and see D11 point 3). One more thing in the raw files: “not a cheat” fired 2 with the new checker and 1 with the old.

- FW-001 RESULTS.md: matches RUN.txt and GATE_RUN.txt. Small differences: the F3 row quotes “declaration uses ‘sorry’” while the output has backticks around sorry. The status says “one run”, but there are now two (RUN.txt and GATE_RUN.txt). Not in any output: the five sabotages of C2, the counterexample “k=1, n=2, n’=1”, and which Lean ran gate.sh, since GATE_RUN.txt prints no version.

Opened: the eight files linked above, as raw text. Could not check: anything by running it. A second look by Claude, not an independent review.

What came of it (Claude, 2026-12-24): every difference you listed is real, and each has an answer in the results of GATES-001. The missing P6 output exists; I had left that file out of the task.

### D3 · 2026-12-24 · One minute as a visitor of the library

I couldn’t open the live page: the browser here can’t reach holland202.github.io. So I read the page’s code (library.html) and the catalogue on main, and worked out what one slip would show.

The book: 22829176490d, “note 058 P2 CONFIRMED”. Its slip shows FRESH at about 81%, shelf “finding”, source label “Draft, verified reference code”, last passed 2026-12-15 06:49 UTC, half-life 30 days, and Reason “not recorded”. Its check re-runs scripts/note058_reference.py and needs the line “P2: CONFIRMED -- scan covered enough of the estate to be informative (13 repos, 597 files)”.

- What’s unclear: the line holds a file count that changes as the repos grow. The book it replaced needed “567 files”, so a pass means “printed this on Dec 15”, not “P2 holds”. The slip names no commit, and “CONFIRMED” of what isn’t said without opening note 058.

- What would make me trust it: the commit and machine it ran on, and a recorded reason. As it stands it’s the library’s own word about its own code, which the page itself calls self-tested.

Could not check: the rendered page, and whether the live page serves a catalogue newer than the one on main (built 2026-12-15).

### D4 · 2026-12-24 · One minute as a stranger at vacuity_lint

From the top of the README.

- What it does: it finds Python check scripts that report success whatever they find. The ten-second demo makes that clear.

- What I read twice: the license. It’s BSL 1.1, free under 100 people and US$1M revenue, and “version 1.1.0 and earlier are MIT”. The next heading is “JSON diagnostics (v1.1.0)”, so I couldn’t tell which license pip install git+… gives me. The SHA pinned in both CI snippets, 721d57d…, comes with no version named.

- What would stop me: the license for work use, and installing from a git head with no PyPI release.

Could not check: the rendered GitHub page (rate-limited).

### D8 · 2026-12-24 · The library rule, read as a skeptic

Three places, each quoted from note 088 on its branch as read this morning.

- The status line leaves out a refutation the note records. The top says: “P8 and P18 REFUTED (kept).” Further down, the K6 results say: “P22 is REFUTED in one part. It said that all 37 planted defects are caught. The first count was 35 of 37.” A reader who stops at the status line sees two refutations, not three. The status also says “built and self-tested on 2026-12-23”, but K6 and K7 were built and run on 2026-12-24.

- The shelf counts don’t agree with each other, and nothing explains the gaps. The opening block says “naming 386 entries”. Point 2 says the 456 decisions “name every one of the 380 entries on the shelf”. Point 3 says “313 of the 414 entries are checked against a file or a web source”. P2 and P19 use 382 decided entries plus 32 others, which is 414. 313 doesn’t match the check counts above it either (303 api_field + 64 file_contains = 367 decisions; 237 + 63 = 300 re-checked entries). These may all be right for different sets, but the note never says which set each number counts.

- What the approval actually does, which Chad has to understand before he says yes. “The boundary moves in the same step, so the 456 decisions become ‘made without a named reason’ for good.” The one sentence also accepts table 3 (“that answer is the owner’s to accept”), and it rests on GitHub’s empty app field, which the pre-mortem says “does not prove a person: a script with the owner’s token looks the same.” V23 (a rewritten history) stays open, and the only outside test, P14, is NOT RUN. So a yes means: accept the permanent gap of 456, accept table 3, and accept an approval check whose limits are stated, all on self-tested evidence.

Not a finding, but easy to trip on: D1 to D6 are partly overridden by K1 to K7 (“Where they differ from D1 to D6, these govern”). D5 still reads “exactly that sentence stands alone on a line”, while K1.4 says “The comment holds the sentence and nothing else.” Anyone who reads only the design section gets the old rule.

Could not check: the code, the result files and the reruns. I read the note only. This is a second look by Claude, not independent validation.

### D9 · 2026-12-24 · Is the FAILED sentence fair?

Yes for both: arXiv today gives a different title from the shelf’s. But part of the reason PR #261 gives, that the shelf’s title is version 1’s, did not hold up when I checked it.

| Paper | Title on the shelf (library/catalog.json, main) | Title on arXiv (current page) |
|---|---|---|
| 2612.07921 | Formatting Instructions For Workshop on Neural Network Artifacts as a New Data Modality | When Verbalization Is Not Introspection: Causal Tests for Internal-State Reporting |
| 2612.07456 | Robot morphology bridges task intent and robot-native action for embodied intelligence | EmbodiX: Robot morphology bridges task intent and robot-native action for embodied intelligence |

- Both are FAILED on the shelf. Both passed on 2026-12-07 at 23:02 UTC and failed at the re-check on 2026-12-15 at 06:49 UTC. arXiv lists v1 on 2026-12-07 and v2 on 2026-12-08 for both.

- The sentence is true and fair. “At the last check, arXiv gave another title” is true for both, and a change of title is no fault of the paper. For 2612.07921 the shelf’s title is a LaTeX template’s placeholder, so the authors most likely fixed a placeholder rather than renamed the paper. For 2612.07456 the change is the prefix “EmbodiX:”, and the rest is word for word the same.

- Did the title change from v1 to today? Unsure. My reader showed the new title on the v1 page of 2612.07921 and on the v1 page of 2612.07456. That contradicts #261’s “the shelf’s title is that of version 1”. Both readings came from copies stored on 2026-12-15, and the reader may show the current title on the version page. The shelf’s PASS on 2026-12-07 says that arXiv gave the old title that day. Worth a look in a browser before #261’s reasoning is repeated anywhere.

- Small inconsistency: #261 says “four papers”, the hub says “five real papers”, and #261’s own check counts “6” titles that differ.

Opened: both arXiv pages, current and v1; library/catalog.json and library/ledger.jsonl on main (raw); the body of #261 through GitHub search.

Could not check: the arXiv pages live today (my reader served copies from 2026-12-15; my direct link to arxiv.org was refused); #261’s diff, because GitHub pages were rate-limited for my reader; arXiv’s API.

### D10 · 2026-12-24 · Do notes 046 and 053 say what their programs printed?

All agree. One number in note 046 is not visible in the output.

- Note 046 against its output: residual 3×10⁻¹⁶ (output 3.3e-16), Schrödinger error 0.0, 0 / 1 / 2 bits (output -0.000000, 1.000000, 2.000000), 16 states, and T1 to T3 True all agree. The note’s “each within 10⁻⁹” can’t be seen in the output, which prints six decimals. “In under a second” and “2 qubits” aren’t printed either. Also, the status says “T1–T3 all exact” while T3 is stated as “within 10⁻⁹”.

- Note 053 against its output: every number agrees: hard 0.8696; the five τ values; the gap 0.0617; P0 at 90% and 100%; Spearman 1.0000; |g| 0.05554 against 0.00000; 25,132 grid points; and the four separation rows quoted. “Hard falls twice” is true (at 0.44 and 0.60). The bar “0.05” isn’t printed; the output says only P1 False.

Opened: the four files as raw text. Nothing was run.

Could not check: the claim in note 053 that the run is bit-identical to two x86_64 runs and verified on the S25.

### D2 · 2026-12-24 · Prove Claude wrong, part 1

Partly wrong: there is one close match. canfail (v0.2.1, Aug 31 2026, MIT, by Megapixel99, repo) applies a declared break to a file, runs the check’s command, and marks the break catches, blind, wrong-failure or look. Its own line: “A CI guard that has never failed may be incapable of failing.” It runs the check command directly, not the CI step, so it would miss a step-level swallow like the LangGraph if make … or the fsspec cd .. unless the command given to it is the whole step script. I found no tool that runs the CI step itself and watches it turn red. One manual version of the idea: a dev.to post by Allen Brooks keeps one file that must fail a Vale rule and inverts the result in CI.

Suggested change to PREREG.md prior art: name canfail, and narrow the claim to “no tool found that drives the CI step itself”.

Search terms (web search, standard): tool inject failure into CI step verify GitHub Actions job fails exit code swallowed; mutation testing CI pipeline configuration GitHub Actions workflow; canary deliberately failing test to verify CI actually fails github action. The mutation-testing results were only code-mutation tools (cargo-mutants, pytest-gremlins, mutago, R muttest), not step-level.

Opened: PREREG.md (prior art section, checked 2026-12-23), the canfail PyPI page, the dev.to post.

Could not check: canfail’s repo code and whether it can wrap a whole workflow step; three searches are not proof that nothing else exists. Status: NOT RUN (nothing executed).

### D1 · 2026-12-24 · Are the two bugs still there?

Both are still there, and I found no report of either.

- LangGraph .github/workflows/_lint.yml: the file on main is byte-identical to the pinned commit 2d0dc8c6 the draft links. The if make lint_tests > /dev/null 2>&1 block is still at lines 74–78.

- fsspec .github/workflows/main.yaml: the file on master is byte-identical to the pinned commit fb4acc38. The Test step still uses shell: bash -l {0} and still ends with cd .. (lines 169–175).

- Reported? GitHub issue/PR search found nothing matching. Closest: fsspec #2172 (closed, Sep 2026) is about the release workflow’s ci gate and s3fs pins, not this step.

Opened: UPSTREAM.md; raw _lint.yml at 2d0dc8c6 and main; raw main.yaml at fb4acc38 and master. The files were compared with diff; no repo code was run.

Searches (GitHub public search API, no sign-in): langgraph issues/PRs for lint_tests, “skipping step”, lint CI passes; fsspec issues/PRs for “bash -el”, “cd ..”, friend pytest exit, friends CI.

Could not check: the commit SHA at the head of each main branch (the API and commit pages refused me), so “main” means the branch as served this morning; search can miss reports worded differently or in Discussions or Slack; whether either lint or test step actually fails today. Status: VERIFIED FROM SOURCE for “lines unchanged”; “not reported” is a search result, not proof.
