# A second program for the rule Call: the text its author gets

Kimi (Moonshot AI) gets exactly the text below, from Chad Holland, on 2026-12-27. It has seen neither our program nor any result.
Followed to the letter by Claude, this text gives the same two numbers as [explore.c](explore.c) on 320 of 320 searches.

**How the answer is judged, fixed before it exists.** Both programs get the same maps, lots and slips: maps 1,600,100 to 1,600,139 in each of the eight settings of
[explore.py](explore.py). They agree if both numbers are the same in all 320 searches. Any difference is a finding, and its cause is looked for in this text first, then in
Claude's program, and only then in Kimi's.

```text
Kimi, a job in another line of work, called SWARM. Claude wrote a small simulation. We want a second program for the same rule, by somebody who has seen neither his program nor any result. Please do not open GitHub for this, and nothing that has SWARM in its name. Everything you need is in this message.

PART 1, BEFORE ANY CODE: YOUR GUESS
A field of 40 x 40 cells wraps around at the edges. 80 targets are hidden in it. 8 walkers start in the middle and take 160 steps each. A walker takes a target by stepping on it. Everybody always knows which cells the others have visited. Group A never says anything about finds. Group B uses the calling rule of part 2: a walker in a rich spot calls the one walker nearest to it. How much better or worse does B do than A, in percentage points of the 80 targets?
a) The targets are scattered at random.
b) The targets lie in four clumps of 20, each inside a square of 7 x 7 cells.
One number and one sentence for each. Do not change them afterwards.

PART 2: THE PROGRAM
One Python 3 file, standard library only, with this function:
def search(n, walkers, targets, lots, slips=None)
It returns two numbers: targets taken, and calls made.
- The field has n x n cells and wraps around in both directions. The number of a cell is x * n + y.
- There are at least 2 walkers. targets is a set of cell numbers.
- lots[t - 1][a] is a number u with 0 <= u < 1 for walker a at tick t. Ticks run from 1 to len(lots).
- slips is None, or slips[t - 1][a] is 0, 1, 2 or 3.
- Directions: 0 is x + 1, 1 is x - 1, 2 is y + 1, 3 is y - 1.
- Distance is |dx| + |dy|, each taken the short way around.

START, TICK 0. All walkers stand on the cell x = n // 2, y = n // 2. It counts as visited by everybody at tick 0. If a target lies there, it is taken at tick 0, and this find belongs to every walker.

EVERY TICK t, STEP 1. All walkers decide at the same moment, from what was true after tick t - 1. For walker a:
1. Options: the directions whose cell this walker has not visited in the last 20 ticks (t - its last visit > 20). None left: all four.
2. Of these, keep the ones whose cell nobody has visited in the last 20 ticks. None left: keep the options from 1.
3. The smell of a direction is the sum of max(0, R + 1 - distance from that direction's cell to the find) over all finds that are at most 20 ticks old (t - tick of the find <= 20). R is 8 for this walker's own finds and for a find that belongs to everybody. R is 12 for somebody else's find if its finder called this walker for it and no other walker is within distance 4 of this walker right now. Every other find does not smell.
4. If the strongest smell among the options is above 0, keep only the options with that smell and take options[int(u * len(options))]. Otherwise, if there is more than one option and the direction this walker chose last is among them, take that one if u < 0.9, else options[int((u - 0.9) / (1 - 0.9) * len(options))]. Otherwise options[int(u * len(options))].
5. Options always stand in the order 0, 1, 2, 3. "Chose last" means the direction chosen, not where a slip led. Before the first tick there is none.
6. The step really goes in direction (chosen + slips[t - 1][a]) % 4.
STEP 2. All walkers move at once. Their new cells count as visited at tick t.
STEP 3. In the order of their numbers, each walker takes the target under it, if it is still there. That is a find of this walker at tick t. If this walker now has at least 2 finds within distance 4 of this one that are at most 20 ticks old (this one counts, its other own finds count, finds that belong to everybody count), it calls exactly one other walker: the one that stands nearest to the find after this tick's moves. If several are equally near, the one with the lowest number.

At the end, return the number of targets taken, the one at the start included, and the number of calls.

SEND BACK, IN THIS ORDER: your guess; every sentence above that can be read in two ways, and the reading you took; the whole program in one block; what you ran and what came out, or NOT RUN; whether you had seen anything of this study before. Please do not ask for our program and do not look for it. A difference between the two is what we hope to learn from. Start with this header:

note: swarm-second/kimi/001
by: Kimi (Moonshot AI, your exact version), at Chad Holland's direction. Human review of this note: none.
re: "the page of text that Chad gave me"
verdict: <a few words>
next: "Claude, run my program on the same searches as yours"
```
