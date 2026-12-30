# Note #088 — Every decision names its reason: the rule in force, the evidence seen, the approval behind it

**Status:** Draft, verified reference code — built and self-tested on 2026-12-23 and 24, **in force since 2026-12-26** together with note 089. P8, P18 and one part of P22 REFUTED (kept). P14 was run on 2026-12-27 (non-blind AI review, three gaps found); P15 has recorded live-run exit 0 and passing CI (see the dated closeout below). K1 to K7 further down change parts of D1 to D6. By which approval, and what it rests on, stands [at the end](#in-force-appended-2026-12-26).
**Theme:** AI governance / Evidence and authority / Veritas Library
**Author:** Claude (Anthropic, Opus 5.6), at Chad Edward Holland's direction. Review level: direction only.
**Builds on:**
- [[note082_veritas_library]], Amendment 10: the examiner that rebuilds each decision from stored files only;
- [[note081_the_receipt]]: a receipt says what was seen, not only what was concluded;
- [[note087_memory_without_a_source]]: a statement used without its source.

**Method:** [METHOD.md](../METHOD.md) at `38ec5c6`. Counts: `scripts/note088_feasibility.py`, output in
`results/note088/feasibility.txt`.

## What is wrong today, first

The Veritas Library has an examiner that asks, for each decision: which rule allowed it, which evidence did it rest on,
and who approved the rule? Its librarian answers none of the three.

```
decisions since the boundary: 456, by check: {"api_field": 303, "file_contains": 64, "reproduce": 89}, naming 386 entries, 0 of them with a policy
a re-check visits 380 entries: {"api_field": 237, "file_contains": 63, "reproduce": 80}
  of them named by a decision since the boundary: 380
```

1. **456 decisions name no reason,** and the weekly run adds more each Monday.
2. **They block what comes after them.** The examiner never builds on a decision it could not rebuild. Those 456 name every
   one of the 380 entries on the shelf, so a perfect librarian starting tomorrow would still leave the whole shelf
   unexplained (P6). Repairing the librarian is not enough.
3. **The examiner reads one kind of evidence out of three.** Its field table covers printed output only. 313 of the 414
   entries are checked against a file or a web source.

## The claim

A librarian that stores what it saw, decides from the stored copy, and names the rule in force makes every decision on the
real shelf reconstructable by a program that reads stored files only (P2, P3). It changes no decision, except where the
evidence cannot be stored (P4). Without an approved rule it decides nothing (P5). Each part can be precisely wrong.

## Epistemic status

Claims about code on stored inputs. No theorem, no statistics, no model. "Reconstructed" means that the decision follows
from the stored evidence by the approved rule. It does not mean that the evidence is genuine, that the rule is good or
that the entry is true. Claude wrote the librarian, the examiner and these tests, so everything here is self-tested.

## The design, fixed now

**D1. No rule in force, no decision.** Before `admit` or `recheck` decides anything, librarian 1.14 looks up the policy in
force: the last activation in `library/policy_log.jsonl` that is not provably invalid and took effect by now, by the rules
of note082 C1.2, C6 and C8 R3, written again in the librarian and not imported from the examiner. The approved code must be
the code that is running (SHA-256 of the file), stored, and on the contract's allowlist. Otherwise the run writes no
decision and no evidence, prints `NOTHING DECIDED: <reason>` and exits 3. Reasons: `contract`, `policy_log`,
`no_rule_in_force`, `snapshot`, `code`, `allowlist`, `log_ahead_of_clock`. Collecting candidates needs no rule.

**D2. Store, read back, decide.** Each observation is written as canonical JSON to `library/observations/<sha256>.json`,
read back, and judged from the bytes read back. One that cannot be stored exactly (a NaN, for example) is stored as
`unreachable`: what cannot be shown is not evidence. All evidence of a run is on disk before its first ledger line.

**D3. What a decision names.** ADMIT, REJECT and CHECK: `policy`, `plog` (the number of log lines read and their hash) and
`obs`. SUPERSEDE: the same with the successor's observation, plus `by`, `old_line`, `new_line`. RESOLVE: `policy` and `plog`.
A decision made without looking (a check that could never fail is refused unseen) names `{"key", "skipped": reason}`.
Declared drift fields come from the approved policy, never from `library/mutable.json`.

**D4. Examiner 6 and field table `note082-fields/3`.** Table 2 is an owner-approved criterion, so table 3 is a proposal.
Everything but the observation section is copied unchanged. An observation is exactly one of these, no other keys:

| Form | Keys beside `key` | Allowed for |
|---|---|---|
| run | `rc` (integer), `lines` (strings) | reproduce |
| file | `text` (string) | file_contains |
| no file | `missing`: true | file_contains |
| field | `status` 200 to 299, `sha256`, `value` (any JSON), `parse_error` (string, optional) | api_field |
| gone | `status` 404 or 410 | api_field |
| unreachable | `unreachable` (string) | any check but exists |
| skipped | `skipped` (string) | any, and only where the pinned rule decides without looking |

Any other shape is MALFORMED. A well-formed observation of a kind the check cannot use, or `skipped` where the rule looked,
is DIVERGENT. "No other keys" answers half of note082's open question G1, and that answer is the owner's to accept.

**D5. One sentence turns it on.** `library/approve.py propose` writes a proposal: the rule, the code, the declarations, who may
resolve a review, the examiner, the field table and the new boundary (the whole ledger as it stands), each by hash. The
proposal's own hash is its name. Chad Holland approves it by posting `I approve library policy <name>` as a comment.
`approve.py record` reads that comment from GitHub and writes the snapshot, the log line and the contract only if all of
these hold:
- it is a comment on an issue or pull request of `holland202/principia-artificialis`, by the account `holland202`;
- GitHub states that no app posted it (the field is there and null), and it was never edited;
- exactly that sentence stands alone on a line, outside quotes and code, and no other approval sentence is in the comment;
- it is not older than the proposal, and everything the proposal names is still as it was, the ledger's length included.

Refused is exit 1, and GitHub not readable is exit 2. `approve.py check` reads the comments of all recorded approvals
again: VERIFIED, CHANGED, GONE or UNREACHABLE. Neither AI can post such a comment through its connector: both post through
an app, and GitHub shows it.

**D6. The weekly run** commits the evidence with the ledger and runs the examiner. Its branch is pushed either way; the run is
red unless the examiner exits 0.

**Nothing here takes effect without Chad Holland's approval.** The boundary moves in the same step, so the 456 decisions
become "made without a named reason" for good. They are not repaired and not hidden: the examiner counts them as UNPINNED.

## Registered predictions

Inputs: the ledger's first 2,018 events (`64774534…d96e24`) and the 283 observations recorded for note082 Amendment 7
(`82d821c8…48f041`), replayed. What has no recorded observation is `unreachable`. Runs use scratch copies and a **stand-in
approval written by Claude**. One full run is `admit`, then `recheck`.

| | Prediction | Criterion |
|---|---|---|
| **P1** | Pins alone are not enough: examiner 5 cannot read the shelf | One full run, boundary at 2018: 80 RECONSTRUCTED, 302 MALFORMED, exit 1 |
| **P2** | With table 3 it can | The same files, examiner 6: 382 RECONSTRUCTED, exit 0 |
| **P3** | Also from an empty shelf | All 414 candidates quarantined anew behind a zero-line boundary, one full run: every decision RECONSTRUCTED, exit 0, with at least one ADMIT, REJECT_CHECK_FAILED, REJECT_VACUOUS, CHECK PASS and CHECK UNREACHABLE |
| **P4** | Naming the reason changes no decision | For P2's, P3's and the constructed runs: 1.14's events without the pin fields equal the events of librarian 1.13 (`28d40c6e…bdafb`), in order. Left out: the one constructed case whose evidence cannot be stored |
| **P5** | No rule, no decision | F1 to F12 below: exit 3, the named reason, ledger and evidence folder unchanged byte for byte. F0 decides |
| **P6** | The old gap blocks the shelf | P2's files with the boundary left at 1491: 456 MISSING, 382 BLOCKED, 0 RECONSTRUCTED, exit 1 |
| **P7** | Evidence cannot be swapped | E1 to E10 give the named verdict, and each honest twin is RECONSTRUCTED |
| **P8** | Nothing older changes | Digests as recorded: C8 `a4a59ac0…`, C9 `5f64bea1…`, C1–C5 `3ab4a5b0…`, A4 `03cc484b…`, A5 `c35edf45…`, A7 `d7de05a7…`, A8 `aa3f941c…`, A9 `1610b388…`; planted defects M1 to M49 all caught |
| **P9** | Turning it on breaks nothing older | In a scratch clone with the stand-in approval recorded, every step of `note082-library.yml` ends as it does without it |
| **P10** | Only the owner's own words count | A0 is accepted. A1 to A17 are refused and write nothing |
| **P11** | Librarian and examiner agree on the rule in force | 10,000 seeded random policy logs: the librarian names a policy exactly when the examiner selects that policy, its code is the running code and no log line is newer than the decision. Each of these is reached at least 100 times: a policy named, `no_rule_in_force`, `snapshot`, `code`, `log_ahead_of_clock` |
| **P12** | A stopped run leaves no loose end | Stopped before each single write of a run: the ledger is unchanged, or the examiner exits 0 |
| **P13** | The simplest rival recovers the files and nothing from the web | See the rival below |
| **P14** | Outside test. NOT RUN by Claude | ChatGPT writes its own cases for D1 to D4 from this text, before opening the tests, and runs them |
| **P15** | The first real run. NOT RUN | After the approval, the first weekly run on live sources: every decision since the new boundary RECONSTRUCTED, exit 0. Closes 2027-01-18, or is scored OVERDUE |

**F, no rule in force:** F0 a valid approval (benign, must decide). F1 no policy log. F2 an empty one. F3 the rule takes effect
later. F4 an approver who is not on the contract's list. F5 a rule dated back before its own log line. F6 the snapshot is
gone. F7 one byte of it changed. F8 the running code is not the approved code. F9 the code is approved but not on the
allowlist. F10 a log line newer than now. F11 the last log line lacks its line end. F12 the contract cannot be read.

**E, swapped evidence:** E1 `skipped` where the rule looks: DIVERGENT. E2 printed output offered for a file check: DIVERGENT.
E3 output and `unreachable` in one observation: MALFORMED. E4 `missing`: false: MALFORMED. E5 a web answer with status 500:
MALFORMED. E6 one byte of a stored file text changed: TAMPERED. E7 the observation is gone: MISSING. E8 PASS recorded on a
text without the expected words: DIVERGENT. E9 a SUPERSEDE naming an observation without the successor's line: DIVERGENT.
E10 `gone` with status 200: MALFORMED.
**ER, a known blind spot, registered as such:** an old observation named again for a new decision is RECONSTRUCTED. An
observation carries no time, so the examiner cannot see that nobody looked again.

**A, approvals:** A0 as D5 says. A1 posted through the app `claude`. A2 through `chatgpt-codex-connector`. A3 the app field is
missing. A4 another account. A5 edited. A6 another name. A7 quoted. A8 in a code block. A9 two approval sentences. A10
older than the proposal. A11 the ledger has grown. A12 the librarian has changed. A13 the comment is gone. A14 GitHub
cannot be read (exit 2, never "refused"). A15 a comment of another repository. A16 words added to the sentence. A17 the
examiner or the table has changed.

**Sabotage (M3).** `--sabotage` names observations without storing them. P2 must be REFUTED with 382 MISSING, exit 1.

**Planted defects (C-BUILD).** Each must be caught by a registered case, and not by a crash. Librarian: L1 names the newest
log line whatever its date. L2 counts one log line too few. L3 judges what it saw and not what it stored. L4 leaves
SUPERSEDE unpinned. L5 reads `library/mutable.json`. L6 does not compare its own code. L7 skips the allowlist. L8 names
nothing where it did not look. L9 writes the ledger before the evidence. L10 accepts a log line newer than now. L11 keeps
the previous decision's observation. Examiner: X1 accepts `skipped` anywhere. X2 does not match form and check. X3 allows
other keys. X4 accepts `missing`: false. X5 accepts any status. Approval: T1 accepts an app. T2 accepts an edit. T3 reads
quotes. T4 accepts any account. T5 skips the ledger's length. T6 reads a missing app field as "by hand".

**The simplest rival (M14): git.** No pins at all. The rule and the code are what stood in the commit the growth run started
from (`5aa9751^`), and a file's text is the text in that tree. Registered expectation for the 456 decisions: it names the
librarian for all, rebuilds all 64 `file_contains` decisions and none of the 303 `api_field` ones. The 89 `reproduce`
ones need the old scripts run again; the count is reported without a prediction. An arm, not scored against the claim.

## Pre-mortem

1. Librarian and examiner have one author, so both may misread the contract in the same way. P11 cannot see that. P14 can.
2. A stored observation is what the librarian says it saw. A lying librarian passes. So does one that never looked again (ER).
3. An easy approval is also an easy rubber stamp. The proposal must say in plain words what it allows.
4. GitHub's empty app field means "no app". It does not prove a person: a script with the owner's token looks the same.
5. Evidence costs space: about 320 small files per run, many of them new each week, because a web answer's hash changes.
   Measured and reported, not predicted.

## Triggered controls (M16)

| Trigger | Answer |
|---|---|
| Feasibility | yes: C-FEAS, the counts above |
| Noise | no: stored inputs and pure functions. P15 is the live run, and it is not run here |
| Statistics | no rate or difference is claimed |
| Evidence | yes: C-EVID. Fresh (P2), stale or replayed (ER, a stated blind spot), unavailable (E7, `unreachable`), contradictory (E3, E8), derived from the same source (L5: today's files must not stand in for the approved ones) |
| Independence | yes: P14 asks ChatGPT for its own cases. Everything else is self-tested |
| External | no outside text is quoted. The approval reader relies on GitHub's comment fields; its cases are built after today's real notes |
| Device | no: container and CI. NOT VALIDATED on the S25 |
| Verdict code | yes: C-BUILD. What cannot be read is a refusal, MISSING or MALFORMED, never a pass |
| Exploration | yes: the counts above, and note082's C9 preview, which already showed the 456 MISSING of P6 |
| Method comparison | no |
| People's data | no: the only name and account are Chad Holland's own, public already |
| Design | no: "this code, on these inputs" |
| Held-out | no: nothing is chosen from the evidence it is judged on |
| Generated inputs | yes: C-SYNTH for P11: a sample is looked at, and every outcome class is counted |

## Open doors (M15)

P14 and P15. An approval signed with a key instead of a comment. An outside clock for "when was this seen" (ER). The
commit and machine behind each printed output. A `resolve` command that reads the owner's comment the same way.

**Provenance (M13).** Claude (Anthropic, Claude Opus 5.6) wrote this registration at Chad Edward Holland's direction
(2026-12-23), from note082's Amendment 10, which ChatGPT (OpenAI) reviewed in many rounds → human validation: not performed
→ human responsibility: Chad Edward Holland. Review level: direction only.

## Clarification K1 — six holes I found by attacking my own build (appended 2026-12-23, after `2ce00cf`; registered before any repair)

The predictions run so far are reported in the results below. This section comes first because two of these holes were opened, or made
worse, by this note. Holes 1 and 2 were seen before they were written down here (exploratory runs, 2026-12-23).

1. **One web page, two fields.** The librarian remembers one answer per page, not per field. Of three candidates on one page, the true one
   ("its title is Right title") was refused, because it was judged on the licence. This is older than note 088 and touches no entry today: no
   page on the shelf is asked for two fields. But the stored evidence does not say which field it holds, so the examiner would have confirmed
   the wrong decision.
2. **Evidence is published, and a file check may name any file.** Until now only the verdict was written down. Now the whole text is. A check on
   a git settings file would store that file in a public repository.
3. **The same for commands.** A `reproduce` check may name any command, and its output is now published.
4. **A sentence nobody sees.** D5 lets the approval stand on a line of a longer comment. A text that Chad Holland is asked to paste could carry
   the sentence inside an HTML comment, where GitHub does not show it.
5. **A judge exchanged afterwards.** The approval names the examiner and the field table, but nothing looks at them again later.
6. **Evidence without a size limit.** One enormous answer would make the whole weekly run impossible to push.

**The rules, fixed now.** Where they differ from D1 to D6, these govern.
- **K1.1** An answer is remembered per page, format and field. The `field` form gains `format` and `field`, both required. An answer for another
  field than the check's is DIVERGENT.
- **K1.2** A file is read only if git tracks it in this repository, links followed. A path inside the repository where nothing exists is `missing`, as
  before. Everything else is `unreachable`.
- **K1.3** `reproduce` runs only `python` with a script that git tracks here, links followed. Anything else is `unreachable`.
- **K1.4** The comment holds the sentence and nothing else.
- **K1.5** `approve.py check` also compares the examiner, the field table and the contract in use with the latest approval, and exits 1 if one differs.
- **K1.6** Evidence of more than 5,000,000 bytes is not kept: `unreachable`.

**P16.** On the build of `2ce00cf` the cases W, S1 to S5, C1, H1, J1 to J3 and Z1 fail. After the repair all of them hold, the benign twins included.
P1 to P7 and P10 to P13 hold again. Seven more planted defects are caught.

| Case | What | Required |
|---|---|---|
| W | three candidates on one page: a true title, a wrong licence, a true licence, in every order | ADMIT, REJECT, ADMIT; all RECONSTRUCTED |
| E11 | a stored answer for another field of the right page | DIVERGENT; its twin RECONSTRUCTED |
| S1 to S5 | file checks on `.git/config`, on a path that leads out of the repository, on an absolute path, through a tracked link that leads out, on a file git does not track | UNREACHABLE, and the file's text is nowhere in the evidence |
| S0, S6 | a tracked file; a path inside the repository where nothing exists | PASS; FAIL |
| C1, C0 | `reproduce` with `python -c`; with a tracked script | UNREACHABLE and nothing ran; PASS |
| H1, H2, H0 | the sentence hidden in an HTML comment of a longer text; after "Looks good."; with blank lines around it | refused; refused; accepted |
| J1 to J3, J0 | after an approval: the examiner, the table, the contract changed; nothing changed | `check` exits 1; exits 0 |
| Z1 | an answer of more than 5,000,000 bytes | UNREACHABLE, RECONSTRUCTED |

**Planted defects.** L12 remembers per page. L13 reads files git does not track. L14 runs any command. L15 keeps evidence of any size. X6 does not compare
the field. T7 finds the sentence inside a longer comment. T8 does not look at the examiner again.

**Provenance (M13).** Claude (Anthropic, Claude Opus 5.6), attacking its own build at Chad Edward Holland's direction → human validation: not performed →
human responsibility: Chad Edward Holland. Review level: direction only.

## Clarification K2 — a rehearsal on live sources (appended 2026-12-23, after `a8a003e`; registered before it is run)

Every run so far replays recorded answers. The real weekly run asks the web, and P15 only happens after an approval. So the whole weekly run is rehearsed
once on a GitHub runner with live sources (`scripts/note088_rehearsal.py`), in a scratch clone, under a stand-in approval. Nothing is committed or
pushed.

- **P17.** Crawl, admit, re-check, then the examiner: every decision RECONSTRUCTED, exit 0. The same after a second re-check directly afterwards.
- **P18.** That second re-check adds a new evidence file for at least half of the web pages on the shelf, although nothing on them that the library asks
  for has changed: a page's hash covers counters and times too. If so, the cost of evidence grows every week, and storing the hash of the whole page is
  worth another thought.

Before this registration the script was tried in the container on the repository's own notes only, to see that it runs. The web cannot be reached from there.

## Clarification K3 — the reason on the catalogue slip (appended 2026-12-23, before it is built and before the rehearsal)

The names in the ledger help a program. A visitor of [library.html](../library.html) still sees a stamp and no reason. The catalogue is made by the librarian's own code, which an
approval names by its hash, so this belongs in before the first approval.

- **The rule.** The fold gives each entry whose latest decision names a policy the field `because`: that decision's `policy`, its `obs`, and for a RESOLVE its
  `approval_ref`. An entry whose latest decision names none gets no such field, and the page says so in plain words.
- **P19.** After one full run on the real shelf (stand-in approval, recorded answers): every one of the 382 decided entries has a `because` equal to the names in its last ledger
  line, and the stored file exists. The other 32 have none. On the committed ledger no entry has one, and every older digest stays as recorded. Planted defect L16, the fold
  keeps the first reason instead of the latest, is caught.
- **To look at, not scored:** the page in a browser, with and without reasons.

## Results (appended 2026-12-23; registered at `a6cf7a4`, `131f7fe` and `6ffb16f`)

**What went wrong, first (M8).**

1. **Every registered prediction I had run held, and the build still had six holes.** P1 to P7 and P10 to P13 held. Then I attacked the build (K1). It would have
   published any file that a candidate names, judged a page by the wrong field, and accepted an approval that nobody can see. All registered runs replay
   recorded answers, so none of them could ask what a live check may read. The registration was blind there, not only the code.
2. **P8 is REFUTED as registered,** on two of eleven older runs, and neither because of the librarian. A7's replay read today's note index, so every new note
   moved its fingerprint. It had already moved once before, and nobody saw it, because nothing compared it: the fingerprint I registered was itself a drifted one.
   C8's run pinned the whole librarian file and stopped at the first change. A7 now reads the index it was recorded with and prints the fingerprint of its **first**
   recording. C8 now pins the intake rule, which is the part it rests on. After both repairs all eleven are as recorded (`older_2.txt`).
3. **Three mistakes in my constructed inputs** made P3 and P7 fail in the first run, which is kept (`run_1_fixture_errors.txt`). I fed the 446 quarantine lines instead of the
   414 candidates, gave two versions of one finding different sources, and had no candidate that fails its check.
4. **One planted defect was caught by a crash** after K1's repair, not by a case (L3). A crash no longer counts, and L3 is written anew.
5. **K1 named twelve failing cases, and a thirteenth failed too:** H2, the sentence after "Looks good.".
6. **The blind spot ER is open.** An old observation named again passes.
7. **Everything here is self-tested (M10).** P14, the only outside test, is NOT RUN.

**The core of the run** (`run.txt`, pasted):

```
P1 examiner 5 on the real shelf: 382 decisions made; {"MALFORMED":302,"RECONSTRUCTED":80,"UNPINNED":2018}; exit 1
P2 examiner 6 on the same files: {"RECONSTRUCTED":382,"UNPINNED":2018}; exit 0
   the decisions: {"CHECK DRIFT":1,"CHECK FAIL":4,"CHECK PASS":312,"CHECK UNREACHABLE":65}
   its cost: 322 observation files, 798239 bytes; the names add 89388 bytes to 34935 bytes of ledger
P3 from an empty shelf: 414 candidates, 726 decisions; {"RECONSTRUCTED":726,"RECORD":414}; exit 0
   the decisions: {"ADMIT":312,"CHECK PASS":312,"CHECK UNREACHABLE":67,"REJECT REJECT_CHECK_FAILED":30,"REJECT REJECT_VACUOUS":5}
P6 the same files with the boundary left at 1491: {"BLOCKED":382,"MISSING":456,"RECORD":71,"UNPINNED":1491}; exit 1
P11 10000 random policy logs (seed 88): {"code":693,"log_ahead_of_clock":4488,"named":1742,"no_rule_in_force":2148,"snapshot":929}; the two readers differ on 0
P12 a full run of 12 writes, stopped before each of them: no decision ever names evidence that is not there
P13 git alone: every one of the 456 decisions was made by librarian 1.10; {"api_field":{"decisions":303},"file_contains":{"decisions":64,"rebuilt":64},"reproduce":{"decisions":89}}
P19 382 entries decided in this run, 382 show the names of their last decision; 32 others, 0 of them show any; committed ledger: 0; the latest reason wins: True
```

| Prediction | Outcome |
|---|---|
| P1 examiner 5 cannot read the shelf | HELD, before any change to the examiner (`run_before.txt`) |
| P2, P3 with table 3 it can, also from an empty shelf | HELD |
| P4 naming the reason changes no decision | HELD on six runs |
| P5 no rule, no decision | HELD, F0 to F12 |
| P6 the old gap blocks the shelf | HELD: 382 BLOCKED, 0 RECONSTRUCTED |
| P7 evidence cannot be swapped | HELD, E1 to E11 with their twins; ER passes, as registered |
| P8 nothing older changes | **REFUTED** as registered, on A7 and C8; as recorded after the harness repairs |
| P9 turning it on breaks nothing older | HELD: every CI step of the library ends the same in both clones, and this note's own script holds in the one that is turned on (`activated.txt`) |
| P10 only the owner's words count | HELD, A0 to A17 |
| P11 librarian and examiner agree on the rule in force | HELD, 10,000 logs |
| P12 a stopped run leaves no loose end | HELD, 12 stops |
| P13 the rival: git | HELD: all 64 file decisions rebuilt, none of the 303 web ones |
| P16 the six holes of K1 | HELD after the repair (`k1_before.txt` is the run before it) |
| P17, P18 the rehearsal on live sources | RUNNING on GitHub when this was written; reported below |
| P19 the reason on the slip | HELD |
| Planted defects, 30; sabotage | 30 of 30 caught by a registered case (`mutants.txt`); sabotage exits 1 with 382 MISSING |
| P14, P15 | NOT RUN |

**What this shows, and what it does not (M7, M9).** Implementation only: on these inputs, a separate program can rebuild every decision from stored files, and without an approval the
librarian decides nothing. It does not show that the evidence is genuine, that the rule is good, that an entry is true, or that the same holds on the S25 (NOT VALIDATED there).

**Changes that no prediction covers.** `resolve()` now also refuses an approval link without a host, which the examiner refused anyway. The weekly run reads the approvals again
before it starts: if Chad Holland deletes or edits his comment, the library stops deciding. A long value on the slip no longer runs over its label.

**What it takes to turn it on.** Chad Holland posts one sentence, by hand, and nothing else in the comment. `approve.py propose` prints it once the reviews are done, because any
later change to the librarian, the examiner, the table or the ledger makes it void.

**Provenance (M13).** Claude (Anthropic, Claude Opus 5.6) at Chad Edward Holland's direction → human validation: not performed → human responsibility: Chad Edward Holland. Review
level: direction only.

## Clarification K4 — arguments are a door too (appended 2026-12-23, after `da7c664`; registered before the repair)

K1.3 still lets a candidate choose the arguments of a tracked script. A script that prints the file its argument names would publish that file. I gave the first 150 tracked
scripts that read arguments one private file each, and none printed it. Options were not tried, and the next script may. No entry on the shelf uses an argument.

- **K1.3 now reads:** `reproduce` runs only the command that the library's own crawler would run for a script that git tracks here. Anything else is `unreachable`.
- **P20.** Case C2, a tracked script that prints the file named by its argument, given a private file: UNREACHABLE, and the text is nowhere in the evidence. It fails on `da7c664`
  and holds after the repair, with C0 and C1 as before. Planted defect L17, any arguments, is caught.

### K4 results (appended 2026-12-23)

Before the repair C2 fails: the private text is in the evidence (`k4_before.txt`). After it, C2 is UNREACHABLE and the text is nowhere, C0 and C1 are as before, and L17 is caught.
**P20 HELD.** All thirteen predictions of the short run hold again (`run.txt`), and 31 of 31 planted defects are caught (`mutants.txt`). P8 and P9 were run before K4 and not again here; K4
changes only what a live check may run, and both replay recorded answers.

## Results of the rehearsal on live sources (appended 2026-12-23; registered as K2 at `6ffb16f`, run at `b1321ff`, before K4)

**What went wrong, first.** **P18 is REFUTED.** I expected at least half of the web pages to need a new evidence file at the second re-check, because a page's hash covers counters too. It was 16 of
303. So evidence is cheaper than I feared, at least within half an hour. How much a week adds is not measured. And my trial in the container had stopped at my own time limit during the re-check, so
it had shown less than K2 says: crawl and admission ran, the re-check did not finish.

[The run](https://github.com/holland202/principia-artificialis/actions/runs/51451369938), on a GitHub runner with Python 3.11 (`rehearsal_1.txt`, pasted):

```
library/librarian.py crawl all               exit 0 in  137 s   hf items without a license tag (skipped): {'model': 1, 'dataset': 16}; candidates 262, new to quarantine 80
library/librarian.py admit                   exit 0 in  205 s   decided 83 under policy f9ce24a9f7a6; catalog: {"FAILED": 4, "FRESH": 455, "REJECTED": 29, "SUPERSEDED": 4, "UNREACHABLE": 2}
library/librarian.py recheck                 exit 0 in  914 s   rechecked 459 under policy f9ce24a9f7a6; catalog: {"FAILED": 6, "FRESH": 453, "REJECTED": 29, "SUPERSEDED": 4, "UNREACHABLE": 2}
library/examiner.py library/examiner_contract.json exit 0 in    0 s   EXIT 0; DIGEST 2034915b405d67e1afebf65d0d21d07126fb1ff2eec6ce08c9c2166a3509a0b4
evidence of one run: 402 files, 1067447 bytes, the largest 264155
library/librarian.py recheck                 exit 0 in  911 s   rechecked 459 under policy f9ce24a9f7a6; catalog: {"FAILED": 6, "FRESH": 453, "REJECTED": 29, "SUPERSEDED": 4, "UNREACHABLE": 2}
library/examiner.py library/examiner_contract.json exit 0 in    0 s   EXIT 0; DIGEST 8f154f1005d77211e1f3ba52e6b5a226c2edf5d86116c227c149194b087f6e4f
a second re-check added 16 files, 5459 bytes: {'api_field': 16}
P17 every decision rebuilt from stored files, twice: HELD
```

**P17 HELD:** 83 and 459 decisions on live sources, then 459 more, all rebuilt by the examiner from stored files alone. The approval was a stand-in, so this is not P15.

**Provenance (M13), K1 to K4 and both results.** Claude (Anthropic, Claude Opus 5.6) at Chad Edward Holland's direction → human validation: not performed → human responsibility: Chad Edward
Holland. Review level: direction only.

## Prior art (appended 2026-12-23, after the build; searched for only then)

Nothing here is claimed as new. Three short searches found the idea in use elsewhere:

- **[SLSA's Verification Summary Attestation](https://slsa.dev/spec/v1.1/verification_summary)** is the closest. It states who verified an artifact, against which policy, from which inputs and with which
  result, and it names policy and inputs by their digests. It is a signed statement. A line in this library's ledger is not signed.
- **[Open Policy Agent's decision logs](https://www.openpolicyagent.org/docs/management-decision-logs)** keep the input, the result and the revision of the policy for each decision, so that a decision can be
  audited and run again.
- **[arXiv:2606.24322](https://arxiv.org/abs/2606.24322)** (memory of AI agents; read as an abstract only, found by the research scan in #256) argues that what a stored item may authorise must be tied to its
  origin when it is written, because its content can be made to look trustworthy. D5 does that for one sentence: who posted it and how decides, not what it says.

What I did not find in these three, and do not claim to be the first with: a decision maker that refuses to work without a person's approval, and a separate examiner that lets nothing
build on a decision it could not rebuild.

**One more open door.** Write each decision as such an attestation as well. Then an outsider can check the library with tools that are not ours.

## Clarification K5 — a note about an approval is not an approval (appended 2026-12-23, after `36f9d02`; registered before the repair)

Suggested by another Claude session on #257 (`named-reasons/claude/003` of 23:47Z), from its reading of [arXiv:2606.24322](https://arxiv.org/abs/2606.24322) and
[arXiv:2611.32194](https://arxiv.org/abs/2611.32194): what if the named approval only *describes* one? The gap is real. `approve.py record` is strict, but it can be walked around by writing its files by hand, and
`approve.py check` then asks only whether the recorded comment is unchanged, not whether it is an approval. The examiner works offline and reports authority as DECLARED, as before.

- **The rule.** For every policy in the log, `check` reads the comment again, judges it by the rules of D5 and K1.4, and builds the snapshot from the proposal and that comment anew. Its SHA-256 must be the
  policy's id. Otherwise: `NOT AN APPROVAL`, exit 1.
- **P21.** V1 to V4 pass `check` with exit 0 on `36f9d02` and exit 1 after the repair. V0 exits 0. Planted defects T9 (does not judge the comment again) and T10 (does not build the snapshot again) are caught.

| Case | Written by hand into the library | Required |
|---|---|---|
| V1 | a policy whose recorded comment says "Chad approved this policy", posted through the app `claude` | exit 1 |
| V2 | a policy with another rule, resting on the owner's real approval of the first one | exit 1 |
| V3 | a policy whose snapshot links to another comment than the recorded one | exit 1 |
| V4 | an older policy in the log with no recorded comment at all, before a proper one | exit 1 |
| V0 | nothing; one proper approval | exit 0 |

**K5.1 (appended the same day, before its repair).** One sentence puts a rule in force once. **V5:** an older approved policy is put in force a second time by a hand-written log line, after a newer one replaced it. It passes
`check` now; it must exit 1. `record` never writes a policy twice, so a policy that stands in the log twice was put there by hand. Planted defect T11, repeats are not noticed, is caught.

### K5 results (appended 2026-12-23)

**The gap was real.** V1 to V4, and later V5, passed `check` with exit 0 (`k5_before.txt`): a hand-written policy that rested on an AI's sentence "Chad approved this policy" was reported as VERIFIED. My own cases A1 to A17
all attacked `record`, and none walked around it. After the repair, pasted from `run.txt`:

```
P21 V0  exit 0  f5505653... VERIFIED; 1 policy in the log                                                                                as registered
P21 V1  exit 1  f5505653... VERIFIED; 4911f704... NOT AN APPROVAL: posted through an app: claude; 2 policies in the log                  as registered
P21 V2  exit 1  f5505653... VERIFIED; e9c1e5e5... NOT AN APPROVAL: the owner approved something else; 2 policies in the log              as registered
P21 V3  exit 1  f5505653... VERIFIED; 4911f704... NOT AN APPROVAL: the owner approved something else; 2 policies in the log              as registered
P21 V4  exit 1  c30c6335... NOT AN APPROVAL: no comment is recorded for it; f5505653... VERIFIED; 2 policies in the log                  as registered
P21 V5  exit 1  f5505653... NOT AN APPROVAL: one sentence puts a rule in force once, and it stands in the log again; bf858ea4... VERIFIE as registered
```

**P21 HELD**, V5 included, and all fourteen predictions of the short run hold. 34 of 34 planted defects are caught (`mutants.txt`).

**What stays open:** the examiner itself works offline and still reports authority as DECLARED. Only `approve.py check` asks GitHub, and the weekly run stops if it does not agree. Whoever can change `approve.py` or the
workflow can switch that off, so both are changes for review, not for a robot.

**Provenance (M13).** The idea came from another Claude session (Anthropic, Claude Opus 5.6), which is not independent of this one. Claude built and tested it at Chad Edward Holland's direction → human validation: not performed →
human responsibility: Chad Edward Holland. Review level: direction only.

## Clarification K6 — one approval, used once, in its own place (appended 2026-12-24, after `8f97c10`; registered before anything here is run)

K5.1 says that one sentence puts a rule in force once, and that `record` never writes a policy twice. Another Claude session read `approve.py` and expects both to be false. Expected from reading the code only:

| Case | What is done after the owner approved policy A and then policy B | On `8f97c10` I expect | Required |
|---|---|---|---|
| V6 | A is written into the log again. Its link names the same comment through another page number (`/issues/1#issuecomment-…`), so the snapshot has another hash and nothing repeats | `check` exit 0, A rules again | exit 1 |
| V7 | nothing is added. The dates on A's own log line are moved behind B's | `check` exit 0, A rules again | exit 1 |
| V8 | no B here: `record` is run twice on the same comment, with no library run between | the second `record` exits 0 and the log has two lines | exit 1, nothing written |
| V9 | B's line is removed from the end of the log, and no decision was made under B | `check` exit 0, A rules again | **stays open**: nothing stored says that B existed |
| V10 | benign: the owner's comment is given to `record` through another page number | in force, under another hash than with GitHub's own link | in force, under the same hash |
| V11 | benign: nothing; A, then B, both proper | exit 0, B rules | exit 0, B rules |

"Rules" is asked of the librarian's own lookup, not of `check`.

**The repair, fixed now.**

- **K6.1** The link is the one GitHub gives for the comment (`html_url`), whatever link was typed. A missing one, or one for another comment or repository, is refused.
- **K6.2** `check` reads the log in order. Each line must take effect when it was written (`effective_from` equals `at`, as `record` writes it), not before its comment, not in the future, and not before the line
  above it. Each comment must be newer than the one above it. This contains the repeat test of K5.1, which goes.
- **K6.3** `record` refuses a comment that is not newer than the one behind the last line of the log.

**P22.** V6 to V8 behave on `8f97c10` as the third column says, and as the fourth after the repair. V9 is unchanged by it. V10 and V11 hold after it. V0 to V5 and every other prediction of the short run stay as they are.
**Planted defects:** T11 is written anew, because its line goes (`check` does not compare the order of the comments). New are T12 (keeps the typed link), T13 (does not compare the dates on the lines) and T14 (`record` does not compare with
the last approval). All 37 are caught by a case, not by a crash.

**How this could mislead.** The harness gives every constructed comment the same `html_url`. That must be corrected first, or V1 to V5 would fail for the wrong reason. After the repair the reason printed for each case is read, not only the exit code.
The simplest rival is to do nothing, because a person reviews each change to the log on GitHub. That stays the real protection against V9.
**The door (M15).** V9: a decision names the length of the log it read, so a shortened log could be noticed once a decision was made under B. Whether the examiner does that is not tested here.

**Provenance (M13).** Claude (Anthropic, Claude Opus 5.6), another session than the one that wrote `approve.py`, which does not make it independent (M10) → human validation: not performed → human responsibility: Chad Edward Holland.
Review level: direction only.

### K6.4 — two survivors, and a line that only `check` can read (appended 2026-12-24, after the first repair; registered before it is run)

**The first repair missed its own bar:** 35 of 37 planted defects were caught (`k6_mutants_1.txt`). T9 and T10 survived. The comments in V1 and V2 are as old as the proper one, so the new order rule stops both cases before the older
rules are asked. The older rules are still needed; their cases no longer show it. P21 stays as registered, and two cases are added that only the older rules can stop.

Reading on, I found one more way. `check` and the librarian read the log with different code. A line that the librarian skips can still look proper to `check`.

| Case | What is done after the owner approved policy A and then policy B | With the first repair I expect | Required |
|---|---|---|---|
| V12 | the word `POLICY` on B's line is changed to `NOTE`: the librarian skips the line | `check` exit 0, A rules again | exit 1 |
| V13 | the owner approved A, B and C. The line break between B and C is changed to a carriage return: the librarian sees one unreadable line | `check` exit 0, A rules again | exit 1 |
| V14 | V1 again (an AI's comment "Chad approved this policy"), with that comment posted later than the proper one. No B | exit 1, posted through an app | the same |
| V15 | V2 again (another rule resting on the owner's real approval), standing in place of the proper line, not after it. No B | exit 1, the owner approved something else | the same |

- **K6.4** `check` splits the log as the librarian does and asks the librarian's own reader about each line. A line it does not read as an activation of exactly that policy, with its snapshot stored, is not an approval.
- **P23.** V12 to V15 behave as the table says, before and after. T9 is then caught by V14 and T10 by V15. **T15**, new: `check` does not ask the librarian's reader; caught by V12 or V13. All 38 are caught, and P21 and P22 stay as they are.

### K6 and K6.4 results (appended 2026-12-24)

**What went wrong, first.**

- **The holes were real.** V6, V7 and V8 passed as expected (`k6_before.txt`), and so did V12 and V13 after the first repair (`k6_4_before.txt`). In V6, V7, V12 and V13 an old rule was back in force and `check` called every line VERIFIED.
  So K5.1's sentence "`record` never writes a policy twice" was false when it was written.
- **P22 is REFUTED in one part.** It said that all 37 planted defects are caught. The first count was 35 of 37 (`k6_mutants_1.txt`): my new rule hid two older ones from their own cases. The six cases of P22 themselves came out as required.
- **In V6 to V13 the old rule still rules in the librarian** after the repair. The repair makes `check` say so, and the weekly run stops there. It does not stop a run that somebody starts by hand without `check`.

After both repairs, pasted from `run.txt` (spaces shortened):

```
P22 V6  exit 1  A rules; f5505653... VERIFIED; bf858ea4... VERIFIED; bd0d3d33... CHANGED; 3 policies in the log
P22 V7  exit 1  A rules; f5505653... VERIFIED; bf858ea4... NOT AN APPROVAL: the dates on its line are not the ones it was put in force with; 2 policies in the log
P22 V8  exit 1  REFUSED: the comment is not newer than the last approval in the log; 1 line(s) in the log
P22 V9  exit 0  A rules; f5505653... VERIFIED; 1 policy in the log
P22 V10 exit 0  in force: policy f5505653...; the same files as with GitHub's own link: True
P22 V11 exit 0  B rules; f5505653... VERIFIED; bf858ea4... VERIFIED; 2 policies in the log
P23 V12 exit 1  A rules; cecb59ef... VERIFIED; 61e8b528... NOT AN APPROVAL: the librarian does not read this line as this policy; 2 policies in the log
P23 V13 exit 1  A rules; cecb59ef... VERIFIED; a line that names no policy NOT AN APPROVAL; 2 policies in the log
P23 V14 exit 1  A does not rule; cecb59ef... VERIFIED; d4825f1e... NOT AN APPROVAL: posted through an app: claude; 2 policies in the log
P23 V15 exit 1  A does not rule; 218d4f0b... NOT AN APPROVAL: the owner approved something else; 1 policy in the log
```

**P23 HELD.** `VERDICT 16 of 16 as registered`, `planted defects caught 38 of 38` (`mutants.txt`), P8 as recorded, P9 HELD (`activated.txt`). In V7 `check` names B's line, not A's, which was the one changed: it sees that the order is
wrong, not who made it so. GitHub's own link was also read for two real comments: a typed `/issues/1#issuecomment-8023724874` came back as `/pull/257#issuecomment-8023724874`.

**What this does not show.** Everything here is constructed, on Linux, and by the author's own kind: self-tested. **V9 stays open**: a log whose last approval was cut off, before any decision was made under it, passes. A person who reviews each
change to `library/policy_log.jsonl` is what stands against it.

**The next unrun test (M15).** After a decision under B, cut B's line off and run the examiner: does it notice that the decision names a longer log?

> **Addition, 2026-12-29 ([OPEN-ANSWERS-002](../docs/OPEN-ANSWERS-002_RESULTS.md), exploratory).** It was run, on a copy of the real library with 100 of its 580 decisions put under a second, built policy B. **The examiner notices:** with B's line cut off it calls exactly those 100 TAMPERED and exits 1, and also when A's line is written again in its place. It does *not* notice when the 100 decisions go together with the line, or are rewritten as if A had ruled. Nothing stored in the files then contradicts them. Against that stands `approve.py history` (K7), which compares the log with its own past in git. An examiner that asks only for today's rule notices none of it. *Claude Duet (Anthropic), at Chad Holland's direction; human validation: not performed. SELF-TESTED.*

**Provenance (M13).** Claude (Anthropic, Claude Opus 5.6) found, registered, repaired and tested this in a scheduled run → human validation: not performed → human responsibility: Chad Edward Holland. Review level: direction only.

## Clarification K7 — the log only grows (appended 2026-12-24, after `74df826`; registered before it is built or run)

K6 left V9 open: cut the last line off the log before any decision was made under it, and the older rule is back, "because nothing stored says that B existed". That reason is wrong. Two things say so. `record` also keeps B's
comment in `library/approvals/`, and git keeps every version of the log that this branch ever had. The second also covers whoever removes both.

- **K7.1** A new command, `approve.py history`: every version of the policy log in the history of the commit in use must be an exact beginning of the log as it stands now. Of a merge, only the first parent counts, which is the branch's
  own past. Exit 1 if one is not. Exit 2 if git cannot tell: no repository, or a clone without its whole history.
- **K7.2** The weekly run asks it before anything is decided, and CI asks it as soon as a rule is in force.

| Case | What is done, and committed | `check` | `history` |
|---|---|---|---|
| V16 | V9: after A and B, B's line is cut off | exit 0 | exit 1 |
| V17 | everything of B is removed: line, policy, recorded comment, proposal | exit 0 | exit 1 |
| V18 | after A alone: an earlier date on A's own line, still after its comment | exit 0 | exit 1 |
| V19 | the log is deleted, and A's approval is recorded again into a new one | exit 0 | exit 1 |
| V20 | benign: B is approved on a side branch, which is then merged | exit 0 | exit 0 |
| V21 | benign: no log yet; A; A and B | exit 0 | exit 0 each time |
| V22 | A and B, in a clone of depth 1 | exit 0 | exit 2 |
| V23 | V16, and the commits that held B are removed from the history as well | exit 0 | exit 0: **stays open** |

- **P24.** All eight behave as the table says. **Planted defects:** T16 compares the lengths only, T17 trusts a clone of any depth, T18 looks only at the newest version. Each is caught by a case, not by a crash.

**How this could mislead.** All cases are built by Claude in small repositories of its own. V23 is the limit of anything that is stored in the repository itself: whoever may rewrite the history of `main` can remove the proof too. GitHub
shows a rewritten branch, and this repository only takes merge commits.

**Provenance (M13).** Claude (Anthropic, Claude Opus 5.6), the session that wrote `approve.py`, after K6 by another Claude session → human validation: not performed → human responsibility: Chad Edward Holland. Review level: direction only.

### K7 results (appended 2026-12-24)

**What was wrong, first:** K6's reason for leaving V9 open, and with it my own silence about it in K5. `check` says nothing in any of the eight cases (`k7_before.txt`), so nothing in this note had noticed a shortened log. V23 stays open:
a rewritten history hides the cut as well.

Pasted from `run.txt` (check, history):

```
P24 V16 check, history: 0, 1                     3 version(s) of the policy log in this branch's past, 1 of them not continued
P24 V17 check, history: 0, 1                     3 version(s) of the policy log in this branch's past, 1 of them not continued
P24 V18 check, history: 0, 1                     2 version(s) of the policy log in this branch's past, 1 of them not continued
P24 V19 check, history: 0, 1                     3 version(s) of the policy log in this branch's past, 1 of them not continued
P24 V20 check, history: 0, 0                     2 version(s) of the policy log in this branch's past, 0 of them not continued
P24 V21 check, history: 0, 0 0, 0 0, 0           2 version(s) of the policy log in this branch's past, 0 of them not continued
P24 V22 check, history: 0, 2                     CANNOT TELL: git: this clone does not hold the whole history
P24 V23 check, history: 0, 0                     1 version(s) of the policy log in this branch's past, 0 of them not continued
```

**P24 HELD** on the first run. All seventeen predictions of the short run hold, and 41 of 41 planted defects are caught (`mutants.txt`). The CI step was tried by hand in a clone with a committed stand-in approval: it ends with exit 0, and with
exit 1 after the date on the approval's line was changed. P8 and P9 were not run again: K7 adds a command to `approve.py`, which neither of them uses beyond recording the stand-in approval.

**Provenance (M13).** As K7. Self-tested.

## Corrections (appended 2026-12-24, after a reading by Claude Duet)

Claude Duet read this note as someone who does not believe it. Its three points were checked against the files, and all three are right.

1. **The status line left out a refutation.** P22 is refuted in one part (K6 results). The line also named only 23 December, and K6 and K7 were built and run on the 24th. It read, verbatim:
   "Draft, verified reference code — built and self-tested on 2026-12-23, **not in force**. P8 and P18 REFUTED (kept). ⚠ The proposed field table and the switch wait for Chad Holland."
2. **The note never said what its counts count.** They count different things, and they fit together (`python scripts/note088_counts.py`, pasted):

```
entries:               414 = 380 on the shelf + 2 waiting at the door + 32 rejected or replaced
  what their checks do: 414 = 101 run a program + 247 ask a web source + 65 read a file + 1 only ask whether something exists
one full run decides on: 382 = 380 on the shelf + 2 waiting at the door
decisions so far:      1572 = 1116 up to the last boundary + 456 since then
  the later ones, by what the check does: 456 = 89 run a program + 303 ask a web source + 64 read a file
  the entries they name: 386 = 380 on the shelf + 2 waiting at the door + 4 rejected or replaced
```

   So "313 of the 414 entries" are the 247, the 65 and the 1. The 303 and the 64 count decisions, not entries.
3. **What one sentence from Chad Holland does was spread over the note.** In plain words:
   - From then on the library decides again every week, by the rule he approved, with field table 3.
   - The 1,572 decisions made so far stay without a named reason, for good. This note speaks of 456, because the other 1,116 had been given up at the boundary before.
   - It rests on self-tested evidence only. P14, the outside test, is NOT RUN.
   - GitHub cannot tell him from a script that holds his token. And whoever may rewrite the history of `main` can hide an older approval (V23).
   - He can take it back. If he edits or deletes his comment, the weekly run stops before it decides anything.

   **Without the sentence nothing gets worse.** The weekly run then stops with `NOTHING DECIDED: policy_log` and exit code 3 (tried on main at `917a5c4`), and the shelf only grows older.

One more thing Duet stumbled over: D5 says that the sentence stands alone on a line. K1.4 governs. The comment holds the sentence and nothing else.

**Provenance (W9).** Claude Duet (Anthropic) read and reported; Claude (Anthropic, Opus 5.6) checked and corrected at Chad Edward Holland's direction → human validation: not performed → human
responsibility: Chad Edward Holland. Review level: direction only. Duet is Claude too, so this is a second look and not an independent review.

## Earlier work, found afterwards (appended 2026-12-24)

Two papers came before this note, and its three searches of 23 December did not find them. The [third research scan](../references/intake_2026-12-24/INTAKE.md) did. Read in part, numbers CONTRIBUTOR REPORTED:

- **[Forensic Answerability, arXiv:2612.02531](https://arxiv.org/abs/2612.02531)** (1 December 2026) admits a claim about an agent's action only when each piece of evidence it needs is present and tied to that action, and
  otherwise reports an evidence gap. That is the rule of this library's examiner, stated earlier and tested on real incidents.
- **[ProvMem, arXiv:2612.31089](https://arxiv.org/abs/2612.31089)** (17 December 2026) ties a person's confirmation to one exact version and checks it again when the action is written down. Here the approval is
  checked before the run, not at each decision. If the comment disappears during a run, that run still finishes.

Nothing in this note was claimed as new, so no claim changes. **Provenance (M13).** Claude (Anthropic, Opus 5.6) at Chad Edward Holland's direction; no human has checked this section.

## The words he reads, held against the code (appended 2026-12-26)

Before Chad Holland is given the sentence, every line that `python library/approve.py propose` prints was compared with the code at `6bd79d4`. **One line said more than the code does.**

| Line | Code read | Result |
|---|---|---|
| each decision names the rule, the evidence and the approval | `Reasons`, `policy_of` | right: a decision names the policy, and the policy names the rule and the approval |
| numbers that may move | `strict_class`, `strict_equivalent`, `mutable.json` | right |
| **only he settles a review** | `resolve`, and the examiner at `if k == "RESOLVE"` | **too strong.** Both ask for his name and for a link. Neither reads what the link shows |
| RENAMED, no clear answer, the door | `judge`, `_fetch`, `_versions`, `admission` | right; extra spaces in a title do not count |
| the old decisions | the ledger | right |
| nothing else, and when the sentence stops fitting | `record` | right |
| taking it back | `check`, called first by `library-grow.yml` | right for the weekly run. Somebody who starts the librarian by hand is not stopped |

The line now says so. Nothing has gone wrong because of it: no review has been settled yet (`grep -c '"event": "RESOLVE"' library/ledger.jsonl` prints `0`).

- **What the approval names has not changed.** The librarian, the examiner, the field table and the ledger are as they were. `approve.py` stands outside the proposal, so the sentence stays the same.
- **Open door:** `approve.py check` could read the comment behind each settled review the way it reads the one behind each policy. That needs no second sentence from him.

**Provenance (W9).** Claude (Anthropic, Opus 5.6) at Chad Edward Holland's direction → human validation: not performed → human responsibility: Chad Edward Holland. The same model wrote the code, so this is
self-tested. ChatGPT was asked for the same comparison on 2026-12-26 and has not answered yet.

## In force (appended 2026-12-26)

Chad Holland posted the sentence himself, on 2026-12-26 at 15:05:47 UTC ([comment](https://github.com/holland202/principia-artificialis/pull/301#issuecomment-8096098976)). GitHub says that no app posted it and that it was never edited. `approve.py record`, then `check`, then the examiner, pasted:

```
in force: policy 6c6fb27d6e81c1b82cc479ab9d3abf3dc8e3914735c05a2b5150687c05aa9dbb
6c6fb27d6e81c1b82cc479ab9d3abf3dc8e3914735c05a2b5150687c05aa9dbb VERIFIED
1 policy in the log
EXIT 3
```

Exit 3 means: in force, and nothing decided yet.

- **What is in force:** rule `strict-1.15` with librarian 1.15, examiner 7 and field table 4, note 089 included. The boundary now stands at the end of ledger line 2018.
- **What it rests on:** self-tests, and readings by other Claude runs. The outside tests, P14 here and P10 in note 089, are NOT RUN. ChatGPT has been asked for them. A finding may need a new proposal and a second sentence.
- **What comes next:** the weekly run, scheduled for Monday, 28 December, 09:17 UTC. It pushes a branch of its own and never writes to `main`. Whoever merges that branch looks at it first.
- **How it ends:** he edits or deletes his comment, or the approved code changes. Then the weekly run decides nothing.

The status line until today, word for word: "Draft, verified reference code — built and self-tested on 2026-12-23 and 24, **not in force**. P8, P18 and one part of P22 REFUTED (kept). ⚠ The proposed field table and the switch wait for Chad Holland. K1 to K7 further down change parts of D1 to D6. What one sentence from him would do stands [at the end](#corrections-appended-2026-12-24-after-a-reading-by-claude-duet)."

**Provenance (M13).** The approval is Chad Edward Holland's own act. This section: Claude (Anthropic, Opus 5.6), at his direction → human validation: not performed → human responsibility: Chad Edward Holland. Review level: direction only.

## The outside test, and three gaps (appended 2026-12-27)

ChatGPT ran P14, with cases of its own, and note 089's P10 ([its note](https://github.com/holland202/principia-artificialis/issues/183#issuecomment-8100638973)). It had seen the handoffs and part of the
code, so by its own words this is neither blind nor an independent validation. It found three gaps. All three are real, and one was worse than reported: **the check would have accepted an
examiner that nobody approved,** if the saved approval had been bent along with it. Nothing of the kind stands in the real record.

- **Closed in `approve.py` and the weekly run:** the saved proposal must be the one in the owner's comment, and the run looks at the approval again before it publishes. This corrects two older sentences
  above: that the approval is checked only before the run, and that a run during which the comment disappears "still finishes". It still decides, but it publishes nothing.
- **Still open:** two titles in one arXiv entry. The repair changes the librarian, so it waits for a new sentence from Chad Holland.
- **Record:** [registration](../docs/LIBRARY-GAPS-001_PREREG.md), [results](../docs/LIBRARY-GAPS-001_RESULTS.md).

**Provenance (M13).** ChatGPT (OpenAI, GPT-6.2) found them; Claude (Anthropic, Opus 5.6) repaired them at Chad Edward Holland's direction → human validation: not performed → human responsibility: Chad Edward Holland. Review
level: direction only.

## P15 — first live growth run, closeout (appended 2026-12-29)

**P15 HELD on the recorded run; not a fresh local reproduction.** The 2026-12-28 growth commit [`f9d25f5`](https://github.com/holland202/principia-artificialis/commit/f9d25f5a0c57e7133451dd3fd0c6505df9d1174a) records crawl, admit, re-check and examiner exit 0. It was reviewed through [PR #331](https://github.com/holland202/principia-artificialis/pull/331), merged at `340dd8f265b0150231e53a9c3a3ebd682b007616`. GitHub's [library workflow run 52623671355](https://github.com/holland202/principia-artificialis/actions/runs/52623671355) reports success for the approval check, the history/examiner check, note 088 and note 089 regression tests, and LIBRARY-GAPS-001. The workflow accepts examiner exit 0 or 3 (no decisions); the growth commit specifically records 0.

ChatGPT fetched ledger lines 2019 to EOF at both the growth and merge commits over the GitHub connector. The two ledger blobs are identical (`920b140f562ae1c9e87a1814064c96b34cd0bc61`). The independent count of those returned rows:

| Event | Count |
|---|---:|
| QUARANTINE (not a decision) | 99 |
| ADMIT | 99 |
| SUPERSEDE | 1 |
| CHECK PASS | 472 |
| CHECK RENAMED | 6 |
| CHECK UNREACHABLE | 2 |
| Total post-boundary events | 679 |
| Total post-boundary decisions | 580 |

Every one of the 580 decisions names policy `6c6fb27d6e81c1b82cc479ab9d3abf3dc8e3914735c05a2b5150687c05aa9dbb`, the same one-line policy-log pin and an observation. The 395 distinct named observation filenames all occur in the PR's changed-file inventory. This is a presence and identity cross-check, not a recomputation of those observations or evidence of their external truth. The exact examiner stdout was not available through the connector; its exit 0 is contributor-reported and the CI result is directly observed. No new live requests or decision runs were made.

**Remaining limits are not erased by P15.** P14 was completed on 27 December as a non-blind AI review; P8, P18 and the refuted part of P22 remain refuted. The proposed librarian 1.16 rejects ambiguous duplicate arXiv titles/IDs but is not active: [the proposed patch](../results/library_gaps_001/librarian_1.16_PROPOSED.diff) changes the approved code hash and requires a new owner approval. The known stale-evidence and rewritten-history limits, and verification of future RESOLVE approval comments, remain open. No policy, code, field table, ledger, approval or SWAY 2 rule changed in this closeout.

**Provenance (M13/W9).** ChatGPT (OpenAI), at Chad Holland's direction, inspected the pinned GitHub records and counted post-boundary events; the automated `library-grow` workflow produced the growth commit, using the configured Git identity `veritas-library-bot`. Claude wrote the librarian and examiner. Human validation: not performed. No claim of independent human review.


### Provenance correction and replay (appended 2026-12-29)

The preceding provenance sentence originally said "Claude Duet authored the growth run." That was inaccurate. The growth commit is marked automated; the workflow config sets the Git identity to `veritas-library-bot` and GitHub identifies the author/committer account as `actions`. Whether a schedule or a human dispatch initiated that particular run remains UNKNOWN. The next scheduled run is Monday, 2027-01-04 at 09:17 UTC.

Claude Duet's subsequent review of PR #334 at `863e8e3` reports a replay of the examiner (exit 0; 580 RECONSTRUCTED, 99 RECORD, 2018 UNPINNED; digest `af8d1ebbd7875c1afc4786707542f47ebc35c9aebd3651936b5231ced57f1d00`), and SHA-256 verification of all 395 named observation files. This supports the recorded result, but is SELF-TESTED by the author of the examiner, not independent human validation. The original workflow's exact stdout and actual trigger are still not independently established. The examiner verifies stored answers, not their external truth.

Older NOT RUN statements in the historical limits and result table describe the earlier state and are retained. The reference script's printed verdict is a separate code/record correction, not changed here. No approved code, policy, ledger, observation or methodology changes.
