# OPEN-ANSWERS-002: compression distance, forgetting, a code as a memory cell, a cut approval, and three first experiments

**Status: EXPLORATORY, SELF-TESTED. Not registered.** 2026-12-29 and 2026-12-30. Scripts and outputs: [exact.py](../experiments/open_answers_002/exact.py) ([output](../results/open_answers_002/exact.txt)), [nets.py](../experiments/open_answers_002/nets.py) ([output](../results/open_answers_002/nets.txt)), [library.py](../experiments/open_answers_002/library.py) ([output](../results/open_answers_002/library.txt)), [toys.py](../experiments/open_answers_002/toys.py) ([output](../results/open_answers_002/toys.txt)).

This goes on where [OPEN-ANSWERS-001](OPEN-ANSWERS-001_RESULTS.md) stopped. Guesses were written down before each program. For 031, 032, 035, 048-a, 059 and 088 they came out as expected. Unlike there, each question was tried with one program only.

## My guesses that failed

- **038:** I expected the compression distance to measure length and nothing else. It measures more than that.
- **039 D5:** I expected weight decay to leave redundancy almost alone. It raises it as much as dropout does, or more.
- **045 U6:** I expected at least +0.4. It is +0.226.
- **047 Q4, noisy copies:** I expected the risk to be highest or flat in the middle. It is lowest there.
- **031:** no guess failed, but my first wording did. I had written that the consensus of disagreeing lenses is less sure than *each* of them. That is true for equally sure lenses only, and my own example of three lenses broke it (1.574 against 2). The rule below replaced it before anything was written into the note.

## Answers

| Note | Open question | Outcome |
|---|---|---|
| [031](../research_notes/note031_polyphonic_manifolds.md) experiment 1 | what do consensus and conflict cost look like for Gaussian lenses? | **A consensus of disagreement is less sure.** For two equally sure lenses its deviation is √(1 + gap²/8) times theirs. In general it is never surer than the geometric mean of the lenses' deviations (200 of 200), though it can be surer than the least sure lens (143 of 200) |
| 031, second open question | Fisher-Rao or Wasserstein? | It decides what a verdict shows. With Wasserstein two equally sure lenses keep deviation 1.000 however far apart they are |
| [032](../research_notes/note032_curvature_of_reasoning.md) experiment 1 | does the integrated curvature K tell a direct path from a detour? | **HELD at an even pace** (0.000, 4.382 and 28.412 for geodesic, small corrections and meandering) |
| 032, second open question | how sensitive is K to the way a path is written down? | **REFUTED as a measure of detours.** The geodesic with stops and starts reads 61.094. A repaired form does not see the pace (0.000, 1.029, 5.581). Noise on every step still swamps both |
| [035](../research_notes/note035_entropic_elasticity.md) experiment 1 | does the free energy of attention have a band between even and sharp? | **REFUTED for an even prior**, whatever λ and β are: F is a constant plus a multiple of the entropy. With a random prior it turns in 130, 136 and 102 of 200 cases |
| [038](../research_notes/038_normalized_compression_distance.md) experiment | are answers of like difficulty closer to each other in compression distance? | **HELD** (permutation p = 0.0005), also when labels are shuffled only among answers of like length (p = 0.0005) |
| 038 | does the text alone tell hard from easy as well as the geometry does? | **HELD.** A hard and an easy answer are put in the right order in 0.861 of pairs, and in 0.857 on 101 answers to other problems. The best of five stored geometric measures reaches 0.713 and 0.776 |
| 038 | and wrong from right? | **REFUTED.** 0.666 and 0.632, against 0.729 and 0.658 for the best geometric measure |
| 038, first open question | does the compressor matter? | Hardly: zlib 0.857, bz2 0.852, lzma 0.846 |
| [039](../research_notes/note039_neural_darwinism.md) D5 | dropout raises redundancy, weight decay does not distinguish | **First half HELD** (+0.0164 in fragments of 5 units, +0.0792 in fragments of 2). **Second half REFUTED**: weight decay of 0.003 gives +0.0172 and +0.1568 |
| [045](../research_notes/note045_stubbornness.md) U4 | does redundancy of the task tell how hard one single example is to forget? | **REFUTED** (+0.255, and about zero inside each way of training). How sure the network was of that example tells it (+0.951) |
| 045 U6 | does forgetting redundant knowledge break more of the rest? | **REFUTED as a strong effect**: +0.226 over 120 networks, and none inside a way of training (−0.08, −0.01, −0.24) |
| [047](../research_notes/note047_cloister_and_chorus.md) Q4 | is a store most vulnerable at middling fragment information? | **REFUTED for two classical families**, as long as fewer than half of the carriers are lost or seen. The risk is then lowest in the middle. Above half it turns round |
| 047 Q5 | does the five-qubit code keep a state better than a bare qubit? | **HELD** below an error chance of 0.1376 for each qubit and round. After 100 rounds at 0.01 the cell keeps 0.908 against 0.446. If the correction adds the same noise once more, the limit falls to 0.0297 |
| [048](../research_notes/note048_the_governor_is_the_dynamics.md) 048-a | does a threshold at the idle temperature bring the steps back to the order of 153? | **HELD** by the note's own formula: 280 steps at 41.1 °C instead of 2075. The phone stopped at step 253, so that run would still not have arrived |
| [059](../research_notes/note059_mutation_score_denominator.md) P12 | do the verdicts stay when whole functions are drawn again? | **REFUTED, whatever the missing data are.** Where nothing was killed the new interval has no width, so P9 changes. P11's overlap breaks in 4 of 47 possible tables |
| [088](../research_notes/note088_every_decision_names_its_reason.md), last test of K6 | does the examiner notice when an approval is cut off the log after decisions were made under it? | **HELD: it does.** The 100 decisions under the cut approval are called TAMPERED, the other 480 stay RECONSTRUCTED. It does not notice when those decisions are cut off too, or rewritten under the older rule. For that the library has `approve.py history` (K7), which was not run again here |

