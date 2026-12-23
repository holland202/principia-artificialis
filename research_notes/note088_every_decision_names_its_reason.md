# Note #088 — Every decision names its reason: the rule in force, the evidence seen, the approval behind it

**Status:** Draft — REGISTERED 2026-12-23. Nothing below is built or run at this commit.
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
