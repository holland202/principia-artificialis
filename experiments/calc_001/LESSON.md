# Lesson: what a placebo is for

**The question.** We added a calculator to a small model, and it got better. Was it the calculator?

**Why that is not obvious.** The calculator changes two things at once. It knows something (which sums are wrong), and it does something (it throws
tries away). Maybe throwing tries away helps by itself.

**The trick.** Build a fake that does the same thing but knows nothing. Our fake threw away just as many tries, picked blindly.

| | Right answers |
|---|---|
| Vote | 26.8% |
| Vote, fake calculator | 26.4% |
| Vote, real calculator | 29.2% |

The fake did not help. So the gain comes from what the calculator knows.

**Use it anywhere.** Before you say "this part made the system better", ask what the same system does with that part replaced by a dummy: a memory
that returns random notes, a critic that objects at random, a search that finds random pages.

**Try it.** `python experiments/calc_001/score.py --sabotage` swaps the real calculator for the blind one. Watch the gain disappear.
