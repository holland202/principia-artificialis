# REFUTE-001, addendum 1: half of the outside sets are not clear-cut

**Written 2027-01-02, while the registered run was going and before any answer on the registered texts was opened.** The registration ([REFUTE-001_PREREG.md](REFUTE-001_PREREG.md), `3d50ff1`) stays as it is. Its counts and VitaminC's labels decide P1 to P6.

## What was found

Claude read all 210 texts that the registration's commit had picked. In this reading only **30 of the 60 sets** have one text that plainly supports the claim, one that plainly contradicts it, and one that is silent.

| Not clear, because | Sets |
|---|---|
| the contradicting text leaves the claim open | 23 |
| the contradicting text supports the claim | 4 |
| the supporting text leaves it open | 2 |
| the silent text is not silent | 1 |

Of the 30 open texts, 24 are clearly open. The other 6 lean to yes or no.

The registration had expected "a few" such cases, judging by the practice sets. That was too optimistic. So even a perfect reader would say REFUTED on little more than half of the contradicting texts, and P1, P2 and the full sets have to be read with that in mind. It lowers the ceiling for every arm alike.

## What is added

The same counts once more on the 30 clear sets and the 24 clear open texts: [clean.py](../experiments/refute_001/clean.py), which also holds the list of sets and the reasons. This is a second look beside the verdict, never a replacement for it.

| ID | Prediction | Claude's chance |
|---|---|---|
| S1 | **Clearer texts are seen better.** As it is, at least 3 of the 4 models see the contradiction in at least 20 of the 30 clear sets | 60% |

**Limits.** One AI did the reading, the same one that designed the test. It knew neither the answers nor the chances, but it knew the question. A person who sorts the same 60 sets would be worth more.

*Provenance: Claude (Anthropic, Opus 5.6) at Chad Holland's direction → human validation: not performed → human responsibility: Chad Holland. Review level: direction only.*
