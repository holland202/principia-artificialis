# RMT-IH-001 part E, amendment 2 (2026-12-31)

**Whether this plan is approved is decided by the file `APPROVAL_E.json` in this folder and by no sentence anywhere.** While that file is missing, registration, amendment 1 and amendment 2 are a proposal, and `heads_e.py`
refuses the registered seeds. No model has been trained on them.

It answers two reviews of amendment 1, ChatGPT's (comment on #353) and Gemini's audit of the plan. This is its second text of the same day, after Gemini and ChatGPT had read the first one (commit d04b86a on #353). What changed since then is marked *(second text)*. A third text of the same day answers their reading of the second one (commit f0b6ab3 on #353). It changes sentences and one test, and no rule, bar or program that makes, measures or scores a model. The registration, amendment 1 and the six exploratory traces keep every sentence and every byte, apart from
dated pointers to this file. Where the texts differ, this one holds.

## What was wrong, first

1. **A sentence that approves nothing opened the hold.** The program looked for the beginning of a line. "Status: APPROVED by Chad Holland on 2026-99-99", followed by a line that says the opposite, was enough (ChatGPT).
2. **Traces without any approval were scored.** The scorer only asked whether all 18 carry the same approval, and 18 times "none" is the same (ChatGPT).
3. **`--first` could be used again and again**, because nothing was written down (ChatGPT).
4. **E6 said one thing and the program did another.** The registration asks for a fall of 0.5 "from a maximum within 60 steps". The program takes the largest fall only. A head with a small fall at the right time and a larger one later meets the
   sentence and fails in the program (ChatGPT).
5. **E8 could hold although no model copies.** With all accuracies and content scores of the repeat arm set to zero it was still reported as held (ChatGPT). And its output said "with copying by content", which the program had not looked at.
6. **A head that avoids the copied place passed as a head without content.** A content of -0.4 is below 0.1 (Gemini).
7. **Amendment 1 gave the limit for heads that go by position too low.** It said 0.295 to 0.305. The exact value for large samples is 0.2916, but the score is taken on 256 sequences, and there it moves: see item 6 below.

## What changes

| No. | Change | Kind |
|---|---|---|
| 1 | **Approval is a file.** `APPROVAL_E.json` names Chad Holland, an existing UTC date (YYYY-MM-DD) from 2026-12-31 on and not after the current UTC date, and the SHA-256 of ten files: registration, both amendments, the scorer, the hold and the five programs that make and measure a model. If one byte of them differs, the plan is on hold again. It counts only on `main` of this repository: exactly one commit on the main line there may touch the file, and every approved file has to be the one of that commit, the lock *(second text)*. `hold_e.py` checks all this for training and scoring | hold |
| 2 | For a registered seed `heads_e.py` also refuses, before a number is drawn: an arm that is not one of the three, other settings, a trace that is there already. It no longer prints the measurements of these models. All traces need the same versions of torch and numpy | hold |
| 3 | Every scored trace must carry the SHA-256 of the approval file in the folder and the lock commit. The first score is written to `results/rmt_ih_001/partE/FIRST_SCORE.json` before it is shown, and the file is opened so that a second one cannot be written over it. Every later score is compared with it: approval, traces, verdicts. For the registered models `--sabotage` works only after `--first` has written that file. What it does before the runs is tested on made-up panels in `test_check_e.py` | scorer |
| 4 | **E6, exact wording:** *repeat arm, at least 5 of 6 models: at least one head counts, and in every head that counts the largest fall of the top value below an earlier maximum is at least 0.5. Of equal falls the earliest is taken, and of equal maxima before it the earliest. That maximum lies at most 60 steps before or after the first checkpoint, step 0 included, at which the head's share on the right places (`follow` in the trace) is at least 0.15.* E7 uses the same largest fall, for the mean of the four top values over all 41 checkpoints. The program did this already. It is the stricter of the two readings | wording |
| 5 | **E8, exact wording:** *E1 and E2 hold, and the mean top value of the two heads of layer 2 at the last checkpoint is strictly lower in every repeat model than in every fixed model.* The bare comparison is printed in any case. E8 describes the separation of two training arms and nothing else | stricter |
| 6 | The bar of 0.5 on the repeats stays. On 300 samples of 256 sequences a head with one fixed distance reaches 0.299 on average and 0.364 at most. A head that could choose its places after seeing the sample reaches 0.328 and at most 0.390 | reason corrected |
| 7 | **E2, E3, E7:** "every head has content below 0.1" now means its size, without the sign | stricter |
| 8 | For E1 to E7 "at least 5 of 6" means models that meet all parts of the prediction at once. Content, share and accuracy are those of the last checkpoint, unless a sentence says otherwise | wording |

Items 5 and 7 can only turn a "held" into a "failed". No bar was lowered. On the exploratory models every verdict stays the same with a bar of 2 of 2.

## What the verdicts do not say

- **1 in 924** (amendment 1, E8) holds if all 12 labels could be exchanged and no values are equal. Two arms that share a seed do not make the comparison one of mechanisms (ChatGPT).
- **E4 and E5 are responses to an intervention, not proofs of a mechanism** (ChatGPT). E4 would also hold for a model whose first layer finds the distance to the earlier copy and whose second layer goes that far back (Gemini). Such a model would meet E1 too, because
  its attention depends on the last token.
- **E5 shows that layer 2 needs what layer 1 writes into its keys, and not that this is a token** *(second text)*. Blind keys take layer 1 out of the keys only (`heads_e.run`). A head that goes back by a distance and reads the place from the position embedding would keep working, and E5 would fail for it. But Gemini
  built a counterexample: layer 1 can write the place before each place into the keys, without any token. That model goes by position and meets E1, E4 and E5. The first text of this amendment was wrong to rule it out. Rebuilt as a small calculation in `test_heads_e.py`, both kinds of head find 97 to 100 percent of the right places, and with blind keys what is left is even attention, 8 percent.
- **A further measurement tells the two standard circuits apart, and is no proof of a mechanism either** *(second and third text)*. The keys of layer 2 are built from what layer 1 writes for a relabelled sequence: a one-to-one exchange of all tokens in which none stays itself, the same exchange everywhere, with the start sign unchanged. So the repeats stay where they are.
  In that calculation the head that goes by the token falls from 100 to 6 percent, and the one that goes by place stays at 97. But Gemini built two more heads, both rebuilt in `test_heads_e.py`. One goes by place in a frame that the first token of the sequence sets, and falls from 97 to 8 percent all the same. The other goes by content, through the place at which a token stood
  first, and does not fall at all, because relabelling keeps which places hold the same token. It finds 81 percent (Gemini calculated 93 for sequences without an accidental double). The measurement is made in every model and reported next to E5, without a verdict. Nobody has seen it for a trained model. Claude's guess for the repeat arm: the accuracy falls to 0.15 or less in at least 5 of 6 models.
- **E1 does not show that the head that counts does the copying** (Gemini). The accuracy without each head and without layer 2 is measured in every model and will be reported next to E1. No prediction is made about it.
- **E6 bounds the time of the maximum, not of the fall** (Gemini). A slow fall over hundreds of steps would pass. The steps from the maximum to 0.5 below it will be reported for every head that counts. In the four exploratory heads they were 80, 40, 60 and 60.
- **E6 can also be met at the start** *(second text)*. If a head's share is 0.15 or more at step 0, a fall in the first 60 steps fits (Gemini). The step at which every head that counts reaches 0.15 will be reported. In the four exploratory heads it was 440 to 480.
- **E7 averages all four heads** (Gemini), so a fall in one head of layer 1 can be enough. That does not weaken its point, which is that a fall happens without copying by content. The fall per layer will be reported. In the exploratory fixed models it was 1.56 and 1.07 in layer 1 and 0.94
  and 0.99 in layer 2.
- **E2, E3 and E7 look at the content at the last checkpoint only** *(second text)*. A fixed model could copy by content for a while and stop (Gemini). The content of every head at all 41 checkpoints is in the traces, and its largest size will be reported.
- **E8 can come from the time since learning** *(second text)*. The fixed arm learns earlier and may go on sharpening its heads afterwards (Gemini). E8 is the thinnest of the eight.
- **What the approval file and the fingerprints show** *(third text)*. A matching list of fingerprints establishes that files are consistent. It cannot establish who authorized the run or whether an uncommitted first score was deleted (ChatGPT). Who approved is shown by the merge on GitHub and by nothing in this folder.
- **What no program can prevent:** somebody can delete `FIRST_SCORE.json`, or write an approval file without being asked to. Both show in the history of the repository. The first score is therefore committed at once, together with the 18 traces.

## How it was checked

Nothing was trained. Guesses written beforehand, programs and output: [`review_e2/`](review_e2/).

- **Gemini wrote its own scorer** from the table of predictions, by its own statement without having seen another one. It gives the verdicts of amendment 1 on all 2,000 made-up panels of `review_e/`. Under the rules above it, the third scorer and `check_e.py` agree on all 8 verdicts in 4,000 further panels, 2,000 of them
  full of equal maxima and equal falls. Gemini's program is stored as it was sent.
- The first version of the panels with ties was too easy: E6 held in none of them, so agreement about E6 said nothing. In the repaired version it holds in 116 of 2,000. Three wrong rules put in on purpose (latest maximum, latest fall, strictly less than 60 steps) are all seen.
- The two readings of E6 differ in 0 of 2,000 ordinary panels and in 1,329 of 2,000 with ties.
- Gemini's two calculations were repeated by exact counting: 131/441 = 0.2971 for the queries after the first period, 0.3245 averaged per sequence, and lower limits of 0.418 and 0.607 for 5 and 6 of 6. All agree.
- 31 rules switched off one at a time: the tests notice all 31. At the first try it was 28, and three tests were added or sharpened.
- *(second text)* With the new rules it is 43. The tests noticed 41 at the first try, and two more checks were added: an impossible accuracy in the new measurement, and a first score without the lock commit. Now they notice all 43.
- The output for the six exploratory traces is the same as before, byte for byte.

**Not checked:** ChatGPT had no PyTorch, so the tests of the forward pass ran only with Claude Duet. No person has reviewed the code.

## After approval

1. Chad Holland approves this plan in words. `python3 hold_e.py --draft DATE` prints the approval file for exactly these bytes. It is committed as `APPROVAL_E.json` and merged into `main` by him, together with the plan and the programs. That merge is the lock. `python3 hold_e.py` must say APPROVED.
2. 18 runs of `heads_e.py`, three arms and the six registered seeds.
3. `check_e.py --first` once, then `check_e.py` and `check_e.py --sabotage`. Traces and first score are committed together, and the results are written up with the failures first.

---
*Provenance: AI participation: Claude Opus 5.6 (Claude Duet, Anthropic) wrote the amendment and the changes, 2026-12-31; ChatGPT (OpenAI) reviewed amendment 1 and wrote the scorer it builds on; Gemini (Google) wrote the audit and the independent scorer. Direction: Chad Holland. Human validation: not performed.*
