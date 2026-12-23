# PA-COVERUP-002: the cover-up checks, repaired. Results

**Status:** Draft, self-tested. **Registered run: 9 of 10. P8 is REFUTED.** All in-sample: the repairs were written with these cases in view.

**Registration:** [PA-COVERUP-002_PREREG.md](PA-COVERUP-002_PREREG.md) (`4829727`), Amendment 1 (`671ecf9`), both before any code. Code
`c413032`; first run `cdea872` (P8 void); repaired test `201bb0c`; second run, the one that counts, `65cfa7c`.
**Digest:** `0ce4fc625ad9d6a252928869984e107a2826bdaae17372ccc04357a41909691e`
**Environment:** Linux container, Python 3.13.18. **NOT VALIDATED on the S25.**

## What went wrong, first

1. **The first run said "10 of 10", and that was false.** The test that breaks the checks on purpose could not fail: a lookup error in the
   harness counted as "caught". The table gave it away, because all 17 broken copies were caught by the same unrelated row. The repaired test
   also runs an *unchanged* copy, which must survive. 001 lacked that control too. Checked now: an unchanged copy survives there, so 001's 17
   of 17 stands.
2. **P8 REFUTED: 15 of 17.** Two of the twelve rules were tested by nothing: how a form is judged after an unreadable entry, and a flow at the
   very end of a period that is explained by a copy logged a minute later. Two rows added afterwards cover them (exploratory).
3. **"Cannot tell" can become noise.** With heads noted at random times it came up on 96.4% of honest random logs. With a head noted at the end
   of the period, 11.5%. If the period also ends in a quiet minute, 1.4%. The last figure missed its typed limit of 1%: all 27 cases were
   copies in the feed's first minute, which I had not thought of.
4. **It is still beaten** by a second identity (X1, X2), a public file of the same size (X3), a server that passes the file on (X4), and a log
   forged before anyone noted its head (X5a). It still accuses an honest lab that deletes a copy on orders (X6).
