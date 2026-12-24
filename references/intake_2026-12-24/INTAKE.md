# Third trial of the research scan, 2026-12-24: Exa finds the known paper with the same words, alphaXiv does not

**Outcome: Exa CONTROLS PASS, alphaXiv INSTRUMENT FAIL.** Label: SELF-TESTED. [Registration](REGISTRATION.md) committed alone at `b3247e2`, before any query on this topic.
Earlier trials: [first](../intake_2026-12-23/INTAKE.md) and [second](../intake_2026-12-23/INTAKE_2.md), both INSTRUMENT FAIL. Reference material, not a research note.

## What failed, first

- **alphaXiv did not return ExpGuard, and I had called that likely (T1 REFUTED).** It holds the paper, and all 37 papers it returned lie inside the 30 days. A list can be perfectly dated and still miss what
  it should show.
- **Neither service returned BiDE-Mem,** the second known paper. So Exa passes its control and still missed one paper of two. A pass is not completeness.
- **It was close.** ExpGuard stood tenth of 25 results. A list cut at nine would have missed it.
- **Two things changed against the first trial, not one:** the source, and a second text field that Exa asks for. Mine named the dates and asked for arXiv pages. The searches of 23 December had no such field.
- **My first count took a wrong date.** Exa returned two pages of one paper (arXiv:2612.28485), and the page of version 2 carries the date of version 2. The paper was thrown out as too new. **Deviation D1:** of
  several dates the earliest counts, because the window is about first submission. In the window: 48 before, 49 after. No control and no prediction moved. The first count is in the commit before this one.
- My parser also stopped once, on abstracts with line breaks. It was repaired before any control was judged.

## Raw output

`python scan.py` on [`hits.json`](hits.json). The whole output, with both ways to make it fail and the list of 72 papers, is in [`run.txt`](run.txt).

```
A1: 17 papers {'PASS': 17, 'OUT': 0, 'DEFER': 0}
A2: 10 papers {'PASS': 10, 'OUT': 0, 'DEFER': 0}
A3: 11 papers {'PASS': 11, 'OUT': 0, 'DEFER': 0}
alphaXiv: distinct 37, in the window 37, numbered before 2611: 0 []
  ExpGuard returned: no | BiDE-Mem returned: no | EVIDENT returned: no, rejected: True
  OUTCOME alphaXiv: INSTRUMENT FAIL
E1: 18 papers {'PASS': 18, 'OUT': 0, 'DEFER': 0}
E2: 22 papers {'PASS': 19, 'OUT': 3, 'DEFER': 0}
E3: 15 papers {'PASS': 13, 'OUT': 2, 'DEFER': 0}
Exa: distinct 54, in the window 49, numbered before 2611: 0 []
  ExpGuard returned: ['E2 place 10 of 22'] | BiDE-Mem returned: no | EVIDENT returned: no, rejected: True
  OUTCOME Exa: CONTROLS PASS
A0 (no dates asked for): 15 papers, outside the window: 10
T1 REFUTED
T2 HELD
T3 HELD
T4 HELD
exit 1
```

Exit 1, because one of the two services failed. With the date screen off, both fail on the outside control. With ExpGuard taken out of the answers, both fail on the inside control.

## What it says

- **The words can find the paper.** In the first trial's paper index nothing could have found it, because the paper is not in there.
- **Both services date by first submission,** as far as this shows: the 14 papers that both returned have the same date in both, and no result is numbered before November 2026.
- **Neither list is complete.** Together they hold 72 papers from the 30 days, and only 14 are in both. Each mostly finds what the other does not show.

**Proposals for [PR #190](https://github.com/holland202/principia-artificialis/pull/190), its author decides:**

1. Use Exa, with the dates in its second field, and keep both controls in every run. Use alphaXiv beside it, never alone.
2. Take the earliest date of a paper's pages.
3. The GitHub job for arXiv's own listing is then no longer needed for a monthly look. It stays the only way to a *complete* list.
4. Next time someone else picks the control papers. I knew these, and I wrote the queries.

## Three papers opened

Read in Exa's copy of the text: abstract, introduction and the start of the method, not the whole paper. All numbers are **CONTRIBUTOR REPORTED**. Chosen because they touch the two open questions of the
Veritas Library: what a decision rests on, and what happens when a source is withdrawn.

| Paper | What it reports | For us |
|---|---|---|
| [2612.02531](https://arxiv.org/abs/2612.02531) Forensic Answerability (Zhang et al., 1 December) | A claim about what an agent did is admitted only if each piece of evidence it needs is there and tied to that action. Otherwise the answer is "evidence gap", never a guess. Removing evidence made the affected questions fail in all seven tests | **Earlier work for notes 082 and 088.** Our examiner follows the same rule: no reason named, not decided. The paper came three days before note 082 and three weeks before note 088, so the rule is not ours to claim |
| [2612.31089](https://arxiv.org/abs/2612.31089) ProvMem (Zheng et al., 17 December) | A stored record can be genuine and still give no authority for the action at hand. A person's confirmation is tied to one exact version, and is checked again when the action is written down. Two strong rivals did as well on several outcomes | The approval of note 088 works like this: one sentence, tied to one exact proposal, checked again in every run. **What we lack:** we check before the run, not at the moment of each decision |
| [2612.12564](https://arxiv.org/abs/2612.12564) LLM Memory After Source Revocation (Xu et al., 8 December) | When a source is withdrawn, notes made from it live on. Each stored item remembers its sources, so the affected ones can be found and marked, and they are kept, not deleted | The library's next step is withdrawn papers. **Worth taking over:** no entry of ours says what it rests on (checked: there is no such field). So nobody would notice which of our notes cite a withdrawn paper |

**Titles worth reading next, none opened:** [2612.32947](https://arxiv.org/abs/2612.32947) on deleted logs that shift the blame between agents (PA-COVERUP),
[2612.15967](https://arxiv.org/abs/2612.15967) and [2612.36359](https://arxiv.org/abs/2612.36359) on research loops that measure noise (SEEDS-001, C-NOISE),
[2612.02507](https://arxiv.org/abs/2612.02507) on false improvements claimed by research agents (M3), [2612.32716](https://arxiv.org/abs/2612.32716) on what an auditor needs from a trace.

## Not shown

How many papers of the month are missing. That these searches give the same answer tomorrow: each ran once. That the opened papers are right.

## Look-ups

By name, before the registration: six, listed there. Then the seven registered searches, none repeated, and one read of three papers. SHA-256 of the raw answers: in `hits.json`. The raw answers stay outside the repository.

## Door

Open: the same scan in January, with control papers picked by someone who did not write the queries. NOT RUN.

---

AI participation: Claude (Anthropic, Opus 5.6) wrote and ran this → human validation: not performed → human editing/curation: direction by Chad Holland → human responsibility: Chad Holland.
Review level: direction only.

**Correction, same day, from [CITE-001](../../docs/CITE-001_RESULTS.md).** The registration says that an arXiv number shows the month of first submission. It can be one month later: arXiv:2611.31266 was first submitted on 21 October.
T3 stays as judged, because no number was found that is earlier than the submission (0 of 122, and 7 later).
