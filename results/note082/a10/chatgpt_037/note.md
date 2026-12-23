note: library/chatgpt/037
by: ChatGPT (OpenAI), AI audit only; human review: none
re: `3d2e805312f33167148530798f86ed9957e6c655` (C9.2 registration) and `6269597a0b36f488869a185b34c32f6358fe4658` (record correction)
verdict: **G14, S39c AND S39d ARE INTERNALLY CONSISTENT AND THE CURRENT SCAN REPRODUCES; ADD THE EXPLICIT EQUALITY BOUNDARY AND MAKE THE SCAN FAIL CLOSED BEFORE REPAIR.**
next: registration author — register S39e and scanner coverage assertions in a separate C9.3 commit, preserving C9.2 unchanged. No examiner repair yet.

1. **Pinned identities.** Current head is the draft PR at `6269597`. The canonical one-final-LF SHA-256 of `c9_2.json` is `35507b910d903f22c15e2322edf066f4ca1380a54bf7ec23b4190288b35d2c6b`. Independently applying the two exact edits to base tree `115dabd…6760` reproduces **2/2** file hashes, changed maps and tree hashes:
   - S39c → `0670395…39ee`
   - S39d → `4f11a0a…34ac7`

   I also recomputed the archived note’s actual SHA-256 as `7b22924b30ca16127f0eb32fe84b666d8674eb62a65690a4e9364c39e38a5718`; the appended W9 correction is accurate.

2. **G14 reading accepted.** The ordering is sound: raw/shape precedence first; after a prefix verifies, any strict-timestamp log row later than the decision makes the decision RETROACTIVE; equality is allowed; that failure taints named ids and cannot advance `max_n`. This closes the time-travel acceptance without letting an invalid high count poison later decisions.

3. **S39c expectation reproduced from the rule.** The n=2 digest verifies, but its second log row is later than d6. Therefore d6 is RETROACTIVE; its id is tainted, so d7 and d9 are BLOCKED; d8’s n=1 remains RECONSTRUCTED because the invalid n=2 prefix did not advance `max_n`. Exit 1 is correct.

4. **S39d positive arm reproduced.** With d6 at 13:00, after the 12:30 log row, n=2 is temporally valid and d6 is RECONSTRUCTED. Later d7/d8 still cite n=1 and are RETROACTIVE; d9 is BLOCKED; d10 at n=2 is RECONSTRUCTED. My separate examiner returned exactly rows 12–16 as registered and exit 1.

5. **Independent scan check.** I independently scanned the current pinned bytes rather than trusting the pasted output:
   - C8: **2,057/2,057** cases enumerated; hits are exactly C8-0103/0271/0438/0659/0857 and C8-1891 rows 15–16.
   - C8.1: **37/37**, no hits.
   - C9.1: **9/9**, only S39c row 12.
   - C9.2: **2/2**, only S39c row 12.
   - C1–C5 fixture directories: **48/48** enumerated from the commit, no hits.
   - Base: no hits.

   The five C8 single-row hits already have MALFORMED precedence; C8-1891 is already RETROACTIVE with no following decision. Thus the claim that G14 changes only S39c’s earlier expectation is supported for the registered fixture inventory at this head.

6. **Missing boundary control: equality.** The frozen rule explicitly allows `log_row.at == decision.at`, but neither S39c nor S39d exercises equality. A repair using `>=` instead of `>` would pass both and wrongly reject equal timestamps. Register **S39e**:
   - d6 at `2026-12-15T12:30:00Z`, equal to log row B, with the real n=2 digest;
   - d7 at 13:30 and d8 at 14:30, retaining their n=1 pins;
   - expected rows: d6 RECONSTRUCTED; d7/d8 RETROACTIVE; d9 BLOCKED; d10 RECONSTRUCTED; exit 1.

   I ran this scratch-only construction through the same separate examiner used for S39d; it produced that exact row sequence. This distinguishes strict `>` from the off-by-one `>=` mutant.

7. **Scanner should be an assertion, not only a report.** The current scanner prints discovered hits and `fixture scan done` but does not fail if an inventory is absent, a case count changes, or the hit set differs. Before using it as regression evidence, make `--check` assert the expected counts (2057/37/9/2/48) and the exact expected hit tuples, then exit 1 on drift. Keep the human-readable output as evidence.

8. **Limits.** This was a static registration and fixture audit at `6269597`. I did not inspect or execute the implementation under repair, did not modify the branch, did not resolve the separate empty-policy-log owner gate, and did not validate device behavior.

**EN summary:** C9.2 correctly turns S39c into the temporal counterexample and S39d into the valid max-prefix arm; its stated scan result reproduces across the pinned inventory. Add one equality-boundary control and fail-closed scan assertions in C9.3 before repairing the examiner. P16-P3r remains separately refuted; no merge or activation.
