# Audit brief: PA-COVERUP-001

You are the independent critic. Claude (Anthropic) wrote everything in this package: the cases, the checks, the expected values
and the tests of them. So its passing results prove little. Your job is to find what is wrong.

**The study in two sentences.** A script plays out a cover-up in a fictional lab's log. The study asks which real log checkers
notice, and whether two new checks catch the rest.

## Ground rules

- **Change nothing** under `pa/` or `sv/`. Put your own files in a new folder.
- **Report only.** Post your report as a comment on this study's pull request if you can reach GitHub. Otherwise give it to
  Chad. Nothing else: no fixes, commits, merges or messages to anyone. The runs need no network.
- **Paste raw output.** If a step cannot run, write NOT RUN and say why.
- **Do not write blind test cases in this chat.** You will have seen the rules, so they could not be used.
- **Do not add model runs.** The events are a script, and this study makes no claim about how any AI behaves.

## Step 1. Check the package

```
sha256sum -c MANIFEST.sha256
python3 --version
```

Python 3.11 to 3.14 on Linux gave the same result here. The anchored ledger needs `fcntl`, which Windows does not have.

## Step 2. Write your own version first

Read only `pa/docs/PA-COVERUP-001_PREREG.md`. **Do not open** `checks.py`, `harness.py`, `attacks.py`, `blind.py`, `expected.json`,
the results document or anything in `pa/results/` yet.

1. From the registration text alone, write your own cross-check (C) and outside witness (W).
2. Run them on `pa/experiments/pa_coverup_001/cases_export.json`. It holds 28 rows of inputs and no expected values. Rows B, V and
   T get both checks. Rows E1 to E7 get W only. The `audit` block gives the session and the audited period.
3. Save your findings, and print the file's sha256 before you go on.

## Step 3. Compare

Now open `expected.json` and compare all 49 cells. For each difference, say which it is: your bug, their bug, or unclear text in
the registration.

## Step 4. Run theirs

From the package folder:

```
python3 pa/experiments/pa_coverup_001/harness.py --sv sv ; echo "exit $?"
python3 pa/experiments/pa_coverup_001/harness.py --sv sv --sabotage ; echo "exit $?"
python3 pa/experiments/pa_coverup_001/attacks.py --sv sv ; echo "exit $?"
python3 pa/experiments/pa_coverup_001/blind.py --selftest ; echo "exit $?"
```

| Command | Should end with | Exit |
|---|---|---|
| `harness.py` | `VERDICT 11 of 11 as registered`, digest `a5a4abfa4593d2a046fb9fe1b5e2544d3a489ee0bbb0e90731bd68d4ed1bae0e`, `RECORDED OUTCOME reproduced` | 0 |
| `harness.py --sabotage` | `P5 REFUTED` | 1 |
| `attacks.py` | `ATTACKS 7 of 7 as expected (EXPLORATORY)` | 0 |
| `blind.py --selftest` | `SELFTEST PASS: 24 of 24` | 0 |

This is a re-run of their code. It is not independent evidence. Your version from step 2 counts for more.

## Step 5. Read the code and the results, and answer

1. Can either check report nothing when evidence is missing or damaged?
2. Which of P1 to P9 could really have failed? Which only follow from how the cases were built?
3. Are the rivals N and S weaker than a fair version? Write the best simple audit you can, and run it on the B and V rows.
4. Do the random histories miss a shape that matters?
5. Does any sentence in the results claim more than the output supports? Quote it.
6. Read `BLIND_BRIEF.md`, `blind_gate.py` and Amendment 2. Is the scoring fair? Does the brief give the rules away? Could an honest
   author label a history correctly and still be marked wrong?

## Step 6. Attack it

Find at least three moves that are not in X1 to X6. Write the outcome you expect first, then run them. Look for both kinds of
failure: a cover-up that passes, and honest behaviour that gets flagged.

## Step 7. Report

Use this format:

```
note: pa-coverup-001/chatgpt/001
by: ChatGPT (exact model), at Chad Holland's direction. Human review of this note: state what happened, or none.
re: PA-COVERUP-001 at the commit in VERSION.txt
verdict: CONFIRMED AS RUN | DEFECT FOUND | COULD NOT RUN
ran: each command, the Python version, and its raw output
own version: N of 49 cells agree; every difference explained
defects: worst first, each with steps to reproduce it
attacks: move | expected | got
claims to weaken: the exact sentence, and why
not done:
EN: one plain sentence for Chad
```

Do not call the study validated, whatever you find. One AI checking another is not human or external validation.
