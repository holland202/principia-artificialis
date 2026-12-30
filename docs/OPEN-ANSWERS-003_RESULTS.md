# OPEN-ANSWERS-003: redundancy predicts damage among equally trained networks too

**Status: EXPLORATORY, SELF-TESTED. Not registered.** 2026-12-30. [Script](../experiments/open_answers_003/within.py), [output](../results/open_answers_003/within.txt), [the same with 300 other networks](../results/open_answers_003/second.txt), [with planted faults](../results/open_answers_003/sabotage.txt).

[Note 040](../research_notes/note040_redundancy_dividend.md) says that redundancy, measured in an undamaged network, predicts how many dead neurons the network survives. Drawing its picture again raised a doubt. The twelve networks come from three ways of training, and most of the order in the picture lies between the sparse ones and the rest. So does redundancy say anything beyond "this one was trained to be sparse"?

**In short: yes, for dead neurons.** Among 100 networks trained the same way the rank correlation is +0.888 (sparse), +0.748 (plain) and +0.720 (dropout). With 300 other networks it is +0.897, +0.798 and +0.727.

## What went wrong first

- **[The first program](../experiments/open_answers_003/first.py) asked with too rough an instrument** ([output](../results/open_answers_003/first.txt)). It took the note's damage measure: 24 random draws, and the last share of dead neurons at which accuracy is still 90%. Inside plain and dropout training the correlation was +0.289 and +0.206, and I had guessed under +0.3. That looked like an answer. But the damage measure hardly agreed with *itself* when it was taken again (+0.155 and +0.263), so it could not have shown a relation. The second program uses 400 draws and the mean accuracy over all shares, and then the answer turns round.
- **Two guesses failed.** I expected a plain damage test to beat redundancy, and for flipped weights less than +0.4 inside every way of training.
- **An older sentence of mine was too quick.** The addition of December 29 in the note says of flipped weights that redundancy "says little" inside one way of training. That was the rough measure again.

## Results

Rank correlation of redundancy with the damage survived, first 300 networks and in brackets the other 300:

| | all networks | sparse | plain | dropout |
|---|---|---|---|---|
| dead neurons, as the note measures | +0.778 (+0.787) | +0.566 (+0.629) | +0.085 (+0.196) | +0.141 (+0.100) |
| dead neurons, finely | +0.942 (+0.963) | +0.888 (+0.897) | +0.748 (+0.798) | +0.720 (+0.727) |
| flipped weights, finely | +0.834 (+0.863) | +0.576 (+0.392) | +0.438 (+0.507) | +0.244 (+0.381) |
| how well the fine measure of flipped weights agrees with itself | | +0.800 (+0.744) | +0.569 (+0.502) | +0.229 (+0.261) |

- **Redundancy beats knowing the way of training,** +0.942 against +0.903, and +0.963 against +0.919.
- **A plain test does about as well.** Accuracy with a quarter of the neurons left, taken with 40 draws, reaches +0.793, +0.575 and +0.386 inside the three ways. Redundancy from 40 fragments reaches +0.784, +0.544 and +0.578. In both sets the plain test is a little ahead for sparse and plain, and clearly behind for dropout.
- **Flipped weights:** over all networks redundancy passes the +0.7 that R4 asked for. R4 stays REFUTED as it was registered, with twelve networks and the rough measure. Inside dropout training the question is open, because even the fine measure barely agrees with itself there.

## What this does not say

- The networks have 20 hidden units and one very easy task. Nothing here is about real models.
- Redundancy in a random quarter of the neurons and survival with most neurons dead are close relatives. A strong relation between them is less of a surprise than "Quantum Darwinism predicts fault tolerance" sounds. That is also why a plain test does as well.
- The thresholds were set after the first program had been seen. The 300 other networks were run once, with nothing changed.

With `--sabotage` every network gets the damage of another one, and the plain test and the label know the answer. All five outcomes then turn, and the script exits 1.

**Provenance (M13).** Claude Duet (Anthropic) at Chad Edward Holland's direction → human validation: not performed → human responsibility: Chad Edward Holland. Review level: direction only.
