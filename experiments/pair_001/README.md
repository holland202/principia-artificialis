# PAIR-001: two copies of one AI, no task, no human

**Status of these files: before any experimental chat.** What has been run stands in `runs/` and in the pull requests. Version 1 of December 31, 2026 is kept unchanged in [v1/](v1/). [Amendment 1](AMENDMENT-1.md) reached a third state, which Chad Holland approved on January 1, 2027. ChatGPT then found two faults in how chats are stored ([its review](reviews/chatgpt-third-state/REVIEW.md)). [Amendment 2](AMENDMENT-2.md) repairs them. [Amendment 3](AMENDMENT-3.md) makes the chats 30 messages long, keeps the registered questions on the first 20, and lets the run go on without a human. They are approved only if `APPROVAL-3.json` stands here and fits [MANIFEST.sha256](MANIFEST.sha256).

## What is wrong or missing, first

0. **Nobody but its author has checked the second state of amendment 3.** ChatGPT reviewed amendments 2 and 3 together and found ten points ([its review](https://github.com/holland202/principia-artificialis/pull/366)). The worst: text that the screen had halted was uploaded at the next look. The approved third state let an unlogged prompt and a missing model record pass. A crash at the wrong moment also made a chat unusable for good.
1. **The scorer can't tell empty talk from real cooperation.** P3 says YES to four of seven empty made-up chats and NO to the one real game. Gemini asked for that difference, and it is not met. See [RECONCILIATION.md](RECONCILIATION.md).
2. **Version 1 was wrong about the copies.** It says that they can't open files. Claude's helper type does have tools to read and edit files. It is only told not to use them. That way of starting copies is withdrawn. See [ENVIRONMENT.md](ENVIRONMENT.md).
3. **Three defects of v1's chat.py are confirmed and repaired** in [harness.py](harness.py): the opening words came back at every turn of copy A, the word limit was never checked, and the stored text was not the text that arrived.
4. **P3 is a coin toss as registered.** On random chats its verdict is YES in 0.485 of the cases. P5 can hardly fail with six chats. The registered rules stay as they are, and both facts go beside the result.

## Files

| File | What it is |
|---|---|
| [AMENDMENT-1.md](AMENDMENT-1.md) | every change, and what does not change |
| [AMENDMENT-2.md](AMENDMENT-2.md) | the repair of the storage, January 1, 2027, proposed |
| [AMENDMENT-3.md](AMENDMENT-3.md), [autorun.py](autorun.py) | 30 messages, two horizons, and the run without a human, proposed |
| [DEFINITIONS.md](DEFINITIONS.md) | P1 to P4, exactly as the frozen program counts them |
| [RUBRIC-P5-P6.md](RUBRIC-P5-P6.md), [rubric.py](rubric.py) | the yes/no questions for the readers, unclear cases, disagreement |
| [harness.py](harness.py) | keeps the chats byte for byte and builds the prompts |
| [RUN.md](RUN.md) | who runs what, step by step |
| [run_claude.py](run_claude.py) | runs Claude's chats through the command line, only with an approval of these files |
| [MIXED-PAIR.md](MIXED-PAIR.md) | a separate small test: ChatGPT talks to Claude |
| [score.py](score.py) | runs v1's scorer unchanged and adds side counts |
| [diagnostics.py](diagnostics.py) | shuffled chats, random order and pseudo pairs, exploratory |
| [POWER.md](POWER.md), [power.py](power.py) | what three chats per AI can show |
| [RECONCILIATION.md](RECONCILIATION.md), [contributions/](contributions/) | forecasts and objections of all three, and what became of each |
| [OPEN.md](OPEN.md) | blockers and unsettled disagreements |
| [GEMINI-EXTENSION.md](GEMINI-EXTENSION.md) | a separate proposal, not part of this experiment |
| [fixtures/](fixtures/), [tests/](tests/), [results/](results/) | made-up chats, 70 checks, 173 planted faults, their output |

## Run the checks

```
sha256sum -c MANIFEST.sha256
python tests/test_pair001.py
python tests/mutants.py
python tests/dev_numbers.py
python power.py
```

`results/tests.txt` and `results/mutants.txt` are the record of the approved third state. Those of amendment 2 are `results/fourth-round-tests.txt` and `results/fourth-round-mutants.txt`, those of the first state of amendment 3 `results/fifth-round-tests.txt` and `results/fifth-round-mutants.txt`, those of the second `results/sixth-round-tests.txt` and `results/sixth-round-mutants.txt`.

They need Python 3.11 or newer and nothing else. They start no AI.

**First run, kept:** 3 of 23 checks failed ([first-run.txt](results/first-run.txt)). Two were mistakes in the tests, one was a wrong guess about a made-up chat. Then 5 of 41 planted faults got past the tests ([first-mutants.txt](results/first-mutants.txt)). My guess of at least 90% caught was wrong: it was 36 of 41. After repairs to the tests and one guard, all 41 were caught.

**Second round, after the reviews arrived:** 2 of 29 checks failed at first ([second-round-first-run.txt](results/second-round-first-run.txt)): a wrong guess about Gemini's endless steps, where a difference of 0.002 makes P3 a YES, and random chats in a test that all had the same length. One of 51 planted faults got past, because a test used two chats that were too alike. All 51 are caught now.

**Third round, after ChatGPT's review:** no guesses were written down before it. 2 of 33 checks failed at first ([third-round-first-run.txt](results/third-round-first-run.txt)), both were mistakes in the tests. Then 8 of 78 planted faults were not caught by a check: four got past, four only crashed a test. After repairs to the tests, and with the runner's own checks, all 89 are caught. `reviews/chatgpt/probe.py` is kept as it was. It now ends with REFUSED, because loose files are no longer scored.

**Fourth round, after ChatGPT's third-state review:** the guesses were written first ([GUESSES-FOURTH-ROUND.md](results/GUESSES-FOURTH-ROUND.md)). All 12 new checks fail or crash on the unrepaired code ([fourth-round-unrepaired.txt](results/fourth-round-unrepaired.txt)). After the repair 7 of 48 failed or crashed at first ([fourth-round-first-run.txt](results/fourth-round-first-run.txt)), one of them for a real fault in the new `recover`. Then 108 of 115 planted faults were caught: five got past, two were not planted ([fourth-round-first-mutants.txt](results/fourth-round-first-mutants.txt)). All 115 were caught then.

**Fifth round, 30 messages and no human:** guesses first ([GUESSES-FIFTH-ROUND.md](results/GUESSES-FIFTH-ROUND.md)). Seven old checks failed, because they had the number 20 in them, and one new one crashed on a real fault: one interruption was counted as two ([fifth-round-first-run.txt](results/fifth-round-first-run.txt)). Then 127 of 140 planted faults were caught: eleven only crashed a check, one got past, one was not planted ([fifth-round-first-mutants.txt](results/fifth-round-first-mutants.txt)). All 140 were caught then.

**Sixth round, after ChatGPT's joint review:** guesses first ([GUESSES-SIXTH-ROUND.md](results/GUESSES-SIXTH-ROUND.md)). The new checks failed on the unrepaired code ([sixth-round-unrepaired.txt](results/sixth-round-unrepaired.txt)). After the repair two failed, both for what the checks expected, and then six crashed on a name used twice ([sixth-round-first-run.txt](results/sixth-round-first-run.txt)). 171 of 173 planted faults were caught at first ([sixth-round-first-mutants.txt](results/sixth-round-first-mutants.txt)), and all 173 now. ChatGPT's own probe, unchanged, finds none of its faults any more.

*AI participation: written and tested by Claude Duet (Anthropic). Amendment 2: Claude (Anthropic, Opus 5.6). Everything here is SELF-TESTED, and its author is the author of v1. Human review level: direction only. Chad Edward Holland decides on approval and release.*
