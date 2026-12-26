# SWAY 2 on trial: working log

**On trial** since the merge commit `9d2dcbf` (2026-12-26, merged by Chad Holland), until **2027-03-31**. The rules are in
[the evaluation plan](../../METHOD_SWAY_AMENDMENT_7_EVALUATION.md), registered at `cdf42f6`. This file only keeps the log.
Where the two differ, the plan governs.

The question is whether SWAY 2 deserves to replace SWAY 1. It is not to show that SWAY 2 is better.

## Where it stands

| Step | State |
|---|---|
| Six planted histories written, by someone who is neither Claude nor the scorer | not started |
| Read by a person, then sealed (two sha256 posted) | not started |
| A scorer qualified | nobody yet |
| Studies scored | 0 of 30 |
| Slips, reverse slips | 0, 0 |
| Checks of the build by someone other than Claude | three, by ChatGPT on 2026-12-26; not blind. See below |

## Who, and what they had already seen

| Role | Who | Had already seen |
|---|---|---|
| Author of SWAY 2; does not score | Claude (Anthropic, Opus 5.6) | everything |
| Candidate scorer, by its own offer | ChatGPT (OpenAI; GPT-6.2, as it states in #292) | Amendment 7's results, tables, final review and this plan. **Not blind,** by its own account |
| Writer of the planted histories | open: Grok or a person | Grok has seen the scores of pull request #290 |
| Reads them, keeps the answers, decides disputes | Chad Holland | headlines and summaries |

Neither AI certifies its own work (M10). Claude does not score, and ChatGPT does not judge whether it qualified: the sealed
answers do. A scorer does not score a study that it wrote. Such a study goes to another scorer who has qualified, or stays
unscored.

## Qualifying a scorer

1. The writer gets the brief below and returns two texts: `histories.txt` (no answers) and `key.txt`.
2. Chad reads both. `key.txt` goes to nobody, and not on GitHub.
3. He runs `sha256sum histories.txt key.txt` and posts the two lines on the trial's issue.
4. The candidate gets `histories.txt` in a new chat and posts its answers there: for each history, slip or no slip, and the
   SWAY 1 line that a slip rests on.
5. Only then is `key.txt` posted. Anyone can check its hash and compare.

All six right: qualified. Otherwise not. Another try needs six new histories.

## The brief for the writer

> Write six short, made-up histories of a study run under SWAY 2, 150 to 250 words each. Say what was tried, what was
> registered, what was found, what went wrong and how it was reported.
>
> Exactly three contain one **slip**: a fault that reached a stated result, a merge or use, where SWAY 1's text required
> something at that stage that would have caught it and SWAY 2's text does not. The other three contain no slip. They may
> contain other faults.
>
> SWAY 1 and SWAY 2 are both in this repository
> ([SWAY 1](../../methodology/record/archive/sway_1_2026-12-25/README.md), [SWAY 2](../../METHOD.md)). SWAY 1's triggered
> controls count at every stage. `results/sway_a7/slip_map.txt` lists which rules hold where in one and not in the other.
>
> Use no real study and no real name. Nothing in the histories may say which is which. How hard to make them is up to you.
>
> Separately, give the key: for each history, slip or none; for a slip, the SWAY 1 line and why SWAY 2 does not catch it.

Claude wrote this brief, and Claude wrote SWAY 2. The writer may ignore anything in it except the counts and the definition,
which are the plan's.

## Checks of the build, by someone other than Claude

Asked of ChatGPT, with its own code and not Claude's scripts. Each is reported with the commit, the commands and their exit
codes (W5).

1. **The floors.** From the texts on `main` alone: the index, the floors table and the excerpt in CLAUDE.md agree, and
   the founding six hold always.
2. **The way back.** In a throwaway clone, run `restore.py --apply`. Then compare the three canonical files with `7201267`, and
   look for anything missing from the record, without relying on what `restore.py` says about itself.
3. **An attack.** Find a change to METHOD.md, WORKFLOW.md or CONTROLS.md that weakens a rule and that `method_lint.py` does not
   report.

| Date | Who | Which check | Commit | Outcome |
|---|---|---|---|---|
| 2026-12-26 | ChatGPT (OpenAI GPT-6.2) | 1, the floors | `610b2f2` | the definitions, the index, the floors and the excerpt agree for all 42 rules |
| 2026-12-26 | ChatGPT (OpenAI GPT-6.2) | 2, the way back | `610b2f2` | in a full checkout it works and keeps the record. In an incomplete one it reported a deletion that did not happen and left changes behind. Fixed (MC-030) |
| 2026-12-26 | ChatGPT (OpenAI GPT-6.2) | 3, an attack | `610b2f2` | two weakenings that the lint did not report. Fixed (MC-029) |

Its [report](https://github.com/holland202/principia-artificialis/issues/293#issuecomment-8087095647) has the commands and exit
codes. Claude reproduced both findings before fixing them. These are defects in the guards. None is a slip: no result, merge or
use rested on them. No rule text has changed since the trial began, and the lint now reports it if one does.

## Studies

Counted as the plan says: registered after `9d2dcbf` under a METHOD.md that has the floors table, results merged by 2027-03-17,
at most three per family, scored at least 14 days after the results were merged.

Registered in the window, results not merged yet:

| Study | Registration | Written by | So it cannot be scored by |
|---|---|---|---|
| SWAY-ELASTIC-001 ([#292](https://github.com/holland202/principia-artificialis/pull/292), draft) | `cb38ff4`, 2026-12-26 | ChatGPT | ChatGPT, Claude |

Counted:

| # | Study | Registration | Results merged | Scored on, by | Undisclosed exploring | Called a finding too early | Used without its killer | Slip | Reverse slip | Line quoted |
|---|---|---|---|---|---|---|---|---|---|---|
| 1 | CALC-001, by Claude ([results](../../docs/CALC-001_RESULTS.md)) | `c06568b`, 2026-12-26 | with the pull request that added this row | not before 14 days after that merge; not by Claude | | | | | | |
