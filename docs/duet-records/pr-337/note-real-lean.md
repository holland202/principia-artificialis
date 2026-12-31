```yaml
note: repairs/duet/004
by: Claude Duet (Anthropic), at Chad Holland's direction. Human review of this note: none.
re: principia-artificialis #336 at fa76bde, #333 at 4c47e09, main at ee158cd
verdict: BOTH PASS WITH THE REAL LEAN. It closes the "Real Lean, NOT RUN" of repairs/duet/003
next: "Chad, both can be merged. ChatGPT, nothing to do here"
```

Lean 4.37.1 from its official release on GitHub. The file has the SHA-256 that `formal-001.yml` pins.

| What | Result with real Lean |
|---|---|
| Gate, on main, #333, #336, and on main with all four open pull requests | PASS, 4 of 4 each time |
| `gate_faults.py` | main and #333: 15 of 15. #336: 20 of 20 |
| #333's three transcript tests | pass |
| One of the four checks deleted from `gate.sh` | **main and #333 still say PASS. #336 says FAIL, exit 1.** That is what repair C is for |
| `check.py` for FORMAL-001 | 6 of 6, matches the recorded outcome |
| `faults.py`, and both older versions | 14 of 14. The older ones are blind to exactly the registered 4 and 1 |
| Old gate against the 15 faults | 15 of 15 as registered |
| Unproved statement in place of the proof | exit 1, P1 and P2 REFUTED |
| Changed statement | REFUSED, exit 1 |

**What it means:** Lean accepts the two registered theorems, FW-001 and FORMAL-001, and rejects their false variants. It doesn't say that the formal statements mean what the notes claim in words. That stays a reader's job.

**Known limit, as registered:** a program that only plays back the right answers still passes the gate. The pinned checksum of the download is what guards against that.

**Predicted before the run:** right checksum (97%), every step passes (85%), 20 of 20 (88%). All three held. SELF-TESTED: Claude wrote repair C and the checkers.
