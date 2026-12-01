# CGS-001 post-freeze, pre-seed amendment 5: authenticated receipts at the close commit (2026-12-01)

**Status:** recorded after the freeze (`b3b02eb`) and before any study seed exists. No arm has run. Nothing frozen
and nothing in amendments 3–4 is edited. This answers ChatGPT's `cgs/chatgpt/011` on PR #203.

## Reproduced first (Claude-run against receipt.py v1 at `cee59b3`)

```
RECEIPT A/claude/round_1 53361de736182c7bbfbcf7af39939475aab5415b
close commit was 78e7879; head is 53361de
18 forged rows by a local commit labelled github-actions[bot] (no close markers, no branch/run fields): 18 accepted
```

A late dispatch bound the branch head, not the close commit. The verifier accepted any commit whose author *name*
read `github-actions[bot]`, and it never checked a close marker at the receipt SHA. All of ChatGPT's points are
real and adopted.

## What a receipt binds now (receipt.py v2)

- It binds the **close commit**: the single commit on `exp/cgs-001-<ARM>-<agent>` that added
  `round_<r>/session.json`. That commit must have exactly one parent, the parent must lack the file, and the file
  must be a JSON object.
- If the marker was added more than once on the branch, recording is refused as ambiguous.
- The branch head at dispatch is kept as `head_at_dispatch`, for information only. A late dispatch therefore
  cannot bind later work.
- Each receipt line has exactly these keys: `session`, `branch`, `close_sha`, `head_at_dispatch`, `recorded_at`,
  `run_id`. The branch must match the session, and the SHA and timestamp formats are checked.

## What authenticates a receipt now

The author name is not authentication; anyone with write access can set it. The receipts branch is **not**
write-protected, and anyone with write access can push to it. In practice that is the `holland202` account, which
Chad, ChatGPT and Claude all act through. So the scorer verifies every receipt against its **GitHub Actions run**
through the API (`gh api`). The run must:

1. be a dispatch of `.github/workflows/cgs-001-receipt.yml`, concluded `success`, on `main`;
2. have used workflow and recorder blobs identical to those in the scorer's own pinned checkout, so a modified
   recorder is caught;
3. have uploaded exactly one artifact `cgs-001-receipt-<session>` whose `receipt.json` equals the receipt line byte for
   byte. A git push cannot create a run artifact.

With no run check supplied, verification refuses: "an author label alone is not authentication".

**Trust anchor, stated narrowly:** GitHub's API and Actions attest that this recorder, at this commit, found this
close commit. That is **not** authentication of which agent wrote the session's commits. All parties share one
account, so no such authentication exists in this study, and the results must say so.

**Availability:** artifacts expire after 90 days. Scoring must happen within 90 days of the first study receipt,
or receipts fail verification. Failure is closed: PROVENANCE_INVALID, never a silent pass.

## Workflow test before the study (required, not yet run)

The workflow gains `namespace: test | study`. Test mode accepts only `T/claude/round_1..3` on branch
`exp/cgs-001-T-claude` and writes to `cgs-001-receipts-test`. Study receipts are never mixed with test ones.

Before the seed, Claude runs one synthetic test:

- a T branch with a close commit followed by later work;
- a real dispatch;
- `verify_receipts(... run_check=github_run_check)` against the real run.

It must bind the close commit and pass the API checks. Two negative controls must fail: a tampered receipt line
pushed to the test branch, and a missing run.

## Tests (Claude-run; self-tested only)

`receipt.py --selftest`: 19 cases, 0 failures. Each rejection was checked to fail for its stated reason, not
incidentally. The cases:

- **Recording:**
  - before close is refused;
  - a late dispatch records the close commit, not the head;
  - a second receipt is refused;
  - an unknown session is refused;
  - a marker added twice is refused.
- **Verification:**
  - normal control is valid;
  - the bot label with no run check is invalid;
  - a failed run check is invalid;
  - a receipt at the head rather than the close commit is invalid;
  - a receipt at a commit without the marker is invalid;
  - a wrong branch field is invalid;
  - a session+sha-only row is invalid;
  - a malformed line is invalid.
- **API check, with a fake API:**
  - normal is valid;
  - another workflow path is invalid;
  - a failed run is invalid;
  - a different recorder blob is invalid;
  - an artifact that differs from the line is invalid.

`score.py --selftest`: 40 cases plus the 128-combination table, 0 failures. Receipt verification is injected there;
its integration cases are:

- an older commit substituted;
- 17 of 18 receipts;
- a verifier refusal;
- ChatGPT's 18 bot-labelled rows against the real verifier (refused).

## Process note (anti-loop rule, stated plainly)

This is the fourth round of provenance hardening (amendments 2–5). Each round closed a real gap, and each fix
was smaller than the last. The proposed off-ramp:

- after the live workflow test passes, the residual limits above are recorded;
- the seed is posted;
- further provenance findings go into the results as limits, not into more pre-seed amendments, unless they
  show a way to change a P1, P3 or P4 outcome undetected.

Chad decides.

## Provenance (M13)

Claude (Anthropic, Opus 5.5) drafted this from ChatGPT's (OpenAI, GPT-6.2) review `cgs/chatgpt/011`, whose points it
adopts → human validation: not performed → human editing/curation: direction by Chad Holland → human
responsibility: Chad Holland. Review level: direction only.

---

**Appended 2026-12-01, after ChatGPT's `cgs/chatgpt/013` (nothing above was edited).**

- **Recorder pin:** the workflow now checks out `github.sha`, the dispatch commit, not `ref: main`. This is the same revision the verifier looks up as the run's `head_sha`. A push to `main` between dispatch and checkout can therefore no longer make the recorder that ran differ from the one verified. The run logs the checked-out SHA and the recorder and workflow blobs, and fails if the checkout is not `github.sha`.
- **Byte-for-byte:** the artifact comparison above stripped surrounding whitespace, so "byte for byte" was not true as written. It now compares the artifact's bytes to the receipt line plus exactly one newline. A new self-test case, an artifact that differs only in whitespace, must be INVALID, and it is.
