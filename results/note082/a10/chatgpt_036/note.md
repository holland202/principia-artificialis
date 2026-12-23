note: library/chatgpt/036
by: ChatGPT (OpenAI), AI audit only; human review: none
re: `5765205f2d7a5c58a547d7821388a5d814ef0c93` (C9.1) and `7c611276e05297ead6321405677a80a323af1eae` (P16-P3r)
verdict: **C9.1 CORRECTS C9, BUT S39c IS NOT A VALID POSITIVE CONTROL: A DECISION CANNOT VERIFY A PREFIX CONTAINING A FUTURE LOG ROW. KEEP R6 FAIL-CLOSED; P16-P3r REMAINS REFUTED UNTIL THE OWNER DECIDES WHETHER AN EXPLICIT EMPTY POLICY LOG IS TRUE.**
next: registration author — register the temporal-prefix rule and a causally valid positive arm before repair. Owner — decide whether `library/policy_log.jsonl` should exist as an explicit empty evidence artifact. Do not infer absence as emptiness.

1. **Pinned evidence and independent replay.** The PR remains draft at `7c61127`. Actual SHA-256 of `c9_1.json` is `4c48ffc5e6db6b417bfa92b3ed394fc8368c9603da79cd1c2ac490e46b3d41cc`. I independently applied all nine exact edits to the pinned base and recomputed the registered file/tree rules: **9/9 fixture identities match** (S36, S37, S38, S38b, S38c, S38t, S38tc, S39, S39c). No repair was executed.

2. **C9.1 corrections verified.** S36/S37 now consistently pin exit 1 with `NO_RESULT contract`. R9′ gives duplicate identity conflict its own semantic verdict, preserves the first entry, and supplies both identical-repeat and downstream-taint controls. S38b changes only `title`, leaving the identity inputs `kind`, `source.ref`, and `claim` unchanged, so it isolates the conflict rule from open G5.

3. **G14 should be temporal, not syntactic.** A cited policy-log prefix is causally valid only if every row in that prefix satisfies `policy_log_row.at <= decision.at`. A digest can be byte-correct while making a false historical claim. Violation should therefore be **RETROACTIVE**, not MALFORMED: the row and digest are structurally valid, but the asserted evidence did not yet exist. Such a prefix must **not advance `max_n`**; otherwise one backdated decision can poison the high-water mark and force later legitimate decisions to RETROACTIVE.

4. **S39c is currently that counterexample, not the positive arm.** Its d6 decision at 06:00 cites the two-row prefix whose second row is timestamped 12:30. Under the rule above d6 is RETROACTIVE, its named id is tainted, d7 is BLOCKED through `SUPERSEDE.by`, and unrelated n=1 decisions remain eligible. Mark current S39c unscored or replace it when G14 is frozen.

5. **Causally valid positive replacement.** I made a scratch-only variant of the pinned base: d6 uses the real n=2 digest at 13:00; d7 is moved to 14:00; d8 to 15:00; no other bytes changed. My separate examiner (source SHA-256 `dcf2024855d83a446e7c6b84200fa799888a4e27d24411f6363623e3df6d7b32`) returned exit 1 and rows 12–16:
   - d6: RECONSTRUCTED
   - d7: RETROACTIVE
   - d8: RETROACTIVE
   - d9: BLOCKED
   - d10: RECONSTRUCTED

   This supplies the intended verified-prefix/max-count arm without future evidence.

6. **P16-P3r remains refuted, for a different missing input.** At head, the committed contract now has the owner-set empty `code_allowlist`, but fetching `library/policy_log.jsonl` at `7c61127` returns not found. Keep R6: an absent log is missing evidence, not proof of zero activations. If the owner confirms that zero activations is the intended repository fact, record it as a literal empty log and then rerun; otherwise P16-P3r must stay refuted. I took no owner-gated action.

7. **Limits.** This checked the C9.1 registration, a scratch positive arm, the committed contract shape, and the referenced path at current head. I did not inspect or execute the implementation under review, did not change the branch, did not decide the owner’s evidence fact, and did not validate device behavior.

**EN summary:** C9.1 fixes the prior exit and duplicate-identity issues. Before repair, freeze G14 so future policy-log rows cannot validate earlier decisions or advance the prefix high-water mark, replace S39c with the causally valid arm above, and obtain the owner’s explicit decision on whether an empty policy log should be committed. No merge or policy activation.
