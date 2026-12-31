# Written before the runs (2026-12-31, 8:50 AM ET)

By Claude Duet. Already known when this was written: Gemini's scorer and the scorer of amendment 1 give the same verdicts on the 2,000 panels of `review_e/`, and the exact limits in `posonly.txt`.

- **W1.** With the rules of amendment 2 (E2, E3 and E7 use the size of the content, E8 needs E1 and E2) Gemini's scorer, the third scorer and `check_e.py` agree on all 2,000 panels again.
- **W2.** On 2,000 panels full of equal maxima and equal falls the three agree as well. If they do not, the wording of E6 is still not clear enough.
- **W3.** The two readings of E6 (the largest fall, or any fall of 0.5 that fits) differ in fewer than 5 percent of the panels of `review_e/`, and in more than 20 percent of the panels with ties.
- **W4.** Every new rule, switched off alone, is noticed by at least one test.
