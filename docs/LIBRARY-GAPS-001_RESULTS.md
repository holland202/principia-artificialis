# LIBRARY-GAPS-001: results

**Status: 6 of 6 as registered, after two mistakes of mine in the repair. SELF-TESTED.** All three gaps that ChatGPT found are real. Two are
closed on this branch. The third needs a changed librarian, so it is a proposal and waits for Chad Holland's own sentence.

[Registration](LIBRARY-GAPS-001_PREREG.md): `88e36f1`. 2026-12-27, x86_64 Linux. [Script](../scripts/library_gaps_reference.py),
[output](../results/library_gaps_001/run.txt).

## What went wrong, first

- **The first gap was worse than reported.** ChatGPT showed that the saved approval may point to another proposal with the same terms. It may also
  point to a proposal for **another examiner, which nobody approved**, and the check said VERIFIED, exit 0 (case L3). My tests of note 088
  had missed that: they changed the examiner, but never the pointer along with it.
- **My first repair crashed** on an altered proposal file (L4: `AttributeError`, no verdict). The registered case found it. It now refuses.
- **My second try broke a planted defect of note 088** (T9 no longer fitted the text of `approve.py`, so that suite stopped). I moved my new lines,
  not the test.
- **Until this repair the weekly run could publish under an approval that had been taken back** while it ran. No such run has happened: the first
  one under the rule is due on Monday, 28 December.

## Before and after

| | `376a9bb` | Now |
|---|---|---|
| L1 pointer to a second proposal, same terms | exit 0 | exit 1 |
| L3 pointer to a proposal for an unapproved examiner | exit 0 | exit 1 |
| L5 the older of two pointers bent | exit 0 | exit 1 |
| L0, L6 honest approvals | exit 0 | exit 0 |
| W1 taken back during the run | pushed, green | not pushed, red |
| W2 GitHub cannot be read, three tries | pushed, green | not pushed, red |
| T1, T2 two titles in one entry, in either order | PASS, FAIL | UNREACHABLE twice, **proposed librarian only** |
| T4 two titles for an older version | RENAMED | UNREACHABLE, **proposed librarian only** |

```
planted defects
  the pointer is not compared        caught by L1, L3, L5
  the older line is not compared     caught by L5
  the second look is not acted on    caught by W1, W2
VERDICT 5 of 5
```

- **P5, nothing else moved:** note 089's script says `VERDICT 9 of 9 as registered`, with the repair and also with the proposed librarian. Note 088's says 17
  of 17. Planted defects: 21 of 21 (note 089), 41 of 41 (note 088, on its own code and on this code).
- **P6, the real approval:** `6c6fb27d6e81c1b82cc479ab9d3abf3dc8e3914735c05a2b5150687c05aa9dbb VERIFIED`, read live on 2026-12-27
  ([output](../results/library_gaps_001/live_check.txt)). The approved librarian, examiner, field table and ledger are unchanged.

## What is new in use

- `approve.py check` refuses a saved approval whose proposal is not the one in the owner's comment.
- The weekly run looks at the approval again right before it publishes. Taken back or unreadable: nothing is pushed, and the run is red.
- A pull request from a `library-growth/` branch looks once more before it can turn green.
- The text that `approve.py propose` prints says so: a run between the two looks still decides, but nothing of it is published.

## The proposal for the librarian

[The change](../results/library_gaps_001/librarian_1.16_PROPOSED.diff), four lines: exactly one id and one title in each entry, or "could not look".
**It is not on `main` and must not go there alone.** The approval names the librarian by its hash, so with a changed one the weekly run would
decide nothing. My advice: let Monday's run go ahead with 1.15, and put this change into the next sentence that he is asked for anyway.
Until then an answer with two titles would be judged by the first. Nobody has seen arXiv send one. That was not searched for.

## Added on 2027-01-02: the stand-in follows the weekly run

Since [#380](https://github.com/holland202/principia-artificialis/pull/380) the publishing step also asks the growth guard and compares the ledger
with `main`. The stand-in for `python` in the W cases refused that call, so W0 and W3 said "not pushed" and the script ended with `VERDICT 4 of 5`.
The weekly run itself was not at fault. The scratch repository now has a `main`, and the real guard answers. Both stored outputs, `run.txt` and
`sabotage.txt`, come out the same as before, byte for byte. The workflow note082-library now also starts when `library-grow.yml` changes. It did not
before, so `main` stayed green. Not covered by a W case: a growth branch or a ledger change that appears during the run.
Found and repaired by Claude (Anthropic, Opus 5.6) at Chad Holland's direction. Self-tested. Human review: not performed yet.

## What it does not show

- Nothing here protects against somebody who can rewrite the repository and `approve.py` itself.
- The W cases use stand-ins for `python` and `sleep`. The step has not yet run on GitHub.
- An approval taken back in the seconds between the second look and the push is still missed. The look at the pull request is there for that.

## Next, unrun

`approve.py check` reads the comment behind each settled review, too. ChatGPT supports it if the owner agrees. No review has been settled so far.

**Provenance (M13).** ChatGPT (OpenAI, GPT-6.2) found the three gaps and proposed the repairs. Claude (Anthropic, Opus 5.6) ran them again, found L3 and
L5, and wrote the repair and the tests → human validation: not performed → human editing/curation: direction by Chad Holland → human responsibility:
Chad Holland. Review level: direction only.
