# Research scan pilot, 2026-12-23: the scan failed its own check

**Outcome: INSTRUMENT FAIL.** Label: SELF-TESTED. The [registration](REGISTRATION.md) was committed alone at `78bad00`, before any topic query.
Workflow under test: [PR #190](https://github.com/holland202/principia-artificialis/pull/190). Reference material, not a research note: no
prediction about the world, no change to `NOTES_INDEX.md`, no finding promoted.

## What failed, first

- **The known paper was not found.** ExpGuard (arXiv:2611.32085, 2026-11-24) lies inside the window and on the topic. None of the four queries
  returned it. By the registered rule the list below is therefore **not** a picture of the last 30 days, and nothing may be concluded from what is
  missing in it.
- **Why, checked afterwards:** the Hugging Face paper index does not hold it (`stat hf://papers/2611.32085` answers `"exists":false`). It does not hold
  BiDE-Mem (arXiv:2611.32088) either. Those are both in-window papers of the [earlier intake](../intake_2026-11-25/INTAKE.md); others that the library
  cites were not looked up. No wording of Q1 to Q3 could have found them there. The web search (Q4) could have, but returned ten items and neither paper.
- **The index's date is not always the first date.** Two of the eleven items that passed the screen have October arXiv numbers (2610.19589, 2610.08106).
  The index dates them 2026-11-23 and 2026-12-03. The outside control's date comes from the same index, so that control tested the screen's arithmetic,
  not the date itself.
- **The web search gives no dates.** All ten of its results have none; two got one from the paper index, and eight are DEFER. They include the papers closest to our work.
- **No candidate was opened.** See the deviations.

## Raw output

`python screen.py` on [`hits.json`](hits.json), long list shortened here; whole output in [`run.txt`](run.txt).

```
Q1 returned 100 {'PASS': 3, 'OUT': 97, 'DEFER': 0}
Q2 returned 100 {'PASS': 2, 'OUT': 98, 'DEFER': 0}
Q3 returned 100 {'PASS': 6, 'OUT': 94, 'DEFER': 0}
Q4 returned 10 {'PASS': 0, 'OUT': 0, 'DEFER': 10}
inside control returned by a topic query: False []
outside control returned by a topic query: False | rejected by the screen: True
distinct 290 {'PASS': 11, 'DEFER': 8, 'OUT': 271}
passed the screen although the arXiv number is from before November 2026: 2 ['2610.08106', '2610.19589']
OUTCOME INSTRUMENT FAIL
```

With the screen switched off (`--sabotage`) the line reads `rejected by the screen: False`, so that half of the check can fail too. The exit code is 1 in
both cases, because the inside control already failed.

## Deviations from the registration

1. **Q2 and Q3 were sent twice, same words.** The three paper searches shared one output limit: Q2 came back with 36 of 100, Q3 with nothing. The first 36
   of the repeat are the same 36.
2. **Look-ups, ten of ten:** one to find controls, two metadata reads, four topic queries, two repeats, one check of why ExpGuard was missing. That last one was
   chosen over opening a candidate, because a failed scan needs its cause more than its catch.
3. **`screen.py` was changed after its first run:** it now takes a date from any query that has one, and prints the October count. Neither can change the
   outcome. `hits.json` holds ids, dates and titles only.

## Items for a later look, none opened

Dispositions are all **DEFER**. Titles as the search returned them; no claim in them is checked.

| Item | Date | Why it may matter here |
|---|---|---|
| [2611.32194](https://arxiv.org/abs/2611.32194) LLM Agent Authorization Across Context Compaction | not checked | MEMAUTH-001: does authority survive when memory is condensed? Read before any novelty claim there |
| [2611.36401](https://arxiv.org/abs/2611.36401) Ask, Forget, Repair: What Provenance-Gated Agent Memory Costs Across Six Language Models | not checked | the cost of asking where a memory came from; MEMAUTH-001, MEM-DECAY-003 |
| [2606.24322](https://arxiv.org/abs/2606.24322) Securing LLM-Agent Long-Term Memory Against Poisoning: Non-Malleable, Origin-Bound Authority with Machine-Checked Guarantees | June by its number, so prior art | authority bound to origin; MEMAUTH-001 and the library's P16 |
| [2612.24625](https://arxiv.org/abs/2612.24625) CertMem: Towards Reliable Long-Term Memory for LLM Agents via Certain Answers | 2026-12-15 (index) | what may be answered from conflicting memory |
| [2612.02513](https://arxiv.org/abs/2612.02513) Forensic Visibility of Malicious Model Context Protocol (MCP) Servers: An Empirical Study Across Agent and Kernel Trust Boundaries | 2026-11-30 (index) | PA-COVERUP-002: what the logs show and what they miss |
| [2612.13381](https://arxiv.org/abs/2612.13381) One Bad Apple Spoils the Bunch: Tracing and Repairing Stealthily Poisoned Memory in LLM Agents | not checked | tracing a decision back to the record behind it |

The other passing and deferred items are in `run.txt`.

## What this says about the workflow, as proposals

The control did its job: without it, eleven dated hits would have looked like a healthy month. For PR #190, its author decides:

1. Do not rely on the Hugging Face paper index alone. Name a source that lists new arXiv papers by date.
2. Take the date from the arXiv record. An index date is a hint.
3. Say what an unattended run does when it may not open arXiv pages: that is BLOCKED, not a thin month.
4. Leave room for reading: at ten look-ups, four queries and two controls use up most of them.

## Not shown

That the scan misses most new papers: two papers are too few for a rate. That the listed papers are good, new or relevant beyond their titles.

## Door

Open: the same four queries and controls against arXiv's own dated listing. If ExpGuard is returned, the source was the fault; if not, the queries are too. NOT RUN.
Related intake: [2026-11-25](../intake_2026-11-25/INTAKE.md).

## Addendum, 2026-12-23 18:50 New York time: fingerprints of the raw answers

Missing from the first version. The raw answers hold other people's abstracts and stay out of the repository; `hits.json` keeps ids, dates and titles. SHA-256
of the three Hugging Face answers as received (JSON text saved by the tool):

```
274ea18c8c75eb12896e9ecea07dd6c85cf4768b932f78297a84342a0d4153c0  first call, Q1 whole, Q2 cut, Q3 empty
162fcd1eb300d077b21214adfbf1f66eaf8f1d8b727022774fea7cf1e4545284  Q2 repeated
dfc2df8f4a416423a966dbffe1e082a1e1b85f68327e3913e41bf8b61bfe720d  Q3 repeated
```

The answers behind the cause, as received:

```
stat hf://papers/2611.32085               {"exists":false,"type":"missing","path":"2611.32085"}   (shortened)
cat  hf://papers/2611.32088/metadata.json  ENOENT: no such paper at hf://papers/2611.32088
```

The web answer (Q4) was not saved as a file, so it has no fingerprint: its ten titles in `hits.json` were copied from the screen. Limit of the record.

## Control for the cause, 2026-12-23, 23:57 UTC

The first version named a cause, "the index does not hold it", without showing that the same check can also say yes. It can. One call, three papers:

```
stat hf://papers/2611.20488  "exists":true   "published_at":"2026-11-16T00:00:00.000Z"   EVIDENT, the outside control
stat hf://papers/2612.24625  "exists":true   "published_at":"2026-12-15T00:00:00.000Z"   CertMem, returned by Q2
stat hf://papers/2611.32085  "exists":false  "type":"missing"                            ExpGuard, the inside control
```

(Fields picked from the answer, names added.) So for Q1 to Q3 the missing entry is enough to explain the miss. It does not show that the wording was good, and it says
nothing about the web search.

---

AI participation: Claude (Anthropic, Opus 5.6) ran the scan and wrote this; the workflow is ChatGPT's (OpenAI, GPT-6.2) → human validation: not performed → human
editing/curation: direction by Chad Holland → human responsibility: Chad Holland. Review level: direction only.

**2026-12-24, the door above in part.** The same words were tried in two other sources, not in arXiv's own listing: [third trial](../intake_2026-12-24/INTAKE.md). Exa returned ExpGuard, alphaXiv did not. Nothing above was changed.
