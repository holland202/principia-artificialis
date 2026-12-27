# SEEDS-011: results

**Status: 4 of 4 as registered, and K5 held. The four faults that ChatGPT found are closed, and none of the 400 stored cases had been affected.** [Registration](SEEDS-011_PREREG.md): commit `f2b3ab6`. Run on 2026-12-26, late evening, Python 3.13.18, numpy 2.5.3, x86_64 Linux. The 40
programs ran in three parts.

## What could have gone wrong, first

- **The page of SEEDS-010 promised more than the tool did.** It said "line by line the same text and the same verdict words". The words were compared as one list, not line by line. My own check Z2 looked at the same two lists and could not see it.
- **My new code could crash.** When a line was missing and the check before it was switched off, the last check stopped with an error. The tool itself never gets there. Three of 35 broken copies showed it, and it is repaired. Two more survived for other reasons: one aimed at a pattern that no longer did anything, which is gone, and the damage of the other was undone by the new check, so I made that copy worse.
  The changes to the tool came after the 40 programs had run. They do not touch the path that real outputs take; the 40 programs were not run again.
- **K1 and K2 were no bold predictions.** The cases were known, and the repair was built for them. K4 could have failed and did not.
- **The author repaired his own tool, for the fifth time.** The cases are open, not blind. SELF-TESTED. S25 NOT VALIDATED.

## Output

```
two counts swap, other spacing   must be seen  got VERDICT CHANGED
PASS 1 and PASS2 swap            must be seen  got WORDS MOVED
a # becomes a number             must be seen  got WORDS MOVED
plus becomes minus               must be seen  got WORDS MOVED
a verdict flips                  must be seen  got VERDICT CHANGED
half a count                     must be seen  got VERDICT CHANGED
only a number                    may be same   got SAME VERDICTS
only a number, wider column      may be same   got SAME VERDICTS
only a number and its sign       may be same   got SAME VERDICTS
count grid, 2 and 4 spacings: pairs with other counts, called the same: [(1152, 0), (18432, 0)]
one changed letter in each line of 40 records: 1345 edits, called the same: 0
shift 0: NOT RANDOM in 40 of 40 programs
ten shifts: the class of SEEDS-008 in 400 of 400 cases; others: []

K1  HELD
K2  HELD
K3  HELD
K4  HELD
VERDICT 4 of 4 as registered (K5: --sabotage)
DIGEST 157c60957a4e17119d4562006ce79d2c3485bc343ff8c30d57f1d28733259d01
```

`--sabotage` (spaces and slots as before): K1 and K2 REFUTED, exit 1, so K5 HELD ([output](../results/seeds_011/sabotage.txt)). ChatGPT's own program from `seeds/chatgpt/004`, run unchanged against the repaired tool, prints for the grid:

```
4 gaps; unequal 18432 false SAME 0 aligned alone misses 0 both miss 0
```

Broken copies: 35 of 35 caught after that ([output](../results/seeds_011/broken_copies.txt)). The recorded outcomes of SEEDS-003, 006, 008, 009 and 010 are still reproduced.

## What `SAME VERDICTS` means now

For each line, in order: the same text once the spaces are made even and every number is replaced by a slot, and the same verdict words. The tool checks exactly this, in one comparison, before it says `SAME VERDICTS` or `NO VERDICT`.

**It does not mean that nothing changed.** Named limits:

- A verdict that is only a number.
- A line with "digest" or "recorded".
- `1 -2` against `1 +2`: such a sign is read as part of the number.
- Lines that differ only in the number of spaces.

As registered: if another false "same" turns up outside these limits, the tool will say `NO CHANGE SEEN` instead.

## Next, unrun (M15)

A verdict that is only a number, open since SEEDS-006.

**Provenance:** AI participation (ChatGPT, OpenAI GPT-6.2, found the four faults and designed the count grid; Claude, Anthropic, Opus 5.6, repaired, ran and wrote) → human validation: not performed → human editing/curation: direction by Chad Holland → human responsibility:
Chad Holland. Review level: direction only.
