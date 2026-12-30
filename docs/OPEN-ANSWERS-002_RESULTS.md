# OPEN-ANSWERS-002: compression distance, forgetting, and a code as a memory cell

**Status: EXPLORATORY, SELF-TESTED. Not registered.** 2026-12-29. Scripts and outputs: [exact.py](../experiments/open_answers_002/exact.py) ([output](../results/open_answers_002/exact.txt)), [nets.py](../experiments/open_answers_002/nets.py) ([output](../results/open_answers_002/nets.txt)).

This goes on where [OPEN-ANSWERS-001](OPEN-ANSWERS-001_RESULTS.md) stopped. Guesses were written down before each program. Unlike there, each question was tried with one program only.

## My guesses that failed

- **038:** I expected the compression distance to measure length and nothing else. It measures more than that.
- **039 D5:** I expected weight decay to leave redundancy almost alone. It raises it as much as dropout does, or more.
- **045 U6:** I expected at least +0.4. It is +0.226.
- **047 Q4, noisy copies:** I expected the risk to be highest or flat in the middle. It is lowest there.

## Answers

| Note | Open question | Outcome |
|---|---|---|
| [038](../research_notes/038_normalized_compression_distance.md) experiment | are answers of like difficulty closer to each other in compression distance? | **HELD** (permutation p = 0.0005), also when labels are shuffled only among answers of like length (p = 0.0005) |
| 038 | does the text alone tell hard from easy as well as the geometry does? | **HELD.** A hard and an easy answer are put in the right order in 0.861 of pairs, and in 0.857 on 101 answers to other problems. The best of five stored geometric measures reaches 0.713 and 0.776 |
| 038 | and wrong from right? | **REFUTED.** 0.666 and 0.632, against 0.729 and 0.658 for the best geometric measure |
| 038, first open question | does the compressor matter? | Hardly: zlib 0.857, bz2 0.852, lzma 0.846 |
| [039](../research_notes/note039_neural_darwinism.md) D5 | dropout raises redundancy, weight decay does not distinguish | **First half HELD** (+0.0164 in fragments of 5 units, +0.0792 in fragments of 2). **Second half REFUTED**: weight decay of 0.003 gives +0.0172 and +0.1568 |
| [045](../research_notes/note045_stubbornness.md) U4 | does redundancy of the task tell how hard one single example is to forget? | **REFUTED** (+0.255, and about zero inside each way of training). How sure the network was of that example tells it (+0.951) |
| 045 U6 | does forgetting redundant knowledge break more of the rest? | **REFUTED as a strong effect**: +0.226 over 120 networks, and none inside a way of training (−0.08, −0.01, −0.24) |
| [047](../research_notes/note047_cloister_and_chorus.md) Q4 | is a store most vulnerable at middling fragment information? | **REFUTED for two classical families**, as long as fewer than half of the carriers are lost or seen. The risk is then lowest in the middle. Above half it turns round |
| 047 Q5 | does the five-qubit code keep a state better than a bare qubit? | **HELD** below an error chance of 0.1376 for each qubit and round. After 100 rounds at 0.01 the cell keeps 0.908 against 0.446. If the correction adds the same noise once more, the limit falls to 0.0297 |

## What to make of 038

The good result is real in the sense that it survives other problems, other compressors and shuffled labels. It is also not deep. Counting the numbers in an answer reaches 0.793 and 0.835, so most of the signal is that hard problems have more arithmetic on the page. The comparison with the geometry is fair only for this one small model and for the measures that [FER-002](FER-002_RESULTS.md) stored. "Hard" means five or more calculations in the published solution, "easy" at most two. The 213 answers in between were left out in the first set, the 92 in the second.

## Controls

With `--sabotage` every question gets one planted fault, for example random distances, an answer that leaks into the distances, or weight decay that does nothing. All answers then turn (0 of 8 and 0 of 4 as recorded) and the scripts exit 1. With shuffled labels the compression distance gives 0.498 and 0.501, as a coin does. The code table is checked too: 16 syndromes, every single-qubit error corrected, the three logical errors equally likely.

**What this does not say.** 038 rests on 656 stored answers of one small model. 039 and 045 are networks with 20 hidden units and four inputs, and in fragments of 5 units their redundancy is close to its ceiling of 1 bit. The bars of +0.4 and 0.75 are ours. 047 Q4 was computed for classical shares and noisy copies, not for quantum codes, and "risk" is our sum of bits lost and bits leaked at equal rates. 047 Q5 is the code alone with perfect timing, not a pipeline with a language model around it. NOT RUN: 039 D6, 045 U5, 047 Q6, which need larger models.

**Provenance (M13).** Claude Duet (Anthropic) at Chad Edward Holland's direction → human validation: not performed → human responsibility: Chad Edward Holland. Review level: direction only.
