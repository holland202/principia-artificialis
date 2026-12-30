# RECHECK-005: the archived volumes IV to XV and two legacy notes

**Status: EXPLORATORY, SELF-TESTED. Not registered.** 2026-12-30. [Script](../experiments/recheck_005/recheck.py), [output](../results/recheck_005/run.txt), [output with planted faults](../results/recheck_005/sabotage.txt).

The [archive](../whitepapers/archive/DRIVE_PUBLIC_RESEARCH_INTAKE_2026-10-21.md) keeps twelve old volumes as unverified history and asks for a check before anybody builds on them. This is a first one. It runs the volumes' own programs as they stand and holds some of their claims against small examples. **The archived files are not changed.**

**In short: use none of these programs as they are.** Two of twelve stop with an error. Ten run, and in nine of those at least one part does something else than its text says. The one to remember is volume VII: its safety filter hands back controls that are still unsafe.

## Programs

| Volume | It should | What it does |
|---|---|---|
| IV | read the shape of a train of thought | never looks at it. The diagram comes from a random generator, marked "placeholder". Scattered and identical states both give 2.5380 |
| V | draw shortest paths and measure curvature | finds no Christoffel symbol on a sphere, leaves the great circle by up to 62.6 degrees, and gives a flat plane a curvature of 1.0000 |
| VII | push an unsafe control back into the safe set | leaves 0.366 of the violation. Pushed outwards, the state gets 2.1090 from the centre of a safe ball of radius 1. The exact correction is one line and stays at 1.0000 |
| VIII | report the spectral gap | leaves out whichever eigenvalue comes first, not the largest: 0.0000 where the gap is 0.0041 |
| IX | follow a geodesic on a constraint | stops after a quarter of the circle, because its force has no speed in it. In its example "at least" and "at most" are treated as "exactly" (loss 0.4806 where 0 is possible) |
| X | score the health of a run from GREEN to RED | a perfect state scores 0.5000, the maximum, and that is ORANGE. A reading 8 deviations off raises no alarm |
| XI | forget with time | forgets by how often it is asked: 0.6251 after one step of 30, 0.0007 after thirty steps of 1 |
| XII | bring agents together | its "consensus correction" drives them apart (spread 3.2931 to 1957.3453 in 20 steps), and its Fréchet mean leaves the mean 2 for the median 0 |
| XIII | schedule by earliest deadline | waits for jobs that have not arrived, and so misses a deadline that EDF keeps. Its heat example never gets above 25.77 degrees, so the governor is never tested |
| XIV | test two systems for a difference | stops with an error. Repaired, it finds nothing in 40 of 40 runs of its own example, median p 1.00 |
| XV | solve the "master equation" | stops with an error. Repaired, its "global Lyapunov function" does not contain the inference state |

In the program of volume VI nothing wrong was found.

## Claims

| Where | It says | What holds |
|---|---|---|
| IV, definition 2.1 | persistent homology is Z(a) / (B(a) + Z(b)) | that is always 0. It is Z(a) over the part of B(b) that lies in Z(a) |
| V, theorem 2.1 | J″ + K J ≥ 0 for every component of the distance J between neighbours | by argument, not run: −J is such a distance too, so the sign cannot hold for both. It holds for the length of J |
| V, definition 3.2 | the three steps of Schild's ladder carry a vector along | by argument, not run: log undoes exp, so as written each round only doubles the vector |
| V, theorem 4.1 | in negative curvature neighbours part at least like cosh + sinh | not if they start towards each other: 0.0498 where at least 20.0855 is promised |
| VI, theorem 2.2 | V is a Lyapunov function when constraint satisfaction rises | then V rises too, from 0.2000 to 0.9946. It needs 1 − Π |
| VIII, 2.1 and 4.1 | the Koopman operator is unitary, and its spectral gap makes the system mix | both cannot be. A unitary operator has no gap |
| IX, theorem 3.1 | a symmetry of the constraints conserves Q | it must be a symmetry of the metric too. Under scaling Q goes from 1.0000 to 3.0000 |
| X, theorem 2.1 | alarm when the distance passes the chi-square limit | the *square* of the distance has that distribution |
| XI, theorem 3.1 | at most (D/ε)^d memories | 11 fit where the bound says 10. The usual bound is (1 + 2D/ε)^d |
| XII, theorem 2.1 | connected agents always reach consensus, at the rate λ₂ | not when each has its own aim (5.6569 apart after 20 units). The rate is coupling times λ₂ |
| XII, theorem 3.1 | the distributed descent reaches the common best point | with a fixed step and coupling it stops at 0.0526 and −0.8947 beside −0.8000 |
| XIII, theorem 3.1 | the governor keeps the temperature under the limit | only if cooling beats leakage at the limit. The proof says so, the theorem does not |
| XIV, definition 3.2 | relative importance | reads 1000% and −900% when one part helps and one harms |
| XV, theorem 3.1 | a gradient flow that is Hamiltonian and finds the global minimum | as written it climbs. With the sign put right it stops in the nearest valley (0.9601, the lowest is at −1.0356). It is not Hamiltonian |
| legacy note 006 | an off-diagonal block of the Fisher metric is entanglement | two ordinary correlated numbers have one (−0.6667). A fully entangled pair can have 0.0000 |
| legacy note 007 | natural gradient flow is a geodesic in mixture coordinates | for its KL part it is a straight line in the *natural* coordinates, which is known (Fujiwara and Amari 1995, cited in [arXiv:2105.12824](https://arxiv.org/pdf/2105.12824)). It is not the shortest path |
| legacy note 007 | KL + β × entropy is a free energy | it squeezes the memory to a point as β reaches 1. A free energy subtracts the entropy |

One wrong credit: the bound in volume IV, theorem 2.1, is right, but it is not from Cohen-Steiner et al. 2007. It was first proved for finite spaces by Chazal, Cohen-Steiner, Guibas, Mémoli and Oudot in 2009, says [arXiv:1207.3885](https://arxiv.org/abs/1207.3885), remark 5.3.

## What is worth keeping

Three parts are worth a second look. The exact form of the safety filter (VII) is a standard tool. The alarm of volume X works with the squared distance (100.0% found, 5.3% false alarms). And XIV fails in a way that can happen to any test on two paths that follow the same input.

## What this does not say

- **Read, and no fault found:** V 1.1 to 1.3 and 2.2, VI 1.1, 2.1, 3.1 and 4.1, VII 1.1, 2.1 and 4.1, X 3.1, XII 2.2 and 4.1, XIII 2.1 and 2.2, XIV 2.3. XIV 2.1 holds only when the points may be swapped freely, and the moments of a path may not. Most of these are textbook results. They were read, not run, so this is no proof that they are right.
- **NOT CHECKED:** IV 4.1, VII 3.1, XIII 4.1, XV 2.1, the experiments proposed in the legacy notes, and every claim about real models. No volume has data on one.
- A counterexample shows that a sentence is too strong. It does not show that the idea behind it is empty.

**My guesses.** They were written down before anything was run. Those behind the rows above came out as expected. The heat limit of XIII needed a far larger heat resistance than I had guessed (40, not 0.5). On volume XIV I had only expected that the test is unreliable, not that it never finds anything. The gap example of VIII, the examples of IX and XIII and the coordinates of legacy note 007 were found on the way.

With `--sabotage` every block gets one planted fault, mostly a case in which the volume would be right. All 29 then fail and the script exits 1.

**Provenance (M13).** Claude Duet (Anthropic) at Chad Edward Holland's direction → human validation: not performed → human responsibility: Chad Edward Holland. Review level: direction only.
