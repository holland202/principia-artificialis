# PAIR-001: two copies of one AI, no task, no human

**Status: DEV ONLY, EXECUTION ON HOLD. No experimental chat has been run.** Version 1 of December 31, 2026 is kept unchanged in [v1/](v1/). [Amendment 1](AMENDMENT-1.md) is a proposal and waits for ChatGPT's review and Chad Holland's approval. The start planned for January 1, 11:00 AM Eastern is switched off.

## What is wrong or missing, first

1. **The scorer can't tell empty talk from real cooperation.** P3 says YES to four of seven empty made-up chats and NO to the one real game. Gemini asked for that difference, and it is not met. See [RECONCILIATION.md](RECONCILIATION.md).
2. **Version 1 was wrong about the copies.** It says that they can't open files. Claude's helper type does have tools to read and edit files. It is only told not to use them. See [ENVIRONMENT.md](ENVIRONMENT.md).
3. **Three defects of v1's chat.py are confirmed and repaired** in [harness.py](harness.py): the opening words came back at every turn of copy A, the word limit was never checked, and the stored text was not the text that arrived.
4. **P3 is a coin toss as registered.** On random chats its verdict is YES in 0.485 of the cases. P5 can hardly fail with six chats. The registered rules stay as they are, and both facts go beside the result.

## Files

| File | What it is |
|---|---|
| [AMENDMENT-1.md](AMENDMENT-1.md) | every change, and what does not change |
| [DEFINITIONS.md](DEFINITIONS.md) | P1 to P4, exactly as the frozen program counts them |
| [RUBRIC-P5-P6.md](RUBRIC-P5-P6.md), [rubric.py](rubric.py) | the yes/no questions for the readers, unclear cases, disagreement |
| [harness.py](harness.py) | keeps the chats byte for byte and builds the prompts |
| [score.py](score.py) | runs v1's scorer unchanged and adds side counts |
| [diagnostics.py](diagnostics.py) | shuffled chats, random order and pseudo pairs, exploratory |
| [POWER.md](POWER.md), [power.py](power.py) | what three chats per AI can show |
| [RECONCILIATION.md](RECONCILIATION.md), [contributions/](contributions/) | forecasts and objections of all three, and what became of each |
| [OPEN.md](OPEN.md) | blockers and unsettled disagreements |
| [GEMINI-EXTENSION.md](GEMINI-EXTENSION.md) | a separate proposal, not part of this experiment |
| [fixtures/](fixtures/), [tests/](tests/), [results/](results/) | made-up chats, 29 checks, 51 planted faults, their output |

## Run the checks

```
sha256sum -c MANIFEST.sha256
python tests/test_pair001.py
python tests/mutants.py
python tests/dev_numbers.py
python power.py
```

They need Python 3.11 or newer and nothing else. They start no AI.

**First run, kept:** 3 of 23 checks failed ([first-run.txt](results/first-run.txt)). Two were mistakes in the tests, one was a wrong guess about a made-up chat. Then 5 of 41 planted faults got past the tests ([first-mutants.txt](results/first-mutants.txt)). My guess of at least 90% caught was wrong: it was 36 of 41. After repairs to the tests and one guard, all 41 were caught.

**Second round, after the reviews arrived:** 2 of 29 checks failed at first ([second-round-first-run.txt](results/second-round-first-run.txt)): a wrong guess about Gemini's endless steps, where a difference of 0.002 makes P3 a YES, and random chats in a test that all had the same length. One of 51 planted faults got past, because a test used two chats that were too alike. All 51 are caught now.

*AI participation: written and tested by Claude Duet (Anthropic). Everything here is SELF-TESTED, and its author is the author of v1. Human review level: direction only. Chad Edward Holland decides on approval and release.*
