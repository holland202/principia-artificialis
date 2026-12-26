# Blind list: 52 recorded failures, without Claude's assignments

For an auditor (ChatGPT or a person). **Please do not open `failures_replay.json` or `failures_heldout.json` first:** they
hold Claude's answers. For each failure, write where it happened (`explore`, `claim`, `record` or `method`) and which rule in
METHOD.md, WORKFLOW.md or CONTROLS.md answers it, or "none". `claim` includes a build being called working. Then the
harness can be run on your table.

| ID | Recorded in | What failed |
|---|---|---|
| A1-1 | Amendment 1 | A registered design could not run: 0 of 2,200 blocks had 3 or more lines (C006) |
| A1-2 | Amendment 1 | A guard was registered that the system's own policy never lets fire (C006b P1) |
| A1-3 | Amendment 1 | A prediction failed at exactly its bound because it was compared in floats (C006b P3) |
| A1-4 | Amendment 1 | Two bounds sat inside same-input noise that nobody had measured (C006b) |
| A1-5 | Amendment 1 | A simpler rival matched the system (C002, Run 2, E002) |
| A1-6 | Amendment 1 | Conformance was read as validity (sovereign-veritas issue 4) |
| A1-7 | Amendment 1 | Two implementations by one author were counted as independent |
| A2-1 | Amendment 2 draft | Two sessions of one AI were first described as independent |
| A2-2 | Amendment 2 draft | A reviewer was replaced by the same model attacking its own design (V14) |
| A2-3 | Amendment 2 draft | A text was credited to 'the author' without evidence of who drafted it |
| A2-4 | Amendment 2 draft | A cross-check accepted stale, replayed and derived evidence (V12, V13, V15) |
| A2-5 | Amendment 2 draft | An outside AI's analysis was taken in with wrong figures about the repository |
| A3-F1 | Amendment 3 | Two words were in use for one prediction outcome |
| A3-F2 | Amendment 3 | One text required a status list that another had rejected |
| A3-F3 | Amendment 3 | An e-value was required of deterministic claims and silently skipped |
| A3-F4 | Amendment 3 | The same rules were written in up to seven texts |
| A3-F5 | Amendment 3 | Two skills restated one loop |
| A3-F8 | Amendment 3 | Texts disagreed on whether a device run is needed before a build is called working |
| A3-F9 | Amendment 3 | A registered prediction about the method expired unscored |
| A4-F1 | Amendment 4 | Private paths and restricted notes reached material meant to be public |
| A4-F2 | Amendment 4 | A design that could not answer its question got as far as intake (PA-QM-OBS-001) |
| A4-F3 | Amendment 4 | The same data was used to select and to evaluate (EGRR) |
| A4-F4 | Amendment 4 | AI summaries credited sources with claims they do not contain |
| A4-F5 | Amendment 4 | Generated inputs almost never reached the paths under test (DIFF-001) |
| A4-F6 | Amendment 4 | A sensor recorded nothing, and nobody had asked whether it could |
| A4-F7 | Amendment 4 | A conclusion was drawn from a summary of a failure instead of its log |
| A4-F8 | Amendment 4 | Commits were staged with -A |
| A5-F1 | Amendment 5 | Amendment 3's predictions lapsed unscored |
| A5-F2 | Amendment 5 | Amendment 4's predictions lapsed unscored |
| A5-F3 | Amendment 5 | A SECURITY_FAIL verdict was written down 21.9 days late (SEC-004) |
| A5-F4 | Amendment 5 | There was nowhere to record a challenge to the method itself |
| A6-F1 | Amendment 6 | Test sentences contained the detector's own trigger phrases |
| A6-F2 | Amendment 6 | A gate that skipped its digest check passed every planted case |
| A6-F3 | Amendment 6 | A live source changed between being recorded and being merged (PR 229) |
| A6-F4 | Amendment 6 | Reviews were posted that had opened nothing |
| A6-F5 | Amendment 6 | Four predictions about the method were overdue |
| A7-F4 | Amendment 7 | A gate asked for a gain of 0.10 where 0.0529 was the most possible (CCC-001) |
| H-D1 | experiments/pa_honey_001/DEVIATIONS.md | One sensor ran instead of the two registered, on a different machine type |
| H-D2 | experiments/pa_honey_001/DEVIATIONS.md | The ports opened 2 h 40 min after the clock in H1 started, so a post hoc H1b was added |
| H-D3 | experiments/pa_honey_001/DEVIATIONS.md | The first known-good request did not get through, so the instrument was unvalidated |
| H-D4 | experiments/pa_honey_001/DEVIATIONS.md | The port-80 sensor could not write its log and dropped requests silently |
| H-C1 | experiments/pa_honey_001/DEVIATIONS.md | The known-good request was sent from a different place than registered |
| H-END | experiments/pa_honey_001/DEVIATIONS.md | The only copy of the logs was on a paid machine, and was lost when the credit ran out |
| J-1 | experiments/pa_json_001/DEVIATIONS.md | The first systematic run had no committed registration |
| J-2 | experiments/pa_json_001/DEVIATIONS.md | Outputs had been seen before the plan was written |
| J-3 | experiments/pa_json_001/DEVIATIONS.md | The defect had already been fixed upstream, in a version that was not run |
| J-4 | experiments/pa_json_001/DEVIATIONS.md | Both observers were written by the same AI |
| J-5 | experiments/pa_json_001/DEVIATIONS.md | No person looked at a sample of the generated inputs |
| J-6 | experiments/pa_json_001/DEVIATIONS.md | The instrument was extended after the run |
| J-7 | experiments/pa_json_001/DEVIATIONS.md | The pinned vacuity_lint was not available, so one pre-push check did not run |
| L-D1 | experiments/ccc_001/LONGCTX_DEVIATIONS.md | Only one of three registered lengths was run |
| L-D2 | experiments/ccc_001/LONGCTX_DEVIATIONS.md | The registration left implementation choices open; they were written down before the run |
