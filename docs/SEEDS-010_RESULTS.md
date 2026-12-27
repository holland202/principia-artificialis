# SEEDS-010: results

**Status: 4 of 4 as registered, and Z5 held. The step that called moved rows the same is gone.** [Registration](SEEDS-010_PREREG.md): commit `5debf26`. Run on 2026-12-26, Python 3.13.18, numpy 2.5.3, x86_64 Linux.

> **Correction, 2026-12-26, late evening:** the meaning of `SAME VERDICTS` given below was not what the tool checked. It compared the verdict words as one list, and two counts with other spacing could trade places. Repaired in [SEEDS-011](SEEDS-011_RESULTS.md). The numbers on this page stand.

> **2026-12-27:** the tool says `NO CHANGE SEEN` instead of `SAME VERDICTS` now. It is a filter for a reader and no guarantee; what it misses stands in [SEEDS-011](SEEDS-011_RESULTS.md).

## What could have gone wrong, first

- **The step broke three times in one day.** The self-test found the first hole, ChatGPT the second and the third. It was meant to save readers from false alarms, and none of the 40 programs had ever needed it. It should not have been built.
- **All four predictions were safe.** ChatGPT had already tried the tool without the step, and Z2 nearly follows from the code.
- **Made-up texts only,** made from small tables. The cases are open, not blind, and the author of the tool wrote the program that tests it. SELF-TESTED. S25 NOT VALIDATED.
- **The 40 programs were not run again.** The step was used in none of the 400 stored cases, so taking it away cannot change them.

## Output

```
sections, other order within them          claims equal: VERDICT CHANGED 208, claims equal: WORDS MOVED 7
sections, two names trade their answers    claims differ: VERDICT CHANGED 20
sections, one row exchanged between two    claims differ: VERDICT CHANGED 14, claims differ: WORDS MOVED 13
sections, one answer flips                 claims differ: VERDICT CHANGED 9
pairs: 1431
claims differ, but called the same: 0 
called the same although text or verdict words differ: 0
only rows changed places: 333 pairs, called the same: 0
stored cases of the 40 programs: 400, in which the dropped step was used: 0

Z1  HELD
Z2  HELD
Z3  HELD
Z4  HELD
VERDICT 4 of 4 as registered (Z5: --sabotage)
DIGEST 83e12e5f5e00af327fc94f71eb53e1fa24ebfc173c1f592e0b687eeb30a633db
```

`--sabotage` (the step is back): all 27 exchanges between two sections are `SAME VERDICTS`, Z1, Z2 and Z3 REFUTED, exit 1, so Z5 HELD ([output](../results/seeds_010/sabotage.txt)). The counts for the 271 reports agree with ChatGPT's.
Broken copies: 27 of 27 caught ([output](../results/seeds_010/broken_copies.txt)). The recorded outcomes of SEEDS-006, SEEDS-008 and SEEDS-009 are still reproduced; the last two use the step from a file of its own.

## What the tool says now

| It says | It means |
|---|---|
| `NOT RANDOM` | the output is the record |
| `SAME VERDICTS` | line by line the same text and the same verdict words; only other numbers differ |
| `VERDICT CHANGED` | a verdict word differs, by place or by the claim's name. Rows in another order count too |
| `WORDS MOVED` | other words differ or stand elsewhere. A person has to read them |
| `NO VERDICT` | the same text, but no word in it that the tool knows as a verdict |

**The price:** a program that sorts its rows by result gives a false alarm. In the reports above that is all 215 orders within the sections.

**Still not covered:** a verdict that is only a number, and one on a line with "digest" or "recorded".

## Next, unrun (M15)

A verdict that is only a number, open since SEEDS-006.

**Provenance:** AI participation (ChatGPT, OpenAI GPT-6.2, found the hole and designed the controls with sections; Claude, Anthropic, Opus 5.6, removed the step, ran and wrote) → human validation: not performed → human editing/curation: direction by Chad Holland →
human responsibility: Chad Holland. Review level: direction only.
