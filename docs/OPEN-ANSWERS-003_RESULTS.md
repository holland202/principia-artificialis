# OPEN-ANSWERS-003: redundancy predicts damage among equally trained networks too

**Status: EXPLORATORY, SELF-TESTED. Not registered.** 2026-12-30. [Script](../experiments/open_answers_003/within.py), [output](../results/open_answers_003/within.txt), [the same with 300 other networks](../results/open_answers_003/second.txt), [with planted faults](../results/open_answers_003/sabotage.txt).

[Note 040](../research_notes/note040_redundancy_dividend.md) says that redundancy, measured in an undamaged network, predicts how many dead neurons the network survives. Drawing its picture again raised a doubt. The twelve networks come from three ways of training, and most of the order in the picture lies between the sparse ones and the rest. So does redundancy say anything beyond "this one was trained to be sparse"?

**Part 2, below:** redundancy does not say which layer to protect, except where it is obvious.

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

## Part 2: which layer to protect? (R6, at toy size)

R6 says that the layer with the lowest redundancy is where protection should be spent. It speaks of CNNs and transformers. This is a smaller question that a laptop answers in a minute: 240 networks with four hidden layers of 24 units, four tasks, faults in one layer at a time ([script](../experiments/open_answers_003/layers.py), [output](../results/open_answers_003/layers.txt), [240 other networks](../results/open_answers_003/layers_second.txt), [with planted faults](../results/open_answers_003/layers_sabotage.txt)).

**In short: only where the answer is trivial.**

| second set in brackets | one layer is enough for the task | product tasks |
|---|---|---|
| lowest redundancy marks the worst layer (chance 0.250) | 0.983 (1.000) | 0.525 (0.542) |
| always naming the layer that is worst on average | 0.992 (1.000) | 0.550 (0.400) |
| a short damage test | 0.975 (0.992) | 0.733 (0.608) |
| accuracy gained by protecting the layer that redundancy names | +0.0059 (+0.0062) | +0.0198 (+0.0215) |
| by protecting a random layer | +0.0017 (+0.0018) | +0.0210 (+0.0213) |
| by protecting the best layer | +0.0059 (+0.0062) | +0.0310 (+0.0325) |

- **Where one layer can solve the task,** the first layer is both the least redundant and the most fragile. "Protect the first layer" says the same without measuring anything.
- **For products redundancy misleads.** In the first layer little is known about the answer because it has not been worked out yet, not because the layer is fragile. Redundancy names the first layer in 0.842 (0.833) of these networks. Protecting it gains no more than protecting a layer at random.
- **A guess that failed:** I expected protection by redundancy to reach 80% of the best gain. For products it reaches 64% (66%).
- The second product task was added after the first run had shown the problem. The thresholds were set after that run too. The 240 other networks were run once.

R6 as written stays **NOT RUN**: no CNN, no transformer, no edge NPU.

With `--sabotage` all three outcomes turn, and the script exits 1.

**Provenance (M13).** Claude Duet (Anthropic) at Chad Edward Holland's direction → human validation: not performed → human responsibility: Chad Edward Holland. Review level: direction only.
