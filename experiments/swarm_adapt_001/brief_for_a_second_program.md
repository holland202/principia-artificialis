# A second program for the rule Call: the page of text its author gets

Written on 2026-12-27 for an AI that has seen neither our program nor any result. The text between the lines is all it gets.

---

Another AI wrote a small simulation. We want a second program for the same rule, written by somebody who has seen neither the first program nor its results. Please do not open GitHub for this. Everything you need is on this page.

**Part 1, before any code: a guess**

A field of 40 x 40 cells wraps around at the edges. 80 targets are hidden in it. 8 walkers start in the middle and take 160 steps each. A walker takes a target by stepping on it. All walkers always know which cells the others have visited. Group A never says anything about finds. Group B uses the calling rule of part 2: a walker in a rich spot calls the one walker nearest to it. How much better or worse does B do than A, in percentage points of the 80 targets?

- a) the targets are scattered at random
- b) the targets lie in four clumps of 20, each inside a square of 7 x 7 cells

One number and one sentence for each.

**Part 2: the program**

One Python 3 file, standard library only, with this function:

`def search(n, walkers, targets, lots, slips=None):` returns `(taken, calls)`

- The field has n x n cells and wraps around in both directions. The number of a cell is x * n + y.
- `targets` is a set of cell numbers.
- `lots[t - 1][a]` is a number u with 0 <= u < 1 for walker a at tick t. Ticks run from 1 to len(lots).
- `slips` is None, or `slips[t - 1][a]` is 0, 1, 2 or 3.
- Directions: 0 is x + 1, 1 is x - 1, 2 is y + 1, 3 is y - 1.
- Distance is |dx| + |dy|, each taken the short way around.

*Start, tick 0.* All walkers stand on the cell x = n // 2, y = n // 2. It counts as visited by everybody at tick 0. If a target lies there, it is taken at tick 0, and this find belongs to every walker.

*Every tick t, step 1.* All walkers decide at the same moment, from what was true after tick t - 1. For walker a:

1. Options: the directions whose cell this walker has not visited in the last 20 ticks (t - its last visit > 20). None left: all four.
2. Of these, keep the ones whose cell nobody has visited in the last 20 ticks. None left: keep the options from 1.
3. The smell of a direction is the sum of max(0, R + 1 - distance from that direction's cell to the find) over all finds that are at most 20 ticks old (t - tick of the find <= 20). R is 8 for this walker's own finds and for a find that belongs to everybody. R is 12 for somebody else's find if its finder called this walker for it and no other walker is within distance 4 of this walker right now. Every other find does not smell.
4. If the strongest smell among the options is above 0, keep only the options with that smell and take `options[int(u * len(options))]`. Otherwise, if there is more than one option and the direction this walker chose last is among them, take that one if u < 0.9, else `options[int((u - 0.9) / (1 - 0.9) * len(options))]`. Otherwise `options[int(u * len(options))]`.
5. Options always stand in the order 0, 1, 2, 3. "Chose last" means the direction chosen, not where a slip led. Before the first tick there is none.
6. The step really goes in direction `(chosen + slips[t - 1][a]) % 4`.

*Step 2.* All walkers move at once. Their new cells count as visited at tick t.

*Step 3.* In the order of their numbers, each walker takes the target under it, if it is still there. That is a find of this walker at tick t. If this walker now has at least 2 finds within distance 4 of this one that are at most 20 ticks old (this one counts, its own count, finds that belong to everybody count), it calls exactly one other walker: the one that stands nearest to the find after this tick's moves. If several are equally near, the one with the lowest number.

Return the number of targets taken, the one at the start included, and the number of calls.

**What to send back, in this order**

1. Your exact version.
2. Your guess from part 1.
3. Every sentence above that can be read in two ways, and the reading you took.
4. The whole program in one block.
5. What you ran and what came out. If you ran nothing: NOT RUN.

Please do not ask for our program and do not look for it. A difference between the two programs is what we hope to learn from.

---
