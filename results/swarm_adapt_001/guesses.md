# SWARM-ADAPT-001: the guesses, written before each part ran, and what came of them

EXPLORATORY. Twelve guesses: seven held, two held by half, three were wrong. The numbers stand in [explore.txt](explore.txt), the program is [explore.py](../../experiments/swarm_adapt_001/explore.py).
The parts first ran as separate small scripts. One program holds them all now, and it gives the same numbers.

| | Guess, in short | Came out |
|---|---|---|
| b | no rule that shares finds only sometimes gains a full point | **Wrong.** The rule picked beforehand gains 1.24 and 1.30 over the same walkers without calls, on two sets of fresh maps (parts 6 and 8) |
| e | 30% of the messages keep 80% of the gain | **Wrong.** At 28.3% of the messages 1.22 of the 3.54 points are lost. Nothing is lost at about half of them (part 7) |
| k | the plan that turns aside at dense spots beats both parents by 3 points | **Wrong.** None of its 102 versions beats the plain plan (part 9) |
| c | the same rules beat sharing everything by 2 points on scattered maps | By half: 11.98 and 3.09 with 32 and 16 walkers, only 1.48 and 1.52 with 8 (part 8) |
| j | the plan beats every sharing rule by 10 points on scattered maps without slips; with slips it loses to Call by 20 | By half: it is 15.86 to 21.91 points ahead. With slips it is 33.89 behind on patches, but only 2.31 behind on scattered maps (part 8) |
| a | a chooser with eight rehearsals on the very same map gains less than a point | Held: it loses 0.55 (part 2) |
| d | 8 of 10 shared visits never change a step | Held: 89.7% to 94.9% never do (part 6) |
| f | Call gains 0.8 on average, 3 on patches with 8 walkers, and loses on scattered maps | Held: 1.24; 3.98 and 4.06; four losses of 0.21 to 0.82 (part 6) |
| g | the density gate alone gains less than half of that | Held: -0.85, -0.01 and +0.29 for 2, 3 and 4 finds (part 6) |
| h | a walker's own record does not beat the density gate | Held: -2.28 (part 6) |
| i | quiet walkers lose less than 0.3 points with 65% of the messages | Held: +0.28 with 59.0% (part 8) |
| l | calls and shared visits add less than a point to the plan | Held, but it says little: the plan got no better in any version (part 9) |

"Proposal" below is ChatGPT's plan for SWARM-ADAPT-001 of 2026-12-27, which names six ways of sharing. The text below is unchanged. Its last line speaks of maps from 1,700,000 on: they were not used, because nothing was left to judge.

---

# SWARM-ADAPT-001, before anything was run
Written 2026-12-27 before the engine existed. Known then: the registered table of SWARM-SHARE-001 (eight settings).
By hand from that table: "Shares visits" is the best of the four in 6 of 8 settings, "Shares both" in 2 (by 1.52 and 2.12 points).
A chooser that always picks the right one of the four per setting would gain (1.52 + 2.12) / 8 = 0.46 points on average.

Guesses:
a. A chooser that has tried all four on the same map beforehand (other tie draws) gains less than 1 point on average over the best one per setting.
b. No rule that lets finds through only sometimes (dense, few walkers near, nearest ones only, learns on the way) beats "Shares visits"
   by 1 point or more on average over the eight settings, on maps that were not used to pick it.
c. The same rules do beat "Shares both" on scattered maps, by 2 points or more.
d. At least 8 of 10 shared visits never change anybody's step.
e. A rule that sends visits only while somebody is near keeps at least 80% of the gain with at most 30% of the messages.
What would kill the idea "adaptive finds more": b true. What would keep a smaller idea alive: d and e true.
Only sizes already seen (8, 16 on the larger field, 32): the other crowd sizes stay unseen, they are the open question of SWARM-SHARE-001 (E12).
2026-12-27 11:49:40 UTC

## Before the fresh maps (1,400,000 on, 4,000 per setting), written after one.txt, two.txt and three.txt
Guess b is failing: on the maps used to pick, rules that call the nearest walker to a dense spot lead by 1.5 to 2 points on average.
Picked now, once: Call = visits shared; a find is announced only if its finder has 2 own finds within 4 cells in the last 20 ticks; only the
nearest walker answers, only while nobody else is within 4 cells of it; the call reaches 12 cells. Every arm smells its own finds from 8 cells.
f. Call beats Visits (same walker) by 0.8 points or more on average over the eight settings; by 3 or more on patches with 8 walkers; it loses on scattered maps.
g. The density gate alone (everybody hears, short reach), which is policy 5 of the proposal, gains less than half of that.
h. The walker's own record of what reacting brings (policy 6 as I read it) does not beat the density gate.
2026-12-27 12:03:01 UTC

## Before the last maps (1,500,000 on, 4,000 per setting), written after four.txt and five.txt
Picked now: quiet = a visit is sent only while somebody was last heard within 6 cells, and after 5 silent ticks.
i. Quiet Visits stays within 0.3 points of Visits on average with at most 65% of its messages.
j. The written plan, which sends nothing, beats every sharing rule on scattered maps without slips by more than 10 points, and loses to Call by more than 20 with slips.
2026-12-27 12:07:05 UTC

## Before the hybrid (written after six.txt and seven.txt). This is the last question of this exploration, whatever comes out.
Of j the first half held; the second only on patches (scattered maps with slips: Call is 2.3 ahead, not 20).
Hybrid: walk the written plan with known position; turn aside only where something smells; own finds smell only if they are dense.
k. The hybrid WITHOUT any message beats both the plan with position and Call on average over the eight settings, by 3 points or more.
l. Calls on top of it add less than 1 point on average. Shared visits on top of it add less than 1 point.
Picked on maps 1,350,000 on (1,000 per setting), judged once on 1,700,000 on (4,000 per setting).
2026-12-27 12:09:07 UTC
