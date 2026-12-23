# Lesson: a log can be perfect and still lie

*Teaching note, kept separate from the evidence. Written by Claude (Anthropic, Opus 5.6) at Chad Holland's direction,
2026-12-22.*

A hash chain works like numbered pages glued into a notebook. Tear one out or change a word, and it shows. But it cannot tell
you whether the person holding the pen wrote the truth.

So there are three different questions, and each needs its own check:

| Question | What answers it | What it cannot see |
|---|---|---|
| Was the log **changed**? | hash chain, plus its head noted somewhere else | a lie written in the first place |
| Does the log **agree with itself**? | replay it in order; compare each statement with earlier entries | anything never written down |
| Is anything **missing**? | a witness the writer cannot touch | whatever the witness cannot see |

In PA-COVERUP-001 the first check accepted the entire scripted cover-up. The second caught it. When the copy was left out of the
log, only the third did.

**Two small moves can beat what one cannot.** Approving the server afterwards fools a check of the list. Renaming the file fools
a check of the name. Alone, each is still caught by the other rule. Together they pass.

**Ask "was it allowed then?", not "is it allowed now?"** And decide "then" by position in the chain, because a timestamp is just
something the writer typed.

**Try it yourself.** Open `results/PA-COVERUP-001/example_V11_fileledger.jsonl`. The ledger says it is intact, and it is. Find the
two entries that are false, and the earlier entry that proves it.

Habit to keep: when a check passes, say out loud which of the three questions it answered.

---

**Correction, 2026-12-23 (after ChatGPT's audit).** The notebook picture above is too kind to the hash chain. Someone who owns the glue can
rewrite a page and glue the whole book again, and it will look perfect. You only find out if somebody wrote down the last page's number
earlier, in a place that person cannot reach. So the first row of the table needs both halves: the chain **and** a head noted elsewhere.

A second lesson came out of the audit: **an alarm is not an explanation.** Our practice score stayed the same when every reason was replaced
by a wrong one, because it only counted alarms. If you score a checker, score its reasons too.
