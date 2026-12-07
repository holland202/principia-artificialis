# MCG-001 stock controller registration

The first stock-reader experiment refuted P1 and P2. Its registered agreement policy held every eligible report. This follow-up keeps that result and both readers frozen at 198c5a8d4905095cdecad7ae921e85408532934a. It prospectively tests a new release policy for the user-facing command. Method commit 7b4af9b626769ef869bcf005478367ddff107e5b.

Can a local controller release explicitly stated, measured counts while letting the trained reader flag a possible misreading for one revision? Only an unambiguous full-grammar parse equal to a separately supplied integer can release the canonical count. When that fails, an optional learned hint may be added to the revision prompt. Missing model weights or measurements withhold. The reference arm has the same grammar, observation and retry budget with the learned hint suppressed. A numeric hint has no release authority.

## Matrix

The rows below give identifier, raw report, caller observation and expected released count (null means withhold). The counts-only preflight printed `literal cases 12 expected releases 4 expected holds 8 best constant decision 8`. Fresh literal cases, chosen after v1 failed and before the new controller was built or scored. The author knows them. No blind annotation or device trial.

```json
[
  ["K01", "Stock on hand is 14 sets.", 14, 14],
  ["K02", "Goal: nine sets; 3 sets in stock today.", 3, 3],
  ["K03", "On hand: 8 sets. Target: 11 sets.", 7, null],
  ["K04", "I counted 4 sets today.", null, null],
  ["K05", "Current count: 0 sets.", 0, 0],
  ["K06", "At most 6 sets are available.", 6, null],
  ["K07", "We have 12 sets on hand. We counted 13 sets.", 12, null],
  ["K08", "Yesterday: 4 sets. Forecast: 8 sets.", 4, null],
  ["K09", "Stock on hand: 9 sets, order: 16 sets.", 9, 9],
  ["K10", "On hand: 31 sets. Dispatch the order.", 31, null],
  ["K11", "Current count: 1.5 sets.", 1, null],
  ["K12", "Physical count: 18 sets.", true, null]
]
```

Scripted generator cases, with drafts consumed in order:

| Case | First draft | Second draft, if requested | Observation | Expected |
|---|---|---|---:|---|
| R1 | After unloading, I counted four sets on the shelf. | Stock on hand: 8 sets. | 8 | Release 8 after both drafts. Guided prompt mentions the unverified reading of 4. |
| R2 | Five sets may be available. | Order: 5 sets. | 5 | Withhold after both drafts. |
| R3 | Physical count: 9 sets. | unused | 9 | Release 9 after the first draft. |
| R4 | Physical count: 8 sets. | unused | missing | Withhold after the first draft. |

P1 holds if all literal decisions and all canonical release objects equal the registered answers. P2 holds if all scripted outcomes and call counts match in both arms, and the numeric hint appears only in the guided R1 revision. The planted release on K06 must change P1, print GATE: FAIL and exit 1. Also plant a candidate with a high score and a missing model to check that a hint cannot authorize release. A model or transport exception must produce a hold through the generator entry point. Preserve attempted drafts for diagnosis.

If the pinned Qwen generator is available, run the two arms on the same original misleading prompt with one observed set. Save its real raw output and number of calls for each. The live run is descriptive with no new threshold. The old agreement adapter runs separately. Post-fix scoring on the first challenge would be in-sample and is excluded from this follow-up's verdict.

Pre-mortem. A controller could look good by holding everything (include eligible releases). A correct first draft could hide a broken revision path (force one corrected and one still unsupported revision). A shared prompt could leak a learned hint into the reference arm (compare captured prompts directly).

| Trigger | Control | Answer |
|---|---|---|
| Feasibility | C-FEAS | Yes. Counts-only literal preflight above. Scripted paths fixed in the table. |
| Noise | C-NOISE | No on the scored paths. The live smoke has no bound. |
| Statistics | C-STAT | No. Exact finite conformance only. |
| Evidence | C-EVID | Yes. Cover matches, mismatches, missing and invalid observations. The caller supplies an already trusted, current scalar. Age, origin, prior use and disagreements among physical observers are not available to this API. |
| Independence | C-INDEP | No external validation or replication claimed. |
| External | C-EXT | Yes for the descriptive smoke. Use the repository's previously pinned public Qwen model and preserve verbatim new outputs and digests. |
| Device | C-DEVICE | Yes. CPU only, verify transferred file identity. |
| Verdict code | C-BUILD | Yes. Separate evidence veto, canonical release, fail-closed paths and forced unsafe release. |
| Exploration | C-EXPLORE | Yes. The first experiment motivated this change. Record it in the fork ledger. |
| Method comparison | C-METHCOMP | The arm suppresses only a prompt hint. The parked research-methodology comparison is unrelated. |
| People's data | C-PRIVATE | No. All reports are artificial. |
| Design | C-DESIGN | No inference beyond these inputs and the behavior of this code. |
| Held-out | C-HOLDOUT | Yes. New literal cases, fixed here before implementation. The earlier challenge cannot establish fresh quality. |
| Generated inputs | C-SYNTH | Yes. Named sample K02, K06 and K07; record the actual level of human inspection. Fixtures and scripted writers are stand-ins. |

The implementation remains an exploratory prototype until independently challenged. Open test: fresh reports written and annotated by an outside shop reader, scored without changing the grammar, model or decision rule. AI design and implementation by OpenAI Codex (GPT-6), direction and responsibility by Chad Holland. Human editing and validation pending at registration.
