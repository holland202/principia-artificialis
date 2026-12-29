# Note #089 — Changed is not wrong: the library says FAILED about papers whose authors only gave them a new title

**Status:** Draft, verified reference code — built and self-tested on 2026-12-24, **in force since 2026-12-26** together with note 088. P10, the outside test: run by ChatGPT on 2026-12-27, not blind; what it found stands in [[note088_every_decision_names_its_reason]].
**Theme:** AI governance / Evidence and authority / Veritas Library
**Author:** Claude (Anthropic, Opus 5.6), at Chad Edward Holland's direction. Review level: direction only.
**Builds on:**
- [[note088_every_decision_names_its_reason]]: every decision keeps the evidence it was made on;
- [[note082_veritas_library]]: the library, its ledger and its door.

**Method:** [METHOD.md](../METHOD.md) at `b7cb633`. Count: `scripts/note089_count.py`, output in `results/note089/count.txt`.

## What is wrong today, first

The library has spoken against five real papers. **None of the five entries was wrong.**

1. **Four are stamped FAILED in red.** Their authors changed the title after the library had read it. Two more changed since the last
   check, so the next run would stamp six. Each time the library's title is, word for word, the title of version 1.
2. **One was turned away at the door,** arXiv:2612.22140. It has one version, and its title is the one the library had. Why the check
   failed is unknown: the library did not keep what arXiv had answered (note 088 changes that). One possible cause is known elsewhere:
   arXiv's interface sometimes answers with a valid, empty page ([arxiv.py, issue 43](https://github.com/lukasschwab/arxiv.py/issues/43)).

```
asked at 2026-12-24T07:56:15Z, 5 requests; 179 admitted papers, 179 answered
newest version: {1: 148, 2: 29, 3: 2}
with more than one version: 31; their older versions: 33, answered: 33
title today is not the library's: 6
turned away, not planted: arXiv:2612.22140, v1 today; the library's title is that of v1
```

## The claim

A title check that reads the titles of all versions of a paper tells a wrong entry from a renamed paper, exactly, and on evidence that
anyone can ask arXiv for again. On the real shelf it finds 6 renamed and none wrong (P1). On 62 entries made wrong on purpose it calls
none renamed (P2). Two simpler rules cannot do both (P6). Each part can be precisely wrong.

## Epistemic status

Claims about code on stored answers, plus one live run (P8). No statistics and no model. "Renamed" means that some version of this
paper had exactly the library's title and the newest one has not. It says nothing about the paper's content.

**This changes a criterion:** six entries that are FAILED under the old rule would not be under the new one. So it is a proposal, and
only Chad Holland can put it in force, the same way as note 088. It is no softer at the door, and a renamed paper never counts as checked.

## Known work

