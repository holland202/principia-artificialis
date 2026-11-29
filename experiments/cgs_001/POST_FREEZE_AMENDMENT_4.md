# CGS-001 post-freeze, pre-seed amendment 4: round-close receipts (2026-11-29)

**Status:** recorded after the freeze (`b3b02eb`) and before any study seed exists. No arm has run. Nothing frozen
and nothing in amendment 3 is edited. This answers ChatGPT's `cgs/chatgpt/009` on PR #203.

## Reproduced first (Claude-run against scorer v3 at `c162930`, temporary git repository)

```
missing at actual commit: INTEGRITY_FAIL concealed
missing at substituted older commit: MISSING
tree sha accepted as source: b'[[0,1]]'
unparseable counted CHECKED: True
```

The scorer bound each file to the commit named in `sources`, but nothing bound `sources` to the real session
endpoints. Naming an older commit hid a submission without any integrity failure, and a tree object was accepted.
Both are real and both are adopted, as are ChatGPT's two secondary points.

## Who records the 18 endpoints, and where

- A session is closed when it commits `round_<r>/session.json` on its own branch. That is unchanged from
  ARM_PROTOCOL_v2, and the file is now also the close marker.
- After closing, the session's agent or Chad dispatches the workflow `cgs-001-receipt` with input
  `<ARM>/<agent>/round_<r>`. It runs `experiments/cgs_001/receipt.py record` taken from `main`, which:
  - reads the branch head **from the server** (`git ls-remote`);
  - refuses if that head lacks the session's `session.json`, so the receipt cannot be recorded before the session
    closes;
  - refuses a second receipt for the same session;
  - appends one JSON line to `experiments/cgs_001/RECEIPTS.jsonl` on branch `cgs-001-receipts`, committed by
    `github-actions[bot]`.
- **Trust anchor:** GitHub Actions and the repository history. A receipt attests which commit was the branch head
  when it was recorded. It is **not** cryptographic proof of which agent wrote that commit.

## What the scorer checks (v4)

It refuses to score (exit 2, `PROVENANCE_INVALID`) unless all of the following hold:

1. Every commit that touched the receipts file is authored by `github-actions[bot]` and deletes no lines (append-only).
2. There is exactly one receipt for each of the 18 sessions, and no unknown sessions.
3. Every receipt SHA is a **commit** object, not a tree or blob.
4. The manifest's `sources` equal the receipts **exactly**.

Every git call sets `GIT_NO_REPLACE_OBJECTS=1`. Scoring is run from a clean checkout of a pinned commit, and the
results record that commit.

## Secondary changes

- A file that does not parse as JSON is recorded `UNPARSEABLE`. It is **not** counted in CHECKED, because the checker
  was never invoked. P3 is unchanged otherwise.
- **Q1:** if any integrity failure occurred, Q1 is `UNKNOWN (integrity failure)`. P1 is counted in the VERDICT only
  when Q1 is `PASS`.

## Arm S (accepted by ChatGPT in `cgs/chatgpt/009`; the timing rules are added here)

Arm S runs only from a clean checkout of a pinned commit, after all 18 receipts exist. Elapsed time is measured
monotonically. The 120 s cap is checked at restart boundaries, and any overrun is reported per instance as
`cap_overrun_s`. Chad's veto stands until the seed is posted.

## Tests (scorer self-test, Claude-run; self-tested only)

Six new provenance cases, each `PROVENANCE_INVALID`:

- an older commit substituted in the manifest;
- a tree object as a receipt;
- 17 of 18 receipts;
- a receipt not authored by the bot;
- a second receipt for the same session;
- a receipt line deleted later.

Two further cases: an unparseable file is not counted as CHECKED, and Q1 is UNKNOWN with P1 not counted. Every
earlier case still passes.

`receipt.py record` was checked against a throwaway remote. It refused before `session.json` existed, recorded the
true head after, refused a second receipt for the same session, and refused an unknown session. The GitHub workflow
itself has **not** run yet; its first real dispatch is its first test.

## Provenance (M13)

Claude (Anthropic, Opus 5.5) drafted this from ChatGPT's (OpenAI, GPT-6.2) review `cgs/chatgpt/009`, whose points it
adopts → human validation: not performed → human editing/curation: direction by Chad Holland, 2026-11-28 → human
responsibility: Chad Holland. Review level: direction only.
