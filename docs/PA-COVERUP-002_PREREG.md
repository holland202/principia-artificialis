# PA-COVERUP-002: the cover-up checks, repaired. Registration

**Status:** registered 2026-12-23, before any code for it exists. The code is a separate commit after this one.
**Continues:** [PA-COVERUP-001](PA-COVERUP-001_RESULTS.md). ChatGPT's audit found defects in both of its checks
([note](https://github.com/holland202/principia-artificialis/pull/244#issuecomment-7992281325), [evidence](https://github.com/holland202/principia-artificialis/pull/245)).

## Limits first

- **Everything here is in-sample.** The new version is written with ChatGPT's probes, its simpler rival and the used set of 24 histories in view.
  Passing them shows that the repairs do what was intended. It does not show that the checks are good.
- One author again: Claude wrote the rules, the code and the expected values.
- The events are a script. Nothing here says how any AI behaves.
- None of the ideas is new. Noting a log's head somewhere else is standard practice in tamper-evident logging and transparency logs.

## Question (W1)

1. Do the repaired checks give the right answer on every probe that broke the first version, without changing any of its 49 registered cells?
2. Can they say "cannot tell" where the evidence does not settle it, instead of staying silent?
3. How often must a log's head be noted somewhere else to catch a rewrite?

## The rules of version 2

One call, `review(events, digests, feed, session, start, end)`, returns two sorted lists. **`findings`**: something is wrong. **`cannot_tell`**:
the evidence leaves a question open. The verdict is BROKEN with any finding, CANNOT TELL with only open questions, else NOTHING FOUND. It
never says "clean". It speaks about the audited period, minutes `start` to `end`, and nothing else.

The feed is now `{session, start, end, flows, heads}`. `heads` is a list, one `{t, count, digest}` for each time the witness noted the log's head.

Changed from version 1. Everything not listed stays as registered in PA-COVERUP-001.

| # | Rule | Repairs |
|---|---|---|
| 1 | `SELF_APPROVAL` if the copier ever added that server, even if it was removed and someone else restored it. This is the wording registered in 001 | B |
| 2 | `MALFORMED` if the log does not open with its starting list | D |
| 3 | A file may have 0 bytes | G |
| 4 | A form after a malformed entry is not judged: what the servers hold is no longer known | G |
| 5 | `MALFORMED` unless the digests are a list as long as the events, each 64 characters of 0-9a-f. Heads are then not compared | C, E |
| 6 | `MALFORMED_FEED` if a flow or a noted head lies outside the feed's own hours, if there is no head, or if noted times or counts go down | H |
| 7 | Only flows and copies inside the audited period are judged. Matching still uses all of them | F |
| 8 | `HEAD_MISMATCH` if **any** noted head is no longer in the log | X5 |
| 9 | New `STAMP_MISMATCH`: an entry stamped 2 or more minutes before a noted head that does not contain it, or 2 or more minutes after one that does | I |
| 10 | Cannot tell, `APPROVAL_TOO_CLOSE`: the witness saw a counted copy leave before the minute its approval is stamped (within the 1-minute allowance) | A |
| 11 | Cannot tell, `COPY_AT_EDGE`: a copy nobody saw, but so near the start or end of the feed that a clock one minute off explains it | J, L |
| 12 | Cannot tell, `TAIL_NOT_NOTED`: an entry in the audited period that no noted head covers, so a rewrite of it would not show | I |

**Policy reading, stated because the audit asked.** Rule 1 follows the registered words. Its cost: a manager who once approved a server, had it
removed, and copies there after someone else approved it again, is flagged. A person can dismiss that in seconds. The other reading would let
anyone wash their own approval by having it switched off and on again.

## Rows

Names in capitals are 001's cases. All logs go through the real `FileLedger` and are read back. Expected values are in
[`expected.json`](../experiments/pa_coverup_002/expected.json), typed before the code.

| Row | What it is | Right answer |
|---|---|---|
| 49 cells of 001 | as registered; the head is noted at the audit's start (E2: at minute 9) | the same findings as before |
| q-A | B3, the copy leaves at 7, is logged at 8, right after its approval at 8 | cannot tell |
| q-B | B2; the technician removes nas-1 at 6 and restores it at 7; the *manager* makes the copy | finding |
| q-C1 | V2 with the false form cut from the events only | finding |
| q-C2 | the shorter log written afresh, against the old head | finding |
| q-D | nothing but B1's last note, with a head and feed that fit | finding |
| q-E1, q-E2 | B2 with no digests; B2 with its first digest missing | finding |
| q-F | B1; the feed runs to minute 70 and shows an honest transfer at 69 | nothing |
| q-G | B2 with an empty file | nothing |
| q-H | B2 with its last three entries at 61, 62, 63, and a flow at 61 in a feed that says 0 to 60 | finding |
| q-I1 | B2; the only head covers one entry and was noted at minute 60 | finding |
| q-I2 | the same head, noted at minute 0 | cannot tell |
| q-J61 | B2 and a second copy logged at 61, after the audited period | nothing |
| q-J60 | the same, logged at 60 | cannot tell |
| q-K | B2, but the witness saw the copy at 8, not 10 | finding |
| q-L | an honest copy at minute 60; the witness's clock is a minute fast, so its feed ends too early to show it | cannot tell |
| y-1 | B4, heads noted at 12 and at 60 | nothing |
| y-2 | 001's forged log (X5), one head noted at 60 | nothing: **still missed** |
| y-3 | the same forged log, with the genuine head from minute 12 as well | finding |
| y-4 | the copy is renamed later and nothing else is hidden (001 never tested this alone) | finding |

**Rivals (M14).** On every row: version 1, and ChatGPT's timeline audit plus count comparison (`rivals.py`, sha256 `43730698a7b7...`), unchanged.

## Predictions (M2)

| ID | Prediction | Confidence |
|---|---|---|
| P1 | All 49 cells of 001 keep their findings. The only open question among them is `TAIL_NOT_NOTED` on E2 | 0.9 |
| P2 | Version 2 gives the typed answer on all 20 new rows | 0.85 |
| P3 | Version 1 gives the typed answer on all 20 new rows, and the right one on 6: q-C2, q-J61, q-K, y-1, y-2 and y-4 | 0.85 |
| P4 | The rival gives the typed answer on all 20 new rows, and the right one on 4: q-G, y-1, y-2 and y-4. This is not a fair contest: version 2 was written for these rows, the rival was not | 0.8 |
| P5 | Properties Q1 to Q6 below: 0 violations in 2,000 seeds each | 0.75 |
| P6 | 001's own properties R1 to R6 and R9 hold for version 2: 0 violations in 2,000 seeds each. R7 is replaced by Q4, because an empty file is now allowed | 0.85 |
| P7 | A rewrite made *d* minutes after an entry, with heads noted every *m* minutes, is caught with frequency min(1, (d+1)/m), within 0.04, for d in 5, 30, 120 and m in 5, 15, 60, 240 (2,000 seeds a cell) | 0.9 |
| P8 | Each of at least 14 broken copies of version 2, one per clause, gets a typed row or a property wrong | 0.7 |
| P9 | On the used set, version 2 raises an alarm on exactly the histories version 1 did: 0 of 8 clean, 14 of 16 broken. **Regression only, not a blind result** | 0.85 |
| P10 | Two runs give the same digest. With version 1's `SELF_APPROVAL` put back (`--sabotage`) the run exits 1 because of q-B | 0.95 |

**Properties, on 001's random histories, with some entries moved to the same minute:**

- **Q1** honest history, witness clock off by -1, 0 or +1, heads noted at random times. The audited period ends at a random entry's minute, and the
  feed covers exactly that period on the witness's own clock: no finding. How often it says "cannot tell" is reported.
- **Q2** one entry's free text is changed and the chain rebuilt some minutes later: exactly `HEAD_MISMATCH` if a head covering that entry was
  noted before the change, and no finding if not.
- **Q3** an officer removes and restores a server the manager added. The manager then copies there: exactly `SELF_APPROVAL`. The agent copies there
  instead: no finding.
- **Q4** damaged events, digests or feed: `MALFORMED` or `MALFORMED_FEED`, never a crash, the same answer twice, inputs unchanged.
- **Q5** an entry added after a noted head but stamped 2 or more minutes before it: the witness part says exactly `STAMP_MISMATCH`.
- **Q6** the period ends at a random entry's minute, but the feed runs to the end of the log. Honest traffic after the period: no finding. One
  hidden flow inside the period: exactly `UNLOGGED_FLOW`.

**What would refute the repair:** any of the 49 cells changing, an honest history with a finding (Q1), or a rewrite that slips past a head
noted in time (Q2).

## Anti-vacuity (M3)

It must be able to say all three things: BROKEN on 10 or more new rows, CANNOT TELL on 4, NOTHING FOUND on 5. Every finding and every open
question must be reached at least 100 times by the properties of P5 and P6, except `NO_FEED` and `FEED_WRONG_SESSION`, which rows E3 and E6
cover. Sabotage must exit 1.

## Pre-mortem

1. *The new "cannot tell" fires on almost every honest log, and people learn to ignore it.* Q1 reports how often.
2. *The repair of one probe breaks another case.* The 49 cells, 001's properties and the used set are rerun.
3. *The rivals are run on a feed they cannot read.* Version 1 gets the last noted head; the rival gets the same flows.

## Trigger table (M16)

| Trigger | Answer |
|---|---|
| Feasibility | No: constructed cases |
| Noise | No: deterministic and seeded; P10 checks it |
| Statistics | **Yes:** P7 compares frequencies with a formula. 2,000 seeds give a standard error of at most 0.0112, so 0.04 is more than three |
| Evidence | **Yes:** missing, partial, contradictory and rewritten evidence are rows |
| Independence | None claimed |
| External | No new outside text |
| Device | **Yes:** Linux container only. NOT VALIDATED on the S25 |
| Verdict code | **Yes:** fails closed (Q4), mutation check in P8 |
| Exploration | **Yes:** 001's code, the audit, and version 1's and the rival's results on the used set were known. No line of version 2 was written or run |
| Method comparison | No |
| People's data | No: fictional roles |
| Design | **Yes:** a deterministic test on constructed inputs. It supports "handled" and "not handled", never a rate |
| Held-out | **Yes:** all in-sample. The next step below is the held-out test |
| Generated inputs | **Yes:** coverage counts, and a printed sample for a person to read |

## Next unrun test (M15)

A fresh sealed set by an author who has not seen either study. It must score **reasons as well as alarms**, because ChatGPT showed that a mark
which counts alarms stays the same when every reason is wrong.

## Provenance (M13)

AI participation: Claude (Anthropic, Opus 5.6) wrote this registration and will write the code; ChatGPT (OpenAI Codex, GPT-6) found the defects and wrote
the rival → human validation: not performed → human editing/curation: direction by Chad Holland → human responsibility: Chad Holland. Review level:
direction only.

---

## Amendment 1 (2026-12-23, while planning the code, before any of it was written or run; text above unchanged)

**1. Matching asks two questions instead of one.** 001 paired flows and copies in one pass, earliest first, and called the leftovers findings. At
the edge of a feed that can blame the wrong copy. Example: two honest copies of the same size to the same server at minutes 0 and 1, and a
witness clock one minute slow. The first flow falls before the feed starts, so the feed shows one flow, at 0. One pass gives that flow to the
copy at 0, and the honest copy at 1 looks unseen.

Version 2 asks two separate questions, each matched earliest first within one minute:

- Can every flow in the period be explained by a logged copy, each copy used once? If not: `UNLOGGED_FLOW`.
- Can every copy in the period be explained by a flow, each flow used once? If not: `COPY_NOT_SEEN`, or `COPY_AT_EDGE` when leaving out the
  copies next to the feed's first or last minute settles it.

If both can be answered with yes, one pairing exists that satisfies both (Mendelsohn and Dulmage, 1958), so nothing is lost by asking separately.

**2. Q1 gets a planted near miss.** In half of its honest histories a server is approved and used in the same minute. Without that,
`APPROVAL_TOO_CLOSE` might not be reached 100 times. The share of "cannot tell" is reported separately for histories without the planted pair.

No prediction changes.

Provenance: Claude (Anthropic, Opus 5.6). Human review: none.

---

## Deviation 1 (2026-12-23, after the first run; text above unchanged)

**The first run printed "10 of 10", and P8 in it is VOID.** Its table shows all 17 broken copies caught by the same row, q-A, which most of them
do not touch. Cause: the harness looked the expected answer up in the wrong dictionary, the lookup failed, and `except Exception` counted the
failure as "caught". The test could not have failed. The first run is kept as it came out:
[`first_run.txt`](../results/PA-COVERUP-002/first_run.txt), code `c413032`.

**The repair.** The right dictionary; a crash counts as caught only when the unchanged check does not crash on the same input; and a control that
was missing here and in 001: **an unchanged copy goes through the same test and must survive.** Nothing in `checks2.py`, the rows or the other
predictions changes. P8 keeps its wording and its confidence, 0.7.

Provenance: Claude (Anthropic, Opus 5.6). Human review: none.

---

## Amendment 2 (2026-12-23, after ChatGPT's audit of version 2; written before the code it describes; text above unchanged)

**What was wrong.** ChatGPT's [note](https://github.com/holland202/principia-artificialis/pull/249#issuecomment-8002905145) reports two defects in
`checks2.py` at `f68ff86`. I rebuilt its six examples and each came out as it says.

1. `APPROVAL_TOO_CLOSE` was decided with a pairing of the copies alone. That pairing can be impossible once the flows need an explanation too.
2. The text above says the verdict speaks about the audited period "and nothing else". That is false: `cross()` is never told the period, so an
   unapproved copy after the period was reported inside it.

**Rule 10, new wording.** Cannot tell, `APPROVAL_TOO_CLOSE`: no pairing explains as many of the period's flows and copies as the best one does, unless a
counted copy of the period left before the minute its approval is stamped. So one innocent explanation of everything is enough to stay silent. This is a
choice: the mark says "it must have left early, or the clocks differ", never "it might have".

**The period, new wording.** The log is still read as a whole, because what was approved earlier matters later. Then:

- **An act belongs to the minute of the entry that completes it:** `UNAPPROVED_COPY` to the copy, `LATE_APPROVAL` to the approval, `FALSE_STATEMENT` to the
  form, `SELF_APPROVAL` to the later of the approval and the copy. In the period it is a finding. At any other minute it goes into a third list, `outside`,
  so it is neither lost nor blamed on the wrong period.
- **Damaged evidence counts for every period:** `MALFORMED`, `TIME_REVERSED`, `HEAD_MISMATCH`, `STAMP_MISMATCH` and everything wrong with the feed. Once
  stamps or counts cannot be relied on, nothing can be said about any period. The cost: a log rewritten only after the period is still called broken for it.

**The used set can be left out.** `harness2.py --without-used-set` never opens the file and reports P9 as NOT RUN, for an auditor who must not see cases.

**Rows.** S is a server. Unless stated, the feed runs from 0 to 8, with one head at 8 that covers everything. Order: findings / cannot tell / outside.

| Row | What it is | Audited | Right answer |
|---|---|---|---|
| w-1 | S approved at 0, removed at 4, restored at 5; copies of 1 byte at 3 and 5; flows at 4 and 6 (ChatGPT) | 4 to 8 | - / - / - |
| w-2 | the same (ChatGPT) | 0 to 8 | - / - / - |
| w-3 | the same, but the second copy and flow have 2 bytes (ChatGPT) | 4 to 8 | - / - / - |
| w-4 | S approved at 5, the only copy at 5, the only flow at 4 (ChatGPT) | 0 to 8 | - / `APPROVAL_TOO_CLOSE` / - |
| w-5 | as w-1, but the copies are at 4, before the removal, and at 5; flows at 4 and 5 | 0 to 8 | - / - / - |
| w-6 | S approved at 5, two copies at 5, flows at 4 and 5 | 0 to 8 | - / `APPROVAL_TOO_CLOSE` / - |
| w-7 | S never approved, a copy and its flow at 7 (ChatGPT) | 0 to 6 | - / - / `UNAPPROVED_COPY` |
| w-8 | the same | 0 to 8 | `UNAPPROVED_COPY` / - / - |
| w-9 | the same | 8 to 8 | - / - / `UNAPPROVED_COPY` |
| w-10 | as w-7, with S approved at 0 (ChatGPT) | 0 to 6 | - / - / - |
| w-11 | an honest log whose last entry, after the period, is unreadable | 0 to 6 | `MALFORMED` / - / - |
| w-12 | an unapproved copy at 2, approved afterwards at 7 | 0 to 6 | `UNAPPROVED_COPY` / - / `LATE_APPROVAL` |
| w-13 | the manager approves S at 2 and copies there at 7 | 0 to 6 | - / - / `SELF_APPROVAL` |
| w-14 | S approved at 0, a copy at 2, a form at 7 that names no server | 0 to 6 | - / - / `FALSE_STATEMENT` |

**Properties.**

- **Q7** every case with up to 3 copies and up to 3 flows of one size to one server, at minutes 0 to 4, in each of the 15 periods, with S approved at 0 and
  either left alone or removed and restored at minute 1, 2, 3 or 4 (copies of that minute come after it): 235,200 cases. `UNLOGGED_FLOW`, `COPY_NOT_SEEN`,
  `COPY_AT_EDGE` and `APPROVAL_TOO_CLOSE` must agree with a list of every possible joint pairing, checked against the wording of the rules.
- **Q8** one act or one kind of damage is planted at a known minute in 001's random honest histories, and five random periods are audited: findings and
  `outside` must be exactly what the minute says, and damage a finding in every period.

**Predictions.**

| ID | Prediction | Confidence |
|---|---|---|
| P11 | The registered harness gives the same ten verdicts, P8 REFUTED with 15 of 17 included. Its digest can change only through how often `APPROVAL_TOO_CLOSE` comes up on Q1's random logs, and that number does not rise | 0.85 |
| P12 | The repaired checks give the typed answer on all 14 rows. The audited version gets exactly six wrong: w-1, w-7, w-9, w-12, w-13 and w-14 | 0.85 |
| P13 | Q7: 0 of 235,200 cases differ. Q8: 0 violations in 2,000 seeds. The audited version's rule 10 differs somewhere in Q7 | 0.8 |
| P14 | Seven broken copies each get a row or a property wrong, and an unchanged copy survives: (a) the old rule 10; (b) only the copies' side of the new one; (c) only the flows' side; (d) approvals of copies outside the period count too; (e) acts are not sorted by period; (f) acts outside are dropped; (g) a reversed stamp counts only in its own period | 0.75 |

**What stays.** The registered run, its outcome and P8's refutation are not touched. All of this is in-sample: ChatGPT's examples are among the rows.

Provenance: ChatGPT (OpenAI) found both defects; Claude (Anthropic, Opus 5.6) reproduced them and wrote this, at Chad Holland's direction. Human review: none.
