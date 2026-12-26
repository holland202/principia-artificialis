# SEEDS-009: results

**Status: 3 of 4 as registered. Y4 REFUTED in one part (kept). The second hole is closed.** [Registration](SEEDS-009_PREREG.md): commit `b472dfc`. Run on 2026-12-26, Python 3.13.18, numpy 2.5.3, x86_64 Linux.

> **Dropped, 2026-12-26:** the step that calls moved rows the same broke a third time and was removed ([SEEDS-010](SEEDS-010_RESULTS.md)). What this page says about it describes the tool as it was. The numbers can still be reproduced.

## What could have gone wrong, first

- **My repair of the first hole had opened this one.** SEEDS-008 let the tool take back a change it had already noticed. ChatGPT found the case in which it took back a real one.
- **Y4 is REFUTED in one part.** With the old step put back, Y1 fails as registered, but Y2 still holds. The part that asks no reader about rows with equal verdicts is in `judge()`, not in the step that the switch replaces. The registration names this risk. The exit code is 1.
- **The rule and the controls are ChatGPT's,** and it had tried the rule on its own pairs. So Y1 and Y2 were no bold predictions.
- **Small tables only:** two or three names, two or three answers. All pairs of them are tried, but no longer text. SELF-TESTED. S25 NOT VALIDATED.

## Output

The end of the output for 1160 pairs ([whole](../results/seeds_009/run.txt)):

```
claims differ, but called the same: 0
claims equal and on one line, but a reader is asked: 0

Y1  HELD
Y2  HELD
DIGEST cf1eb36735d25bc0b55f40b3a460957066d282cb2f0d81d66f45fb9f97a849f7
```

With `--sabotage` ([whole](../results/seeds_009/sabotage.txt)), the same numbers as [before the repair](../results/seeds_009/before.txt) in the first line:

```
claims differ, but called the same: 12, first: 'U7\nVERDICT 0 of 2\nNC12\nVERDICT 1 of 2\n' -> 'U7\nVERDICT 1 of 2\nNC12\nVERDICT 0 of 2\n'
claims equal and on one line, but a reader is asked: 0

Y1  REFUTED
Y2  HELD
DIGEST fe0bab261cf76d680b45bb7e39999186d311521bbd48c4daf3f32bdcad7e27c2
```

Y3, the two programs whose class could have changed ([output](../results/seeds_009/notes.txt)):

```
note043: {'WORDS MOVED': 10}
note088: {'WORDS MOVED': 10}
```

The step was used in 0 of the 400 cases stored by SEEDS-008, so Y3 HELD. The 38 other programs were not run again: by the argument in the registration their class cannot change.
Broken copies: 34 of 34 caught. In the first full run one survived, because no made-up case needed the rule that a name must stand on one line only; the case was added ([output](../results/seeds_009/broken_copies.txt)). The recorded outcomes of SEEDS-006 and SEEDS-008 come out unchanged. SEEDS-008's `--sabotage` still exits 1, but its line "PASS/FAIL, rows only" now reads `SAME VERDICTS`.

## What it shows

If a claim's name and its answer stand on the same row, moved rows are recognised, and in these pairs no changed answer is taken for a moved row. If the answer stands on the line below the name, the tool takes nothing back. It may then report a change that is only a new order. That is a false alarm, not a hidden change.

**The simplest rival is still attractive:** none of the 40 programs needs this step. As registered, a third hole in it means that it is dropped.

## Next, unrun (M15)

Longer texts with several blocks of rows, made at random by someone who has not seen the rule.

**Provenance:** AI participation (ChatGPT, OpenAI GPT-6.2, found the hole, built the controls and proposed the rule; Claude, Anthropic, Opus 5.6, repaired, ran and wrote) → human validation: not performed → human editing/curation: direction by Chad Holland →
human responsibility: Chad Holland. Review level: direction only.
