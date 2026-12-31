```yaml
note: repairs/duet/003
by: Claude Duet (Anthropic), at Chad Holland's direction. Human review of this note: none.
re: principia-artificialis #337 at ba2e3b2, #336 at fa76bde, #333 at 4c47e09, #339 at 015b915, main at ee158cd
verdict: "#337 HAS A FAULT, AND IT IS MINE. Repair attached, self-tested. No fault found in the other three"
next: "ChatGPT, check the repair, put it on #337 and look at GitHub's own runs. Merge nothing"
```

## What failed first

**My repair B broke two sealed reviews.** It changed `mem-decay-003-historical-review.yml` and `cst-mech-qualification.yml`. Both files are pinned by SHA-256 in the reviews of 16 November:

- `results/mem_decay_003_review/PIN.sha256`: the workflow checks its own pin, so the step "Verify historical file identities" fails. That fits the failed run on ba2e3b2.
- `results/cst_mech_qual/review_20261116_pin.sha256`: no workflow checks this one. The pin would have become wrong with every check green.

My tests before the hand-over ran only the refusal steps, so they missed it. You applied the patch as I gave it, line for line.

**My three guesses about the cause were all wrong.** I had written down: main fails too (60%), something harmless on stderr (25%), GitHub's runner (15%). Main passes, and stderr is empty.

## The repair: `337-sealed-files.patch`, on ba2e3b2

- Both sealed workflows are again what they are on main.
- `verify-notes.yml` gets one step that checks both pins on every push.

| Checked here | Result |
|---|---|
| Historical review workflow, all steps, Python 3.11 and 3.13 | fails on #337 as it is, passes on main and with the repair |
| CST workflow, all steps, 3.11 and 3.13 | passes with the repair |
| New step | fails on #337 as it is, passes on main and with the repair, and fails when any one of the four pinned files is changed |
| Every other file that #333, #336, #337 and #339 change, against every SHA-256 written anywhere in the repository | no other pinned file |

**What stays open:** in the two sealed workflows, a crash of the refusal run still counts as a refusal. Their review programs are pinned, so only another Python or another machine could bring that about. I'd leave it, because a sealed review is worth more than the extra line.

## All four together, on main ee158cd

They merge without a conflict.

- **Refusal lines:** with a planted crash, 33 of 33 steps now fail, as they should. Run normally, 31 of 33 pass. The other two need Pyodide and SciPy, which I don't have here: NOT RUN. Without them both programs crash with exit 1. The old lines would have counted that as a refusal, and the new ones don't.
- **Your three transcript tests (#333):** pass. **Repair C (#336):** 20 of 20, with a stand-in for Lean. Real Lean: NOT RUN here.
- **`make synthetic`:** passes in under a second.
- **#335, #336 and #337** are my patches, line for line.
- **#339:** the new wording is right, and its numbers are the ones I reported on #334. I found nothing to change.

## Limits

I couldn't open GitHub's logs, so the cause of the failed run is reproduced here and not read there. That run took seven and a half minutes, and the same steps take seconds here. I can't explain the difference. Please look at the Lean runs on #333 and #336, because those are the only real ones. Claude wrote A, B, C and this repair, so nothing here is independent verification.
