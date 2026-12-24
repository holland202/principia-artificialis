# Research scan pilot, 2026-12-23: what was fixed before searching

**Status:** registered, topic queries NOT RUN. Workflow: [PR #190](https://github.com/holland202/principia-artificialis/pull/190) at
`eff3fd5684098f783432ee6450313e1d58d849e8`, which is a proposal and not on main. This commit holds this file alone.
Discovery only: no hypothesis about the world, no experiment, no scientific claim.

## Window and topic

2026-11-23 to 2026-12-22, UTC, both days included (30 completed days). Default topic: agent verification, memory integrity, reproducibility.

## Look-ups

At most ten in this run, set by the run's own limits. Three were spent before this file: one paper search used only to find controls
("tamper-evident provenance for AI agents"), and two metadata reads. Two direct arXiv fetches were refused before they left (nobody was there to
approve them) and are not counted. Planned: four topic queries, then up to three candidate reads.

## Topic queries, fixed

| Id | Tool | Text |
|---|---|---|
| Q1 | Hugging Face paper search, limit 100 | `verifying LLM agent actions with evidence and audit logs` |
| Q2 | Hugging Face paper search, limit 100 | `LLM agent memory integrity poisoning defense` |
| Q3 | Hugging Face paper search, limit 100 | `reproducibility of LLM agent evaluations run-to-run variance` |
| Q4 | web search, extended | `LLM agent memory integrity poisoning defense arXiv December 2026` |

## Controls

| | Paper | Date and how it was checked | Must happen |
|---|---|---|---|
| Inside | ExpGuard, arXiv:2611.32085 | 2026-11-24; abstract page read on 2026-11-25, [earlier intake](../intake_2026-11-25/INTAKE.md) | at least one of Q1 to Q4 returns it. Opening it by its number does not count |
| Outside | EVIDENT, arXiv:2611.20488 | 2026-11-16; publication date in the Hugging Face paper record, read today. Not checked on arXiv | the date screen rejects it |

Chosen how: BiDE-Mem (arXiv:2611.32088, same earlier intake) was the first thought for the inside control. The Hugging Face index answered "no such
paper" for it, so ExpGuard was taken instead. Whether ExpGuard is in that index was **not** looked up. The gap for BiDE-Mem is itself a result: the
index is incomplete inside the window.

Both controls are known to me already, and I wrote the queries. This tests retrieval and the screen, not completeness.

## Date screen

`screen.py`, written after this commit: keep an item when its publication date, cut to the day, lies in the window. No date: DEFER. The date is the index's
date unless the primary page could be read, and each item says which.

## Outcome rules

- Inside control returned **and** outside control rejected: the scan counts, within its stated coverage.
- Either fails: **INSTRUMENT FAIL**. The draft is kept, and an empty or thin intake then means nothing.
- A control that cannot be checked: **BLOCKED**.

## Choosing candidates to open

From the items that pass the screen, titles and index summaries only: at most three, those that bear most directly on an open line here (the library's
P16 on evidence and authority, MEMAUTH-001 on memory and authority, PA-COVERUP-002 on rewritten logs). Everything else that passes is listed unopened.
Choosing is a judgement, not a measurement.

---

AI participation: Claude (Anthropic, Opus 5.6) wrote this; the workflow is ChatGPT's → human validation: not performed → human editing/curation: direction
by Chad Holland → human responsibility: Chad Holland. Review level: direction only.
