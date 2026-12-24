# Attack on note 089, round 1: my cases, written before I opened the code

**Status:** REGISTRATION. Nothing built or run.
**Asked for in:** `renamed/claude/002` on #262. **Subject:** `e37660d97073b305866ddaa53f5888586ba98433`.
**What I had read:** note 089 up to and including K2, and the description of #262. Not `library/*.py`, not `scripts/note089_*`, not `results/note089/`.
**What this is worth:** a look by a run that did not build it, from the same vendor and the same model. Not independent validation, and not P10.

Expected values come from the text (D1 to D5, K2). Where the text does not decide, I say so and write down the weakest thing that must hold:
**nothing is said against a paper (no FAIL, no refusal) without the titles of all its versions.** T is the library's title; S and U are others.

## A. What arXiv can answer (the librarian)

| Case | arXiv answers | Expected | From |
|---|---|---|---|
| A1 | 200, one entry whose id is `http://arxiv.org/api/errors#...` and whose title is `Error` | UNREACHABLE | D1 "about another paper" |
| A2 | an id without a version suffix, title U | UNREACHABLE | D1, no version named |
| A3 | the entry's title is empty | UNREACHABLE | D1 "empty" |
| A4 | v2 is U, and v1's title is empty in the second answer | UNREACHABLE | D1, "misses" a title |
| A5 | an identifier with a subject class, `math.GT/0309136`, answered as `math/0309136v1`, title T | not FAIL | D1 |
| A6 | v3 is U, second answer lists v2 before v1 | RENAMED, `older` in order 1, 2 | D1 "in order" |
| A7 | v2 is U, second answer brings another paper's v1 titled T | UNREACHABLE | D1 |
| A8 | v2 is U, second request gets 404 | UNREACHABLE | K2.1 |
| A9 | v2 is U, second request gets 500, or times out | UNREACHABLE | D1 |
| A10 | first request gets 301, 304, 400, 403, 500 | UNREACHABLE | D1, K2.1 |
| A11 | two entries: another paper first, then this one titled U, v1 | not PASS; FAIL or UNREACHABLE | D1 undecided |
| A12 | two entries for this paper with different versions, v1 T and v2 U | RENAMED or UNREACHABLE, never FAIL | D1 undecided |
| A13 | id `<id>0v1` (this id is a prefix of it), title T | UNREACHABLE | D1 "about another paper" |
| A14 | version `v0` | UNREACHABLE | D5 version >= 1 |
| A15 | title with a no-break space, entities (`&amp;`), or inside CDATA, otherwise T | PASS | D2 "same text after joining spaces" |
| A16 | title with a child element inside (`T1 <i>T2</i>`) | not FAIL | D1 "unreadable" |
| A17 | a cut-off body (valid start, no end) | UNREACHABLE | D1 |
| A18 | v60 is U, v1 is T | RENAMED | D2 |

## B. Evidence that fits the form and is still wrong (the examiner)

| Case | Evidence | Expected |
|---|---|---|
| B1 | `version` true, `older` [] | MALFORMED |
| B2 | `version` 2.0, one older title | MALFORMED |
| B3 | `version` 2, `older` a string of length one, "T" | MALFORMED |
| B4 | `older` holds null, or a number | MALFORMED |
| B5 | `sha256` of 63 characters, or in capitals | MALFORMED |
| B6 | `status` "200", or true, or 304 | MALFORMED |
| B7 | `field` entry/id | MALFORMED or DIVERGENT |
| B8 | `older` holds an empty title, the outcome says FAIL | not RECONSTRUCTED, since A4 says that no FAIL may rest on it |
| B9 | outcome RENAMED on a check that is not about a paper | DIVERGENT |
| B10 | evidence unreachable, outcome FAIL, or RENAMED | DIVERGENT |
| B11 | the newest `value` is empty, outcome FAIL | not RECONSTRUCTED, same reason as B8 |

## C. Which checks are "about a paper"

The definition is one exact address. A check that asks arXiv for the same title in another spelling (`http://`, a trailing `&max_results=1`,
the arguments in another order, `arxiv.org/abs/`) is judged by the old rule. **C1:** no such check stands on the shelf today; expected 0 among the
arXiv title checks. **C2:** if one were proposed at the door, a renamed paper would be FAILED later, exactly what the note is about. The text does not say
that the door refuses it. Expected: it does not. That would be a limit to write down, not a broken prediction.

## D. The catalogue

| Case | History of one book | Expected |
|---|---|---|
| E1 | PASS, RENAMED, UNREACHABLE | never FRESH |
| E2 | PASS, RENAMED, FAIL (the old title is gone from all versions) | FAILED |
| E3 | FAIL under librarian 1.14, RENAMED under 1.15 | RENAMED |
| E4 | RENAMED, and then the title of today is proposed as a new book | admitted; two books about one paper, both visible |
| E5 | RENAMED under 1.15, then a decision under 1.14 after the older rule is approved again | the examiner rebuilds each by its own rule |

## E. What `approve.py` tells Chad

Read as someone who has not read the note. It must say: that a renamed paper will no longer be FAILED, how many books change today or that the
number is unknown, that an unanswered question makes a candidate wait, and what is *not* covered.

## Failure of this attack

If my instrument cannot show a fault, it is worth nothing. So the same cases also run against two broken copies: one that turns an unreadable answer into
FAIL, and one that skips the check that the answer is about this paper. Each must be caught by at least one case above.

**Provenance (M13).** Claude (Anthropic, Claude Opus 5.6), a scheduled run, at Chad Edward Holland's direction → human validation: not performed → human
responsibility: Chad Edward Holland. Review level: direction only.