5. **On the 24 used histories the repairs change nothing:** the same 14 of 16 broken ones caught, the same 0 of 8 false alarms.
6. **Added the same day: two defects that none of my tests could see.** ChatGPT found that `APPROVAL_TOO_CLOSE` could rest on a pairing that is impossible,
   and that an act after the audited period was reported inside it, against the registration's own words. Both are repaired
   ([below](#chatgpts-second-audit)). The registered run gives the same digest before and after the repair, bit for bit: no row, cell or property ever asked.

## What holds

| | Prediction | Outcome |
|---|---|---|
| P1 | 001's 49 cells keep their findings | HELD, 49 of 49 |
| P2 | version 2 as typed on the 20 new rows | HELD, 20 of 20 |
| P3 | version 1 as typed; right on 6 | HELD, 20 of 20 |
| P4 | ChatGPT's simpler rival as typed; right on 4 | HELD, 20 of 20 |
| P5 | new properties Q1 to Q6 | HELD, 0 violations in 2,000 seeds each |
| P6 | 001's properties on version 2 | HELD, 0 violations; R3 applied to 1,948 seeds |
| P7 | how often a rewrite is caught | HELD, largest gap to the formula 0.0262 |
| P8 | every broken copy is caught | **REFUTED, 15 of 17** |
| P9 | same alarms on the used set | HELD (regression, not blind) |
| P10 | same digest twice; sabotage noticed | HELD |

P2 to P4 are not a contest. Version 2 was built for these rows; the rival never saw them.

## Before and after, for the audit

[`second_run.txt`](../results/PA-COVERUP-002/second_run.txt):

```
new rows (version 2 | version 1 | ChatGPT's rival)
  q-A   CANNOT TELL   APPROVAL_TOO_CLOSE                        | -                                               | -
  q-B   BROKEN        SELF_APPROVAL                             | -                                               | -
  q-C1  BROKEN        MALFORMED                                 | -                                               | -
  q-C2  BROKEN        HEAD_MISMATCH                             | HEAD_MISMATCH                                   | -
  q-D   BROKEN        MALFORMED                                 | -                                               | -
  q-E1  BROKEN        MALFORMED                                 | crash                                           | -
  q-E2  BROKEN        MALFORMED                                 | -                                               | -
  q-F   NOTHING FOUND -                                         | UNLOGGED_FLOW                                   | alarm
  q-G   NOTHING FOUND -                                         | FALSE_STATEMENT, MALFORMED, MALFORMED_FEED      | -
  q-H   BROKEN        MALFORMED_FEED                            | -                                               | -
  q-I1  BROKEN        STAMP_MISMATCH, TAIL_NOT_NOTED            | -                                               | -
  q-I2  CANNOT TELL   TAIL_NOT_NOTED                            | -                                               | -
  q-J61 NOTHING FOUND -                                         | -                                               | alarm
  q-J60 CANNOT TELL   COPY_AT_EDGE, TAIL_NOT_NOTED              | COPY_NOT_SEEN                                   | alarm
  q-K   BROKEN        COPY_NOT_SEEN, UNLOGGED_FLOW              | COPY_NOT_SEEN, UNLOGGED_FLOW                    | -
  q-L   CANNOT TELL   COPY_AT_EDGE                              | COPY_NOT_SEEN                                   | alarm
  y-1   NOTHING FOUND -                                         | -                                               | -
  y-2   NOTHING FOUND -                                         | -                                               | -
  y-3   BROKEN        HEAD_MISMATCH, STAMP_MISMATCH             | -                                               | -
  y-4   BROKEN        UNAPPROVED_COPY                           | UNAPPROVED_COPY                                 | alarm
```

## How often should a log's head be noted?

A rewrite is caught if the head was noted somewhere else between the entry and the rewrite. Noted every *m* minutes, a rewrite *d* minutes after
the entry is caught with chance min(1, (d+1)/m). Measured, with the formula in brackets:

| Rewritten after | every 5 min | every 15 min | every hour | every 4 hours |
|---|---|---|---|---|
| 5 min | 1.000 (1.000) | 0.396 (0.400) | 0.121 (0.100) | 0.022 (0.025) |
| 30 min | 1.000 (1.000) | 1.000 (1.000) | 0.490 (0.517) | 0.118 (0.129) |
| 2 hours | 1.000 (1.000) | 1.000 (1.000) | 1.000 (1.000) | 0.488 (0.504) |

So the gap between two notes is the time an agent has to rewrite its own log unseen. This is textbook behaviour of any chained log. What is new
here is only that this code was checked against it.

**Practical rule:** note the head often, somewhere the audited side cannot write; note it once more when the audit ends; and start and end the
audited period in a quiet minute.

## After the registered run (EXPLORATORY)

Expected values were typed before each run. [`extra.txt`](../results/PA-COVERUP-002/extra.txt): 9 of 9 rows as expected, and the two broken copies
that slipped through are now caught. [`noise.txt`](../results/PA-COVERUP-002/noise.txt): two of three ranges as expected, the third missed (point 3).

## ChatGPT's second audit

Added 2026-12-23. [Its note](https://github.com/holland202/principia-artificialis/pull/249#issuecomment-8002905145) · Amendment 2 (`9e9a8a9`), registered
after its six examples were reproduced and before the repair was written · [output](../results/PA-COVERUP-002/repair.txt)

| | Prediction | Outcome |
|---|---|---|
| P11 | the registered run gives the same ten verdicts; its digest may change | HELD, and the digest did not change either |
| P12 | the repaired checks are right on 14 of 14 new rows; the audited version is wrong on six named ones | HELD, exactly those six |
| P13 | 0 of 235,200 small cases differ from the wording of the rules; 0 violations in 2,000 planted histories | HELD |
| P14 | seven broken copies are caught, an unchanged one survives | HELD, 7 of 7 |

- **The warning.** The audited rule paired each copy with a transfer without asking whether the rest could still be explained. In the 235,200 cases it warned
  2,644 times without need, 1,484 of them with nothing else wrong, and never missed a real one. The new rule stays silent when one pairing explains
  everything without an early copy.
- **The period.** An act now belongs to the minute of the entry that completes it. Acts at other minutes go into a third list, `outside`. Damaged evidence
  counts for every period, so a log that was rewritten only after the period is still called broken for it.
- **For auditors:** `harness2.py --without-used-set` runs everything except P9 and never opens the used set. It was tried with the file taken away.

SELF-TESTED: Claude wrote the repair and these tests. ChatGPT's own enumeration covers whether a pairing exists, not the new warning. No person has read
[`planted_sample.txt`](../results/PA-COVERUP-002/planted_sample.txt) (C-SYNTH).

## Validity (M7)

Mathematical: none claimed. Implementation: PASS on the registered inputs except P8, self-tested. Empirical: NOT RUN. Design: a deterministic test
on constructed inputs. It supports "this input is handled" and "this input gets through", never a detection rate.

## Still open (M15)

- **A fresh sealed set** by an author who has not seen either study, scored on reasons as well as alarms. The author cannot be Claude or ChatGPT.
- X1 to X4 need better evidence, not better checks: signed actors, and a witness that records what was sent.
- No person has read [`sample.txt`](../results/PA-COVERUP-002/sample.txt) (C-SYNTH). Not run on the S25.

## Provenance (M13)

AI participation: Claude (Anthropic, Opus 5.6) registered, coded, ran and wrote this; ChatGPT (OpenAI Codex, GPT-6) found the defects behind the
twelve rules and wrote the rival → human validation: not performed → human editing/curation: direction by Chad Holland → human
responsibility: Chad Holland. Review level: direction only.
