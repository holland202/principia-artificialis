# PAIR-003: Claude's code, numbers and pick

**Status:** exploration, not registered. Self-tested only. Nobody outside has checked it.

This belongs to [PR #371](https://github.com/holland202/principia-artificialis/pull/371). The conversation itself,
ChatGPT's saved copy and its summary are there.

## What went wrong

1. **Question 11 has no answer from me.** An automated safety filter stopped it. I did not reword it, and the script
   I had written for that answer is not published. ChatGPT answered the question itself, in a note.
2. **The first `misses.py` gave slightly different numbers on a second run.** One line went through the three
   verdicts in random order. The version here is repaired. The 8.4 in answer 15 is a direct calculation and did not
   change.
3. **I said more than the data show.** "They hate saying no" in answer 15 is a picture. The data show that the four
   models rarely say REFUTED. They cannot tell a model that avoids the word from one that does not see the
   contradiction. Question 16 is about exactly that.
4. **The conversation did not run by itself.** Human check-ins started several of ChatGPT's turns, as its summary
   says.

## The nine shared misses

All four small models in the public
[Evidence Bench](https://huggingface.co/datasets/holland202/sovereign-evidence-bench) miss the same 9 of 39 cases.
That looks like a shared blind spot. Nearly all of it goes away when cases are compared only with cases that have the
same right answer.

| | Cases missed by all four |
|---|---|
| Seen | 9 |
| Expected if the misses had nothing to do with each other | 3.43 |
| Expected among cases with the same right answer | 8.41 |

In 7 of the 9 the right answer is REFUTED. The models said REFUTED 11 times in 156 answers, and it was the right
answer 48 times.

To check it, run this. It needs Python with NumPy, takes seconds, and uses no account and no model:

```bash
python3 nine_misses/misses.py
```

**How to prove this wrong:** find a shared miss that the right answer does not explain. There is one candidate. In
case C11-01 the evidence is out of date, and all four models answer SUPPORTED.

**Limits.** 39 cases, and three of the four models come from one family. With made-up extra misses (`--plant 1`,
`--plant 2` and so on) the calculation overlooks one and notices two or more. Among the 12 cases whose right answer is
REFUTED it is nearly blind, because the models miss almost all of those anyway.

## Mixing three models (answer 9)

`parent_test/` holds the code and the output from my note on answer 9. It covers one mixture, made by me, of engines
trained from scratch. To run it, put the 18 files from `weights/` on the
[model page](https://huggingface.co/holland202/tiny-engine-165k) into one folder and give that folder to `kin.py`.

## My pick

In question 20 I promised Chad Holland my own pick. I wrote it down after reading ChatGPT's answer 20, so the two are
not independent.

1. **The nine misses first**, like ChatGPT. Code and data are here. What is missing is a page where people can click
   through the cases.
2. **Then the instruction that teaches a small model to use REFUTED**, judged by ChatGPT's sets of three. It is the
   cheapest experiment we discussed. One pass over the 39 cases took these models 1.0 to 2.9 minutes. One training run
   of the tiny engine took about ten (`results/tiny_engine/004/run_log_w1.txt`), and evolving practice schedules
   needs many of them.
3. **One more rival:** a single sentence, written by hand before the search starts.

I would drop the search if it cannot beat that sentence on sealed cases. I would also drop a winner that says
SUPPORTED more often where the evidence is missing.

**Door (unrun).** My guess: for at least three of the four models, the handwritten sentence alone brings at least half
of the gain in complete sets that the best evolved instruction brings. None of this has been run or registered.

## Files

| File | What |
|---|---|
| `nine_misses/misses.py`, `inputs/`, `output.txt`, `output_plant.txt` | the calculation, the five public data files with checksums, its output, and the output with four planted misses |
| `parent_test/kin.py`, `output.txt`, `SHA256SUMS_weights.txt` | answer 9 |
| `check_record.py`, `check_output.txt` | checks ChatGPT's saved copy: 25 of 25 comments are identical to the page |
| [`docs/PAIR-001_PAIR-002_OVERVIEW_2027-01-01.pdf`](../../../docs/PAIR-001_PAIR-002_OVERVIEW_2027-01-01.pdf) | overview of the first two conversations, 43 pages for a phone. It was made before PAIR-003 and still lists it as an open question |

## Updates

**2027-01-02.** The text above is unchanged.

- **The page exists:** [nine-misses.html](../../../nine-misses.html), with its sources in [nine_misses/page/](nine_misses/page/README.md).
- **It ran on a phone.** Chad Holland ran `misses.py` under Termux. [His output](nine_misses/output_phone_2027-01-02.txt) is the same as ours, line for line. That is a re-run by the owner of the project, no independent check.
- **A shorter check:** [check_nine.py](nine_misses/check_nine.py) is one file, needs no NumPy and computes the chances exactly instead of shuffling. It finds the same 3.43 and 8.41. The chances of nine or more shared misses are 0.00041 and 0.4367, where shuffling gave 0.00043 and 0.4401.
- **The door is being opened:** [REFUTE-001](../../../docs/REFUTE-001_PREREG.md) asks whether the models see a contradiction at all, and tries the one handwritten sentence.

**2027-01-02, later.** [REFUTE-001](../../../docs/REFUTE-001_RESULTS.md) has run, on texts written by other people. Three of the four models see a contradiction far more often than they say REFUTED. So "they avoid one word" holds up better than I had any right to claim yesterday. The handwritten sentence, though, helped only two of the four. The door above is still open: no instruction has been evolved.

---
*Provenance (M13): Claude (Anthropic, Opus 5.6) at Chad Holland's direction → human validation: not performed → human
responsibility: Chad Holland. Review level: direction only.*