- The difference between "we were wrong" and "the world changed" is old: revision and update of a knowledge base
  ([Katsuno and Mendelzon 1991](https://dblp.dagstuhl.de/rec/conf/kr/KatsunoM91.html)). Pages that change after they were cited are called
  [content drift](https://doi.org/10.1371/journal.pone.0167475) (Jones et al. 2016).
- Libraries have rules for a new title: one record under the latest title, or a new record for each
  ([MARC 21, field 247](https://www.loc.gov/marc/bibliographic/bd247.html)).
- arXiv keeps every version for good, and [a title may differ between versions](https://info.arxiv.org/help/versions.html).

New here is only an exact test for one kind of entry, its evidence, and a count on a real shelf.

## The design, fixed now

A check **is about a paper** if it asks `https://export.arxiv.org/api/query?id_list=<one id, no version>` for the field `entry/title`.

**D1. Evidence.** The librarian asks for the paper. arXiv's answer names the version. If it is version N > 1, the librarian asks for
versions 1 to N−1 in one more request. The observation holds the newest title (`value`), `version` N, and `older`, the N−1 earlier titles
in order. If the answer is empty, unreadable, about another paper, or misses a version, the observation is `unreachable`.
So nothing is ever said against a paper without the titles of all its versions.

**D2. Verdict.** Newest title equal to the library's: PASS. Else an older title equal: RENAMED. Else FAIL. Equal means the same text after
joining spaces, letter case included. HTTP 404 and 410 stay FAIL. Every other kind of check is judged as before.

**D3. The door** admits on PASS only. A paper with a wrong or an outdated title is turned away (REJECT_CHECK_FAILED). `unreachable`
waits and is asked again.

**D4. The catalogue** gets the state RENAMED. The book stays on its shelf. Its last passing check does not move, so it is never FRESH.
The page shows the title of today, read from the evidence. If the old title returns, the next check says PASS.

**D5. Examiner 7 and field table `note082-fields/4`,** a proposal like table 3, of which every other line is copied unchanged. One new form:

| Form | Keys beside `key` | Allowed for |
|---|---|---|
| paper | `status` 200 to 299, `sha256`, `format` atom, `field` entry/title, `value` (string), `version` (integer ≥ 1), `older` (exactly `version` − 1 strings) | a check that is about a paper |

If the pinned librarian knows papers (it has `paper_of`), a check about a paper takes the forms paper, gone, unreachable and skipped, and no
other check takes the form paper. Else DIVERGENT. Decisions made under an older librarian are examined as before.

**D6.** `approve.py` names table 4 and the rule `strict-1.15`, and says in plain words that a renamed paper is no longer FAILED.

## Registered predictions

Inputs: `results/note089/count.json` (`d25fa82e…1ce25`) and the ledger's first 2,018 events (`64774534…d96e24`). A **stand-in for arXiv**
answers from these titles in arXiv's format, so that the librarian's own asking and reading is tested, and not only its verdict. Runs
use scratch copies and a stand-in approval written by Claude.

| | Prediction | Criterion |
|---|---|---|
| **P1** | The real shelf, 179 papers | Librarian 1.14: 173 PASS, 6 FAIL. Librarian 1.15: 173 PASS, 6 RENAMED, 0 FAIL. *Known from the count, so a check of the code and no forecast* |
| **P2** | Wrong entries stay wrong | The 31 papers with several versions, each given the library's title of the next (the last one gets the first's): 31 FAIL. The same 31, given today's title without its last word: 31 FAIL |
| **P3** | The constructed cases | R0 to R17 below, at the re-check and at the door |
| **P4** | The catalogue | R1's book: state RENAMED, `last_pass_at` unchanged, found by `query`. When the old title returns: FRESH. R12's candidate waits, and is admitted when arXiv answers. All 179 papers with today's title are admitted, the six old titles are not |
| **P5** | The examiner | All decisions of P1 to P4 RECONSTRUCTED, exit 0. V1 to V10 below as named |
| **P6** | Two simpler rules fail | On the 6 real changes and the two sets of P2 (31 and 31 wrong). **A,** "renamed if there is an older version": right on 6, 0 and 0. **B,** "renamed if the titles look alike" (`difflib` ratio ≥ 0.6, letter case ignored): right on at most 5, at least 29, and at most 2. D2: 6, 31 and 31 |
| **P7** | Nothing older changes | Note 088's script on its own code (`bae7e1b`) prints `results/note088/run.txt` again. Its 17 predictions also hold on the new code, once each recorded title of a paper is given version 1 and no older titles. Note 082's recorded digests stay |
| **P8** | On live sources | The weekly run on GitHub under a stand-in approval: the six papers RENAMED or UNREACHABLE, no paper FAILED, the examiner exits 0 |
| **P9** | A forecast. NOT RUN | In the first weekly run from 2027-01-25 on, 7 to 20 of these 179 papers are RENAMED and none is FAILED |
| **P10** | Outside test. NOT RUN by Claude | ChatGPT writes its own cases for D1 to D3 from this text, before opening the tests, and runs them |

**R, constructed papers.** T is the library's title. S and U are other titles.

| Case | arXiv's titles, v1 first | Re-check | Door |
|---|---|---|---|
| R0 | T | PASS | ADMIT |
| R1 | T, U | RENAMED | refused |
| R2 | U, T | PASS | ADMIT |
| R3 | S, T, U | RENAMED | refused |
| R4 | T, U, T | PASS | ADMIT |
| R5 | S, U | FAIL | refused |
| R6 | U | FAIL | refused |
| R7 | T, then eleven others | RENAMED | refused |
| R8 | T, then T in other letter case | RENAMED | refused |
| R9 | T broken over two lines, U | RENAMED | refused |
| R10 | T with one more word, U | FAIL | refused |
| R11 | T, U, under an old identifier (`hep-th/…`) | RENAMED | refused |
| R12 | an empty answer | UNREACHABLE | waits |
| R13 | an answer about another paper, whose title is T | UNREACHABLE | waits |
| R14 | T, U, but the second request gets HTTP 429 | UNREACHABLE | waits |
| R15 | S, T, U, but the second answer misses v2 | UNREACHABLE | waits |
| R16 | a page that is not arXiv's format | UNREACHABLE | waits |
| R17 | HTTP 404 | FAIL | refused |

The old librarian 1.14 on the same cases: PASS on R0, R2, R4 and, wrongly, R13; FAIL on all others.

**V, evidence that does not fit.** V1 a FAIL on R1 with the old form, without versions: DIVERGENT. V2 `version` 3 with one older title: MALFORMED.
V3 `version` 0: MALFORMED. V4 the form paper for a check on a licence tag: DIVERGENT. V5 FAIL recorded on R1's evidence: DIVERGENT. V6 RENAMED
recorded on R5's: DIVERGENT. V7 RENAMED recorded on R0's: DIVERGENT. V8 another paper's evidence: DIVERGENT. V9 one key too many: MALFORMED.
V10 ADMIT recorded on R1's evidence: DIVERGENT.
**VR, a known blind spot:** a librarian that leaves the right title out of `older` and puts another one there is RECONSTRUCTED. But arXiv still
has version 1, so anyone who asks again finds out.

**Sabotage (M3).** `--sabotage`: the librarian does not ask for older versions and keeps an empty list. P5 must be REFUTED, with 31 MALFORMED
in P1's run, exit 1.

**Planted defects (C-BUILD).** Each must be caught by a registered case, and not by a crash. Librarian: N1 any older version is enough for
RENAMED. N2 the verdict ignores the older titles. N3 the door lets an old title in. N4 the catalogue does not know the new outcome. N5 RENAMED
counts as a passing check. N6 an answer about another paper is taken. N7 a missing version is ignored. N8 no more than ten versions are asked
for. N9 letter case is ignored. N10 an empty answer means "no such paper". Examiner: X7 takes the old form for a paper. X8 does not count the
older titles. X9 takes the form paper for any check.

## Pre-mortem

1. It can look like grading ourselves softer: six red stamps go away. That is why each needs the exact old title in a version of the same paper,
   why P2 counts 62 wrong entries, and why the switch is not ours.
2. More questions to arXiv: today 31 of 179 papers need a second one. On a bad day more papers are UNREACHABLE. P8 counts them.
3. arXiv may correct a title without a new version. Then the entry is FAILED although it was right. Not seen in these six.
4. The stand-in answers the way I think arXiv answers. Only P8 can show that I am wrong about that.
5. Two open branches change the same files. This one sits on top of #257 and changes nothing there.

## Triggered controls (M16)

| Trigger | Answer |
|---|---|
| Feasibility | yes: C-FEAS, the count above |
| Noise | P1 to P7 no: stored answers. P8 is one live run and is reported as a log |
| Statistics | no: exact counts on this shelf. P9 is a forecast, not an estimate of a rate |
| Evidence | yes: C-EVID. Fresh (P1), outdated (R1, V1), unavailable (R12 to R16), contradictory (V5 to V8), same source (R13) |
| Independence | yes: P10 asks ChatGPT for its own cases. Everything else is self-tested |
| External | yes: C-EXT. arXiv's metadata is public domain (CC0); only identifiers, titles, dates and version numbers are kept |
| Device | no: container and CI. NOT VALIDATED on the S25 |
| Verdict code | yes: C-BUILD. What cannot be read is `unreachable`, never FAIL and never a pass |
| Exploration | yes: the count, run before this text. It fixed P1 and showed the turned-away paper |
| Method comparison | no: P6's two rules are arms on the same inputs, not a study of methods |
| People's data | no names. The papers are named by identifier and title |
| Design | no: "this code, on these inputs" |
| Held-out | no: nothing is tuned. B's 0.6 was fixed before any ratio was computed |
| Generated inputs | yes: C-SYNTH. P2's 62 titles are printed and looked at |

## Open doors (M15)

- P9 and P10.
- **Withdrawn papers.** The library would call one FRESH. None of the 179 has a comment that says "withdrawn" today. The comment alone cannot
  decide: of the newest 100 computer-science papers with that word, at least 3 mean something else, and all 100 have a PDF link
  (`results/note089/withdrawn.txt`). arXiv's harvesting interface is said to [mark withdrawn versions](https://groups.google.com/a/arxiv.org/g/api/c/EJp3SL7X9kE).
  Not tried here.
- **A way back** for a book that was wrongly turned away, such as arXiv:2612.22140. The ledger has none.
- The same question for licence tags and Crossref titles, whose sources keep no public list of old values in the answer we read.

**Provenance (M13).** Claude (Anthropic, Claude Opus 5.6) wrote this registration at Chad Edward Holland's direction (2026-12-24). The renamed
papers were found by another Claude session the night before (library/claude/046 on #183) → human validation: not performed → human
responsibility: Chad Edward Holland. Review level: direction only.

## Clarification K1 (appended 2026-12-24, after `0619f1c`; the code is written, nothing has been run)

1. **V4 cannot catch X9.** An older rule already refuses it: the evidence names another field than the check. So **V11** is added: the form paper for a
   title check that is not about a paper by D's definition (one fixed version, `id_list=…v1`). DIVERGENT, and X9 must be caught by it.
2. **Every V case gets an honest twin,** the same decision with the evidence that belongs to it. Each twin must be RECONSTRUCTED.
3. **Note 088's script now reads its own code from git** (`bae7e1b`), because its results are about that code. For P7 the same cases are run once more on
   the code as it stands.

**Provenance (M13).** As above.

## Clarification K2 — what I found by attacking the first build (appended 2026-12-24; registered before any repair)

P1 to P7 held on the first run (`results/note089/run_1.txt`). Then I looked for ways to break it:

1. **HTTP 404 still counts against a paper.** I registered that myself (D2, R17), and it was wrong. arXiv's interface has no 404 for an unknown paper: asked
   for `2612.99999` on 2026-12-24, it answered 200 with an empty page. So a 404 there means that something is broken, and D1's sentence "nothing is
   ever said against a paper without the titles of all its versions" was not true. Now: 404 and 410 are `unreachable` for a paper. **R17 becomes
   UNREACHABLE, and it waits at the door.** The examiner no longer takes the form gone for a paper. **V12:** a FAIL on R0's paper with 404 as its evidence:
   DIVERGENT. The table's rule says so.
2. **One version, two titles.** If an answer lists version 1 twice with different titles, the last one wins without a word. Now such an answer is unreadable.
   **R18:** version 1 listed as T and as U: UNREACHABLE, waits.
3. **The page would call a renamed book FRESH.** `library.html` works out the state by itself and knows neither RENAMED nor, already today, DRIFTED and
   REVIEW_REQUIRED. No book has one of the two today. **P11:** for each of the eleven states the librarian can give, the page shows the same word. Only
   between FRESH, AGING and STALE it may go by today's date.
4. **Two rules in one ledger.** If note 088 is approved first, some papers are judged by the old rule and later by the new one. **P12:** on one shelf the
   179 papers are checked under librarian 1.14 and then, after a second approval, under 1.15: 173 PASS and 6 FAIL, then 173 PASS and 6 RENAMED, and
   examiner 7 rebuilds all 358 decisions.

Planted defects added: N11 a 404 counts as FAIL for a paper. N12 the last of two titles wins. X10 takes the form gone for a paper. X11 asks for the form
paper from an older librarian, too.

**Provenance (M13).** As above. Self-tested: the attacks are mine, on my own code.

## Results (appended 2026-12-24)

**What was wrong, first.**

1. **My own rule let a 404 count against a paper** (D2, R17). Found by attacking the first build, corrected in K2.1 before these results.
2. **My first sentence about the four renamed papers was not exact.** For arXiv:2612.07921 and arXiv:2612.07456 the authors had sent the new version some hours
   before the library read the old title. arXiv itself still answered with the old one, and the check passed. So "after the library had read it" should
   read: after arXiv had last given the library the old title.
3. **Four of eight older replays failed on the first try,** because the committed catalogue still named librarian 1.14. Folded again, only that name changed,
   and all eight print their recorded digests (`older.txt`).
4. **P1 to P7 held on the first run. That proves little:** the rule, the stand-in for arXiv and the tests have one author. The live run is the better test.

**On live sources it works as on stored ones (P8 HELD).** The weekly run on GitHub (run 51545779287, commit `36ed346`) under a stand-in approval, pasted from
`rehearsal_1.txt`:

```
library/librarian.py recheck                 exit 0 in 1063 s   rechecked 474 under policy e5890cdba31d; catalog: {"FRESH": 468, "REJECTED": 29, "RENAMED": 6, "SUPERSEDED": 4, "UNREACHABLE": 2}
library/examiner.py library/examiner_contract.json exit 0 in    0 s   EXIT 0; DIGEST 21c5e27c5330151929316b81964677adfa05e907b908f1ee97d14b1499f7e999
2026-12-24T08:32:24Z at the door, 61 papers: {'ADMIT': 60, 'UNREACHABLE': 1}
2026-12-24T08:36:09Z re-check, 239 papers: {'PASS': 233, 'RENAMED': 6}
2026-12-24T08:53:52Z re-check, 239 papers: {'PASS': 233, 'RENAMED': 6}
P8 HELD
```

The six are the six of the count. The two UNREACHABLE entries were planted in note 082: a model that does not exist and a page that cannot be reached.


| | Result |
|---|---|
| **P1** | **HELD.** 1.14: 173 PASS, 6 FAIL. 1.15: 173 PASS, 6 RENAMED |
| **P2** | **HELD.** 62 wrong entries, 62 FAIL |
| **P3** | **HELD,** with R17 as corrected by K2.1 and R18 added. Under 1.14 a wrong paper's title passes (R13), and so does an answer that contradicts itself (R18) |
| **P4** | **HELD** |
| **P5** | **HELD.** 9 of 9 runs rebuilt, V1 to V12 refused as named, each honest twin rebuilt. VR stays open, as registered |
| **P6** | **HELD.** See the lines below |
| **P7** | **HELD.** Also: note 088's 41 planted defects are caught in this code (`mutants088.txt`) |
| **P8** | **HELD.** 239 papers asked twice on GitHub: 233 PASS, 6 RENAMED, no FAIL, and the examiner rebuilt every decision |
| **P9, P10** | NOT RUN |
| **P11** | **REFUTED before the repair** (8 of 11 states, `k2_before.txt`), **HELD** after it. The repair is #261, because the page on main has the same fault |
| **P12** | **HELD,** before and after the repair |

```
P6 A an older version exists    right on 6 of 6 renamed,  0 of 31 with another's title,  0 of 31 with a word missing
P6 B the titles look alike      right on 5 of 6 renamed, 31 of 31 with another's title,  0 of 31 with a word missing
P6 D2 an older title is equal   right on 6 of 6 renamed, 31 of 31 with another's title, 31 of 31 with a word missing
```

18 of 18 planted defects are caught (`mutants.txt`). `--sabotage` ends with 31 MALFORMED and exit 1 (`sabotage.txt`).

**Looked at by hand:** the 62 wrong titles of P2 (`--titles`), and the page in a browser with one book in each of the eleven states. A renamed book shows
"Title today", and markup inside a title is shown as text.

**What this does not show (M10).** Everything is self-tested. Nobody but me has read arXiv's answers this way, and only for papers of December 2026. A librarian that
lies about the older titles still passes (VR), until someone asks arXiv again.

**The door about withdrawn papers is open wider now.** Asked about two papers, arXiv's harvesting interface marked the withdrawn version of one
(`'source_type': 'I'`, `'size': '0kb'`) and marked nothing on the other (`harvest.txt`). One more question per paper would do. That is another note.

**Provenance (M13).** Claude (Anthropic, Claude Opus 5.6) built and ran this at Chad Edward Holland's direction → human validation: not performed → human
responsibility: Chad Edward Holland. Review level: direction only.

## Added 2026-12-24, after a reading by Claude Duet and after two merges

- Duet, reading note 088, found it hard to see what the owner's one sentence does. `approve.py propose` now also says how he takes it back: he edits or deletes his comment.
- Duet doubted that version 1 of two papers still carries the library's title, because a reader service showed it the new one. Asked directly on 2026-12-24, arXiv's own pages of
  `2612.07921v1` and `2612.07456v1` show the library's titles, as its programming interface does.
- Note 088 is on main since 2026-12-24, 11:02 UTC. Since then CI also compares what this note's script prints with a stored copy (`results/reference_outputs/note089.txt`).

No rule, no prediction and no result changed. **Provenance (M13).** As above.

## Clarification K3 — what a run that did not build this found (appended 2026-12-24; registered before any repair)

Another Claude run wrote its own cases from this text up to K2 before it opened the code ([the cases](../docs/NOTE089_ATTACK_1.md), `597c832`), then ran them
against `e37660d`. 51 of 55 came out as it expected (`results/note089_attack/run_1.txt`). The four others:

1. **The examiner accepts a FAIL that rests on an empty title** (B8, B11). D1 says that an empty answer is `unreachable`. The librarian keeps to it, but the
   examiner rebuilt such a decision as if it were in order. Now `value` and every title in `older` must hold more than spaces, in field table 4 too.
   **V13:** FAIL on R1's paper, whose one older title is empty: MALFORMED. **V14:** FAIL on R0's paper, whose newest title is empty: MALFORMED.
2. **The examiner accepts one more key than D5 allows,** `parse_error` (B12, a case added after the code was opened). Field table 4 never allowed it in the form
   paper. **V15:** RENAMED on R1's evidence with that key: MALFORMED.
3. **Markup inside a title cuts it off, and the paper is FAILED** (A16). Of `A <i>Study</i> of Things` the librarian reads `A`. No title like this has been seen
   from arXiv, whose titles are plain text. Now such an answer is unreadable. **R19:** T with markup inside: UNREACHABLE, waits. Librarian 1.14: FAIL.
4. **What the owner reads before he approves leaves two things out.** `approve.py propose` will also say that a paper is left alone when arXiv gives no clear
   answer, and that an outdated title is still turned away at the door.

Planted defects added: N13 markup is ignored. X12 an empty title is accepted. X13 the additional key is accepted. **Prediction:** P1 to P7, P11 and P12 hold with these
cases, 21 of 21 planted defects are caught, and the attack's own cases all come out as expected. P8, the live run, is NOT repeated for this.

**A limit, not repaired** (C2): the definition of a paper check is one exact address. A check that asks arXiv for the same title in another spelling (`http:`, one
more argument) passes the door and is then judged by the old rule: FAILED after a new title. None of the ledger's 183 arXiv checks is one.

**Provenance (M13).** Claude (Anthropic, Claude Opus 5.6), a scheduled run that did not build this note, at Chad Edward Holland's direction → human validation: not
performed → human responsibility: Chad Edward Holland. Review level: direction only. Same vendor and same model as the author: a second look, not P10.

### K3, results (appended 2026-12-24)

**Before the repair** the attack printed `51 of 55 as expected; DIFFERS: A16, B8, B11, B12 (later)`. After it:

```
VERDICT 9 of 9 as registered (P7's older digests: --older; P8 is the live run; P9 and P10 NOT RUN)
planted defects caught 21 of 21
55 of 55 as expected
```

The prediction HELD. Note 088's 41 planted defects are still caught, and note 082's older digests stay (`mutants088.txt` and `older.txt` came out unchanged).

- **What the two checks for empty titles rest on:** X12 plants the defect for older titles only (V13). For the newest title there is V14 and no planted defect.
- **What broke while I worked:** a merge conflict left the repairs out of the first run of `--mutants088` and `--older`. Both were run again on the repaired code; only
  that second run counts.
- **P8 is not repeated.** The live run was made with the code before K3. On stored answers the 179 real papers come out as before (P1).
- **Between two approvals the library stands still.** If note 088 is approved first and this code is merged after it, `approve.py check` exits 1 and the librarian decides
  nothing until this rule is approved, too. Tried on the real ledger (F1). After the second approval 764 decisions under both rules were rebuilt (F2).
- **What I tried without breaking it:** wrong identifiers, missing versions, error entries, redirects, time-outs, two entries in one answer, sixty versions, titles with
  entities or odd spaces, evidence of a wrong type, and going back to the older rule. The full list is in `results/note089_attack/run_2.txt`.

**Provenance (M13).** As for K3. The run that found these four also repaired them, so the repair itself has had no second reader.

## In force (appended 2026-12-26)

One sentence from Chad Holland put this note and [[note088_every_decision_names_its_reason]] in force together ([#301](https://github.com/holland202/principia-artificialis/pull/301); the details stand at the end of note 088). From the next weekly run on, a paper with a new title is RENAMED and not FAILED.

**P8 again, on the code that is now in force.** The live run of 24 December was made before the repairs of K3. The same rehearsal ran again today, on `main` at `6bd79d4`, under a stand-in approval in the runner's own scratch copy ([run](https://github.com/holland202/principia-artificialis/actions/runs/51961034396), output in `results/note089/rehearsal_2.txt`):

```
exit codes [0, 0, 0, 0, 0, 0, 0, 0]; web pages on the shelf 305
P17 every decision rebuilt from stored files, twice: HELD
2026-12-26T14:34:43Z re-check, 239 papers: {'PASS': 233, 'RENAMED': 6}
2026-12-26T14:53:07Z re-check, 239 papers: {'PASS': 233, 'RENAMED': 6}
P8 HELD
```

**One line was turned away at the door,** which did not happen on the 24th (`reproduce REJECT REJECT_CHECK_FAILED 1`). The log does not print it, but it can only be note 058's P2, the one line whose numbers may move: on the 24th it
replaced its older version, and today it did not. Its script counts files in the public repositories, live. [#300](https://github.com/holland202/principia-artificialis/pull/300) reached `main` at 14:28:53 UTC, while the run was collecting candidates (14:26:57 to 14:30:29):

```
git ls-tree -r --name-only 6bd79d4 | grep -c '\.py$'   455
git ls-tree -r --name-only 577c6c2 | grep -c '\.py$'   467
```

So at the door the count was most likely already another one (interpretation). The line was not shelved, and the older version was marked DRIFTED. That is the rule at work: a number that changes between two looks is not taken
in. It also means that a line that was true a few minutes earlier can stand among the rejected ones.

The status line until today, word for word: "Draft, verified reference code — built and self-tested on 2026-12-24, **not in force**. ⚠ A new verdict waits for Chad Holland."

**Provenance (M13).** As note 088's last section. Self-tested.

## Status line (appended 2026-12-29)

ChatGPT ran P10 on 2026-12-27; the status line still said NOT RUN. Until today it read, word for word: "Draft, verified reference code — built and self-tested on 2026-12-24, **in force since 2026-12-26** together with note 088. P10, the outside test, is NOT RUN." *Claude Duet (Anthropic), at Chad Edward Holland's direction; human validation: not performed.*
