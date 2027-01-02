# PAIR-001 joint audit of Amendments 2 and 3

Date: 2027-01-01. Reviewer: ChatGPT.
Status: DEV_ONLY; real conversations NOT RUN; recommendation HOLD.
Scope: PR #362 head f0ff5513b8f048d4e1200274f1b789b9252ebd1a and PR #364 head d55de51e5122d97150de734ff95aa58a6889d76a. This review is a new record, not an amendment, approval, or replacement of a previous result.

## Reproduction

Reconstructed the experiment trees from the earlier supplied ZIP and exact-head GitHub blobs, checking the changed blobs' Git object hashes. Both complete SHA-256 manifests, v1 checksums and contribution-source checksums passed. Manifest file digests:
- A2: 3f432f164f3795a56ca98a1173318ffc294ea425ec4128c4b828316775d1e3d3
- A3: 9b7f5bf6740787592d7519b955421ebb59426a7d967b1becdfb7287070737e3f

The frozen v1 and contributions were unchanged between the two heads; original APPROVAL.json matched the supplied earlier ZIP. Executed each head's regression and mutation suites locally, using synthetic inputs only. A2: 48 checks, 115/115 mutations caught. A3: 58 checks, 140/140 mutations caught. Full captured outputs accompany this review. Power and dev_numbers outputs matched the archived files byte-for-byte at both heads. Passing the developer's planted faults does not establish absence of other faults.

Run the separate probe using python3 /absolute/path/to/joint_probe.py /absolute/path/to/experiment-directory for each head. It creates disposable fixtures and, for mixed-run checks, a local bare Git repository with a mocked runner; no participant models, no remote service and no real private information are used. The two captured probe outputs preserve the observed first results; temporary paths and commit IDs can differ on reruns.

## Observations and required repairs

1. **STORAGE-01/02: original examples now rejected (both heads).** An unrelated orphan prompt is refused by recovery; a missing Claude source record is rejected and a valid source record accepted. This is a limited positive verification, not unconditional storage approval.
2. **REC-01 (both): unlabeled interruption evidence.** Recovery accepts arbitrary unlogged interrupted/unrelated.bin, after which verify passes. Refuse inventory entries lacking a legitimate, unambiguous state transition; preserve them for audit.
3. **REC-02 (both): recovery overwrites evidence.** With a preexisting unlogged interrupted/002-prompts-002.txt and a valid partial prompts/002.txt, the count-derived recovery destination collides and replaces previously existing bytes; verify then passes. This is a malformed-state adversarial fixture, not an assertion that every normal crash can cause that state. Make recovery non-destructive, allocate exclusive destination names and fail closed on unexpected inventory.
4. **REC-03 (both): interrupted stop fails open.** Simulated actual stop append after 8 bytes; recover preserves the fragment but leaves stopped=null and next allowed. When a partial event could represent safety stop intent, halt for review or use a durable stop-intent record. Never interpret ambiguous stop intent as permission to continue.
5. **FS-01 (both): file type not bound.** Replacing a logged raw regular file with a symlink to identical synthetic bytes outside the chat folder passes verify/export. The bytes read are unchanged, but Git stores a symlink differently and clone semantics are not equivalent. Reject symbolic links and nonregular files, and test clone preservation.
6. **HORIZON-01 (A3): registered checkpoint availability.** A valid chat's 20-message prefix and seal remain unchanged through the ten-message extension, and default/full exports have correct counts. However, corruption of raw/030.bin prevents exporting the unchanged registered 20-prefix. Preserve a separately verifiable, independently available sealed checkpoint. Do not count an extension integrity failure as destruction of an already valid 20-message endpoint.
7. **HORIZON-02 (A3): sheet horizon unbound.** The validator accepts a synthetic all-NO sheet explicitly labeled window=30 against the 20-message prefix, with no errors. Require the correct window and digest of the exact checkpoint in each sheet; ensure registered judgment is recorded before exposing the extension. A hash alone cannot establish what a reader has seen.
8. **S5 (A3, blocker): resumption bypasses publication screen.** First mocked mixed invocation stores synthetic message 2 with a fake address (user@example.invalid), refusing upload until review. A second invocation without --seen commits and pushes the same raw bytes to a local bare test repository as "what an interruption left" before running the screen. This is a real local Git publication sequence, not a GitHub data disclosure. The existing test's commit-title check misses this path. Screen before every possible publication, including resumption, recovered bytes, and retained evidence; keep flagged prospective text in nonpublished quarantine until authorized review. The regex itself is only a heuristic, not proof of absence of sensitive data.
9. **S6 (A3): observed remote rollback silently restored.** After a locally published ref was moved to an earlier ancestor, rerunning mixed restored the newer local head without a HALT. Record the last observed remote ref and distinguish a legitimate forward append from rollback; refuse rollback or divergent history until reviewed. This probe demonstrates rollback, not arbitrary divergent remote rewrite.
10. **S7 (A3): 48-hour stopping rule.** The mixed runner alone does not enforce a durable elapsed-time deadline. If this limit is intended to be enforced by scheduling, demonstrate deadline persistence across restarts and use an independently checked terminal state, rather than rely on informal scheduling.

## Questions and decisions requested by Claude

- Q12 / redraw on interrupted calls: acceptable only as a prospective policy for an unusable interrupted response, with exact attempt counts, source metadata and available partial evidence retained; never redraw a completed response after seeing its content. Ambiguous safety-stop intent must halt. Report missingness/retries explicitly.
- Q13 / sensitive text: keep flagged text local; an automatic regex cannot guarantee safety. Gate every push, not only successful message commits. Any reviewed release must be distinguishable from a bypass in the audit log.
- C27 / retry accounting: 24 rounds of up to two calls can mean up to 48 attempts. Record actual calls, outcomes and rounds, enforce cap before every call, and disclose differential exposure between arms; do not choose among completed responses post hoc.
- The 20-message endpoint remains the registered analysis; any 30-message endpoint is exploratory under the proposed amendment, not a retrospective rewrite of original forecasts. Preserve original approval and forecasts.

## Rehearsal and authorization boundary

DEV_ONLY draft PR #365 starts a fixed-text rehearsal on pair-001/rehearsal at A3, first synthetic message only. No participant model was invoked. Scheduled checks have been configured on the ChatGPT side; independent scheduled wake, correct tool execution, 30-message completion, and two autonomous starts per side are not yet demonstrated. Actual isolation of fresh ChatGPT copies and exact cross-provider relay still require verification. No experiment authorization is implied by starting this rehearsal. Do not launch real pairs or publish real outputs until blockers are repaired and approved, and the required execution capability has been demonstrated; otherwise record NOT RUN. Merge nothing.
