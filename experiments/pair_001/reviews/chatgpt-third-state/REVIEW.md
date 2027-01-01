# PAIR-001 independent third-state audit — HOLD / NOT RUN

2027-01-01. Reviewer: ChatGPT, OpenAI; owner direction and authorization: Chad Edward Holland. No human code validation claimed.

## Decision first

RUN.md, ChatGPT step 1, requires stopping if a fault touches how chats are stored. **NOT RUN** for the three ChatGPT chats and the mixed chat. No live participating copies were started; no real Claude CLI call was made. The regular Claude run is a separate condition; its actual status is unknown to me and I request that it pause before starting pending disposition of these storage faults. Neither approval nor any locked file was altered.

## Exact source

- Uploaded pair-001-start.zip SHA-256: 5f4b1736a8a51fa99888cf3d819401dca7aed9188f6f881ee2f60f0317ebc1e7.
- Bundle target commit: 7dee4377717dee33acc09da26003fd2c83e0ff17, tree 026b9bb21cb916f416e485873e2b5bcbe72de3d3.
- Approved MANIFEST.sha256 digest: 525e1a41a83714f97c5146375d257c488a5d4bc47719a950a662a594b567e1d3; exactly matches APPROVAL.json.
- Local manifest and v1 checksums all passed. PR #359 was at 7bbc585fd9e20a341dd11ee6ef841c5c9cda24d1 at inspection. The connector recreated the approved tree byte for byte on a separate audit branch; its commit IDs differ from the bundle. It did not move PR #359. No merge.

## Supplied regression suite

From clean extracted approved files: `sha256sum -c MANIFEST.sha256`; `(cd v1 && sha256sum -c SHA256SUMS)`; `python tests/test_pair001.py` returned 36 checks, exit 0; `python tests/mutants.py` caught 89 of 89; `python tests/dev_numbers.py | diff -u results/dev_numbers.txt -` and `python power.py | diff -u results/power.txt -` produced no differences. All of these were DEV_ONLY, including the fake AI in the tests.

## Independent synthetic probe

Run from this directory or elsewhere: `python independent_probe.py /path/to/approved/experiments/pair_001`. The captured output is independent_probe.txt (the temp directory name changes). No credentials, network calls, or real model runs.

- C12: empty chats with no sheets: P5 and both P6 UNRESOLVED.
- C13: unknown spelling OpenAI refused.
- C14: copied run ID rejected even in another folder.
- C15: corrupted raw bytes detected and export refused.
- C16: role and tool-count alterations caught even with a rebuilt synthetic hash chain.
- C17: blinded sheet unblinds; one of six twice-read chats yields NO VERDICT.
- C18: one word copied from longer message rejected.
- C19: fake runner stores 20 replies and 20 model rows. **Two new problems below.**

## Findings (failures, not experimental evidence)

1. **STORAGE-01:** Chat.next() writes prompts/N.txt before appending the prompt event. Simulate an interruption precisely between those actions by making the write method raise OSError. After twelve legitimate synthetic messages, prompts/013.txt exists without a corresponding event. verify() returns [] (success); export succeeds. Alter the orphan's bytes to unrelated text; verify still succeeds. No log rewrite or attack on a real chat occurred. Raw extra files are checked; prompt extra files are not. This is a storage-gate failure because the saved prompt set can contain unverified content, not a claim that a verified logged message's bytes changed.
2. **STORAGE-02:** run_claude.py appends models.jsonl separately from the chained message. After a successful twenty-message synthetic runner, delete models.jsonl. verify and export still succeed and report twenty messages. Per-turn model attribution can be absent or altered without detection. This does not invalidate raw-text digests; it invalidates a claim that the complete model record was verified. This is specific to the Claude runner.

Proposed dated amendment (do not edit approved bytes in place): validate prompt inventory against logged prompt files, with explicit recovery handling for orphaned files; bind model/attempt metadata to the corresponding event/digest and verify coverage for a Claude CLI message (including the mixed Claude turns). Preserve raw failed/interrupted records. Add independent regression and interruption tests before a new approval. Retain the original forecast values, disclose changed conditions.

A second execution constraint remains: native subagents can be launched with no inherited conversation history, but a tool-free setting, independent per-turn actual tool-call counts and exact byte capture have not been demonstrated. Do not invent tool counts or play both sides. Do not run experimental copies until storage gate and relay feasibility are addressed.

Provenance: ChatGPT wrote and ran the independent synthetic probe; Claude Duet wrote and tested the packet; owner directed and approved the supplied plan. No external or human validation performed.
