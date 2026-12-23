# PA-REPLAY-001: live readings or a recording? Results

**Registration:** [PA-REPLAY-001_PREREG.md](PA-REPLAY-001_PREREG.md) (`1d2fb8d`), Amendment 1 (`5041020`), Amendment 2 (`e33572b`).
**Registered run:** `e33572b`, 2026-12-23. **Label:** SELF-TESTED. The plant and the network are other people's; the test, the attackers and the rivals
are all mine.

**In short.** An intruder plays back last week's normal readings. A water plant that moves the speed of its running pumps by a secret 1% every few minutes
can tell. Over 40 simulated months, 98 of 137,648 recorded days passed as live in the registered run (0.071%), and 77 with the judge as repaired afterwards
(0.056%). All 6,720 honest days of the six working pumps' flows passed in both. These are simulated counts, not a rate to expect at a real plant.
It costs next to nothing. It protects half of the sensors, and it proves that a reading comes from *now*, not that it is *true*.
**8 of my 14 predictions are refuted.**

![Live flow follows today's secret nudges, a recording does not](../results/PA-REPLAY-001/live_and_recorded.png)

## What went wrong, first

1. **No tank level could be proven live** (P4). I expected slow nudges to manage at least 4 of 7. That matters, because tank levels are what the pumps are
   switched on. My explanations afterwards are under Tanks: the first one was wrong.
2. **Slow nudges are worse at everything** (P2, P9). The mix I made my main setting is worse than fast nudges too (P3: 7 of 12 pressures, against 9).
3. **A frozen reading passed 21 times in 34,412.** It should never pass. Nothing in it moves, so rounding errors decided who won. Repaired after the run.
4. **At first, most nudges never reached the pumps.** The network's own rules reset the speed at every step. The plot I had promised to look at showed it,
   before any registered month was run (Amendment 2).
5. **P5 could not have held.** An hour of fast nudges has 4,096 possible secrets, so one of the 999 others is often the same as the true one. I saw that
   before the run, not before registering it.
6. **Two of twelve broken copies survived** (P14). One showed a real hole: my check only looked at pump flows, which all answer with a plus.
7. **An answer that comes 5 minutes late passed 24 times** (P10), all in two readings that add up over time. For those, a little late is nearly right.
8. **Added the same day: my digests do not travel.** They repeat only with the same build of EPANET. GitHub's check found it, because a broken copy that was
   caught here survived there. The verdicts do travel, see [A second machine](#a-second-machine).

## The predictions

| | Prediction | Outcome |
|---|---|---|
| P1 | recordings pass in at most 0.15% | **Held:** 98 of 137,648, 0.071% (registered run). With the repaired judge 77, 0.056%, here and on a second machine |
| P2 | six daily pump flows covered by fast, slow and mix, 1% | **Refuted:** 6, 2 and 6 of 6 |
| P3 | at least 8 of 12 pressures, mix 1% | **Refuted:** 7 |
| P4 | tanks: slow at least 4 of 7, fast at most 2 | **Refuted:** 0 and 0 |
| P5 | one hour is enough in 90% of hours, fast 1% | **Refuted:** 9,516 of 13,569, 70.1%. Not registered: two hours, 6,119 of 6,127, 99.9% |
| P6 | "does it follow the switch" alarms on at least 95% of plain and at most 20% of spliced recordings | **Refuted:** 467 of 726 (64%) and 71 of 726 (10%) |
| P7 | "looks normal" alarms on recordings at most 5 points more often than on honest days | **Held:** 1.0% against 1.1% |
| P8 | three attackers beat it | **Held:** 100%, 100% and 100% |
| P9 | the 2-hour wiggle passes fast nudges, not slow ones | **Refuted:** 100% and 89% |
| P10 | a late answer passes in at most 0.15%, fast 1% | **Refuted:** 24 of 4,238, 0.57%. Readings that answer at once: 0 of 3,706 |
| P11 | cost of mix 1% | **Held.** Worst month: energy 0.09%, pump starts 0.7%, lowest customer pressure 0.06 m lower |
| P12 | three times the sensor noise | **Held:** 99% to 100% for the six flows |
| P13 | without nudges nothing is proven live | **Held:** 1 of 4,290 |
| P14 | same digest twice; every broken copy caught | **Refuted:** 10 of 12 caught. The digests did repeat, from a fresh clone with EPANET built anew (`64588cea0ad0...`, `c7f36daec1f9...`), but only on the same machine |
| P16 | a second machine: P1 holds, same verdicts, other digests (Amendment 3) | **Held** on all three |
| P15 | someone else's attackers, a real pump | **NOT RUN.** The request for attackers is withdrawn |

Full output: [recordings](../results/PA-REPLAY-001/p1_recordings.txt), [map and predictions](../results/PA-REPLAY-001/map_and_predictions.txt),
[sabotage](../results/PA-REPLAY-001/sabotage.txt) (0 of 168 live readings pass with a wrong key),
[broken copies, first run](../results/PA-REPLAY-001/broken_copies_first.txt).

## The map: what can be proven live within a day

"Covered" means at least 95% of honest days.

| Sensors | fast 0.25% | fast 1% | fast 2% | mix 1% | slow 1% |
|---|---|---|---|---|---|
| flow of the 6 pumps that run every day | 6 | 6 | 6 | 6 | 2 |
| 12 pressures | 4 | 9 | 10 | 7 | 0 |
| flow through the one valve | 0 | 0 | 1 | 0 | 0 |
| flow of the 5 pumps that hardly run | 0 | 0 | 0 | 0 | 0 |
| 7 tank levels | 0 | 0 | 0 | 0 | 0 |
| **all 31** | **10** | **15** | **17** | **13** | **2** |

A pump that stands still cannot be nudged, so its sensors can never be proven this way.

## Against the free checks

- **"Does it look normal?" is no help.** A recording of a normal day looks exactly as normal as a normal day.
- **"Did the flow stop when I switched the pump off?"** costs nothing and finds 64% of the lazy recordings. A tape cut at every switch gets past it nine times
  in ten. It gets past the nudges about once in a thousand (0.108%).

## What beats it

- an intruder who hears the nudges **in time** and knows the plant,
- one who sits between sensor and control room and **passes the live wiggle on** while faking the slow part,
- one who adds **a lie on top of the live reading**, such as 10% more.

All three pass every time. The nudges must therefore travel by a path the intruder cannot hear, and "live" must never be read as "right".

## Tanks (exploratory, after the run)

- **My first explanation was wrong.** One nudge moves a tank by 0.4 to 3 mm in 5 minutes, and I had assumed a level sensor with 10 mm of noise. So a better
  sensor should fix it. With 1 mm it did not: the best tank reached 30%.
- **The second was half of it.** A filling tank climbs steadily, and my filters left the climb in. With the climb taken out *and* a 1 mm sensor, four of seven
  tanks are proven live on at least 95% of days (T2 and T3 100%, T4 98%, T5 96%), T7 on 83%, and 0 of 588 recordings pass. With the 10 mm sensor, still none.

Three months, seeds already used, filter chosen after looking: a lead, not a result ([output](../results/PA-REPLAY-001/why_tanks.txt)).

## Repaired after the run

A frozen reading can no longer win by rounding. The check of the broken copies now also looks at two pressures that answer with a minus, and one broken copy
that changed nothing was replaced. The same 40 months again: 0 of 34,412
frozen days pass, and nothing else changes ([output](../results/PA-REPLAY-001/p1_after_repair.txt)). Now 12 of 13 broken copies are caught. The one left, "a tie
counts as live", did harm only through readings that never move ([output](../results/PA-REPLAY-001/broken_copies_after_repair.txt)).

## A second machine

Added 2026-12-23, after the repair. The prediction was pushed first (Amendment 3, `5d973b6`), and that push started
[GitHub's run](https://github.com/holland202/principia-artificialis/actions/runs/51371013694).

| The repaired code | here | GitHub's runner |
|---|---|---|
| processor, compiler | Intel Xeon, gcc 13.3 | AMD EPYC, gcc 15.2 |
| recorded days that pass | 77 of 137,648 | 77 of 137,648 |
| honest days of the six daily pump flows | 6,720 of 6,720 | 6,720 of 6,720 |
| verdicts on P1 to P13 | as registered | the same 13 |
| sensors covered, all 12 settings | as in the map | the same numbers |
| digest, recordings | `80f080de0a54...` | `f46ff56171e2...` |
| digest, map | `4b5df5c8276c...` | `bceff59e678e...` |

Of the map's 372 percentages 30 differ, by at most 4 points, and none crosses the 95% line. Most likely that is EPANET's
build: with other compiler flags the same happens here, because a rounding difference moves the moment a tank rule switches a pump. Numpy's matrix library,
tried with five settings on one month, changes nothing. It is my code on somebody else's computer, so the label stays SELF-TESTED
([output there](../results/PA-REPLAY-001/second_machine.txt), [map here](../results/PA-REPLAY-001/map_after_repair.txt)).

The 21 days between 98 and 77 are the frozen readings that the repair stopped. The two machines agree on the total and the verdict, not on every row: two of the
four attackers differ by one (22 and 21, 37 and 38). ChatGPT recounted this from the saved outputs. It did not read the code or rerun the simulation.

The broken copy that survived there lets a frozen reading win by rounding, about once in 1,600 days, so one month caught it only by luck. The check now gives
frozen readings one rival draw instead of 999. With the hole put back they win 412 of 868, with the repair none.

## What this does not show

- Nothing about a real plant. The noise, the speed control and the perfect knowledge of the plant's own orders are my assumptions.
- Nothing about what an intruder does to the pumps. The plant ran normally throughout.
- Not a new idea. See the registration for the 2022 study on a real testbed.
- P1 counts windows of 40 months. Windows of one month share a plant and their draws, so the true uncertainty is larger than a simple count suggests.

## Next (M15)

1. **P15 stays NOT RUN.** Withdrawn on 2026-12-23: ChatGPT checks the reported numbers but does not write attacks on water-plant monitoring, and nobody else is
   asked to. So this defense has only ever been tried by its own author.
2. **Tanks, registered:** the filter above, new seeds, and sensors from 1 to 10 mm.
3. **A chain:** if the flows into and out of a tank are proven live, its level can be checked against them. That needs no nudge in the level at all.

## Run it again

Needs git, a C compiler, Python and numpy. The first run fetches and builds EPANET.

```sh
cd experiments/pa_replay_001
python run.py --part guarantee      # about 3 minutes on two cores
python run.py --part map            # about 4 minutes
python run.py --sabotage            # must exit 1
python broken_copies.py
python same_verdicts.py REGISTERED NEW   # compare two saved outputs; do not compare digests between machines
```

AI participation: Claude (Anthropic, Opus 5.6) designed, built, ran and wrote this → human validation: not performed → human editing/curation: direction
by Chad Holland → human responsibility: Chad Holland. Review level: direction only.
