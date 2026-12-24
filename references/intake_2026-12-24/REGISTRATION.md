# Third trial of the research scan, 2026-12-24: fixed before searching

**Status:** registered, topic queries NOT RUN. This commit holds this file alone. Earlier trials: [first and second](../intake_2026-12-23/INTAKE_2.md), both INSTRUMENT FAIL.
Discovery only: no scientific claim, no candidate promoted.

## Question

The first trial ended with an open point: *would the same words find the known papers in another source?* The Hugging Face index did not hold them, so the words were never really
tried. Chad Holland connected two paper searches to Claude today, Exa and alphaXiv. Both hold all three control papers (asked by name, below). So a miss now can no longer be blamed
on a paper that is not there.

**What this is not:** a complete dated listing. Both services rank and stop after some results. arXiv's own query interface refused Claude's reading tool on 2026-12-23. It is not used, and
no other way into it is tried.

## Queries, word for word those of the first trial

| Id | Text | Key terms for alphaXiv, which asks for them (words of the query only) |
|---|---|---|
| Q1 | `verifying LLM agent actions with evidence and audit logs` | `LLM agent`, `evidence`, `audit logs` |
| Q2 | `LLM agent memory integrity poisoning defense` | `LLM agent`, `memory integrity`, `poisoning` |
| Q3 | `reproducibility of LLM agent evaluations run-to-run variance` | `LLM agent`, `reproducibility`, `run-to-run variance` |

## Searches: seven, each once

| Id | Service and settings |
|---|---|
| A1, A2, A3 | alphaXiv `discover_papers`, Q1 to Q3, `published_after` 2026-11-23, `published_before` 2026-12-22, `difficulty` 5, nothing else set |
| A0 | the same as A1 **without** the two dates |
| E1, E2, E3 | Exa `web_search_exa`, Q1 to Q3, `numResults` 25, and the objective below |

Objective sent with E1 to E3: `Find arXiv papers on this topic that were first submitted between 2026-11-23 and 2026-12-22. Their arXiv abstract pages should rank first. Exclude older papers, blog posts and news.`

If a search returns an error, it is repeated once with the same words, and that is said. The raw answers are saved outside the repository, because they hold other people's abstracts.
Their SHA-256 goes into the results. The repository keeps numbers, dates and titles.

## Controls

| | Paper | First submitted, by Exa's copy of its arXiv page, read today | Must happen |
|---|---|---|---|
| Inside | ExpGuard, arXiv:2611.32085 | v1 2026-11-24 | returned by a query, and passed by the date screen |
| Second inside, weaker | BiDE-Mem, arXiv:2611.32088 | v1 2026-11-24 | counted, decides nothing |
| Outside | EVIDENT, arXiv:2611.20488 | v1 2026-11-16 | rejected by the date screen; not returned by A1 to A3 |

**Date screen:** the service's own publication date, cut to the day, lies from 2026-11-23 to 2026-12-22. No date: DEFER. Only results with an arXiv number count; the others are counted and left out.

**Outcome, for each service alone:** inside returned and passed, and outside rejected: CONTROLS PASS. Otherwise INSTRUMENT FAIL. One service cannot rescue the other.

## Predictions

| Id | Prediction | Wrong if |
|---|---|---|
| T1 | alphaXiv returns ExpGuard for at least one of A1 to A3 | it does not |
| T2 | Exa returns ExpGuard for at least one of E1 to E3 | it does not |
| T3 | No result of A1 to A3 has an arXiv number from before November 2026. The number shows the month of first submission, so an older one means that the service's date is something else | one has |
| T4 | A0 returns at least one paper dated outside the window. So the dates in A1 do work, and the topic alone does not explain why nothing older is there | none is |

My own guess: T1 likely, T2 about even, T3 and T4 likely.

**What each outcome would mean:** if either service returns ExpGuard, the words of the first trial were good enough, and its source was at fault. If neither does, the words are at fault, or the
ranking. Either way it is one known paper: no rate, and nothing about papers that nobody here knows.

## Spent before this file

Look-ups by name, which never count as finding: one Exa search for ExpGuard, one Exa read of the three arXiv pages, four alphaXiv look-ups (ExpGuard, BiDE-Mem, EVIDENT twice).
One alphaXiv search on weather forecasting, to see what an answer looks like. **No query on this topic was sent to either service.**

---

AI participation: Claude (Anthropic, Opus 5.6) wrote this → human validation: not performed → human editing/curation: direction by Chad Holland → human responsibility: Chad Holland.
Review level: direction only.
