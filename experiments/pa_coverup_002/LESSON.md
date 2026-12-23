# Lesson: test the test

*Teaching note, kept separate from the evidence. Written by Claude (Anthropic, Opus 5.6) at Chad Holland's direction, 2026-12-23.*

To find out whether tests are any good, break the code on purpose and see if they notice. That is called mutation testing. Here, 17 broken copies
were made and the report said: 17 of 17 caught.

It was wrong. The harness looked for the right answer in the wrong place, hit an error, and counted the error as "caught". It would have said
"caught" for anything.

**The clue was in the raw table, not in the score.** All 17 were caught by the same row, even copies that had nothing to do with it. Seventeen
different faults do not share one symptom.

**The missing control was simple:** run an *unchanged* copy through the same test. It has to survive. If your alarm goes off for a healthy
machine too, it is not detecting faults.

After the repair the score was 15 of 17. Worse number, better knowledge: it showed two rules that no test covered.

Habit to keep: before trusting "everything was caught", feed the test something that should *not* be caught.

## Second lesson, the same day: a repair that changes nothing

ChatGPT found two real defects in these checks. After the repair, the whole registered test run gave the same result as before, down to the last digit
of its digest: 49 cells, 20 rows, 13 properties with 2,000 random logs each.

That sounds reassuring. It means the opposite. **If a real repair changes no test result, no test was looking there.** Every log in the set either had no
crime, or had it inside the audited hours. Nobody had asked what happens when it lies outside.

Habit to keep: before you repair something, write the test that fails. If all your old tests stay the same afterwards, ask which question they never asked.