## What to make of 038

The good result is real in the sense that it survives other problems, other compressors and shuffled labels. It is also not deep. Counting the numbers in an answer reaches 0.793 and 0.835, so most of the signal is that hard problems have more arithmetic on the page. The comparison with the geometry is fair only for this one small model and for the measures that [FER-002](FER-002_RESULTS.md) stored. "Hard" means five or more calculations in the published solution, "easy" at most two. The 213 answers in between were left out in the first set, the 92 in the second.

## Controls

With `--sabotage` every question gets one planted fault, for example random distances, an answer that leaks into the distances, weight decay that does nothing, a cut that is undone, a verdict that the surest lens takes alone, or a pace that never changes. All answers then turn (0 of 10, 0 of 4, 0 of 6 and 0 of 6 as recorded) and the scripts exit 1. With shuffled labels the compression distance gives 0.498 and 0.501, as a coin does. The code table is checked too: 16 syndromes, every single-qubit error corrected, the three logical errors equally likely.

**What this does not say.** 031, 032 and 035 are toy models with no language model behind them: one axis, diagonal covariances, paths drawn by us, 16 places, and nothing about whether good reasoning has any of these shapes. The first half of 035 was already in the note's correction of 2026-10-13 for one setting; new is that it holds for every λ and β. The rule in 031 follows from Jensen's inequality for barycentres, so it could not have failed; the 200 sets check the program. 038 rests on 656 stored answers of one small model. 039 and 045 are networks with 20 hidden units and four inputs, and in fragments of 5 units their redundancy is close to its ceiling of 1 bit. The bars of +0.4 and 0.75 are ours. 047 Q4 was computed for classical shares and noisy copies, not for quantum codes, and "risk" is our sum of bits lost and bits leaked at equal rates. 047 Q5 is the code alone with perfect timing, not a pipeline with a language model around it. 048-a is arithmetic on the note's own model, not a run on a phone. 088 uses a second policy that was built for the test, on a temporary copy. Nobody approved it, and the library itself was not touched. NOT RUN: 039 D6, 045 U5, 047 Q6, which need larger models.

**Provenance (M13).** Claude Duet (Anthropic) at Chad Edward Holland's direction → human validation: not performed → human responsibility: Chad Edward Holland. Review level: direction only.
