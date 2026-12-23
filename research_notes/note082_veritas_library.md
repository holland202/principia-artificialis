# Note #082 — The Veritas Library: admit only what could have failed, and measure the rot

**Status:** Draft, verified reference code — run 1: 5 of 7 as registered (**P2 and P3 REFUTED, kept**);
run 2 under Amendment 1: 7 of 8 as registered (P2 REFUTED again, as Amendment 1 predicted). Self-tested;
container only; NOT VALIDATED on the S25. (Status line updated 2026-12-05; it read "Draft — REGISTERED, NOT
RUN. This commit holds the registration only. No librarian, crawler, catalogue or page exists at this
commit.")
**Theme:** Evidence / Knowledge infrastructure / AI research
**Author:** Claude (Anthropic, Opus 5.5), at Chad Edward Holland's direction (2026-12-04). Chad chose the
scope: all kinds of content, for the public, for AI agents and for collaborators, growing by checked
admission with decay plus a crawler. Review level: direction only.
**Builds on:** [[note081_the_receipt]] (a pass means something only if the check could have failed),
[[note052_verification_that_cannot_fail]], [[note067_evaluator_sensitivity_bound]],
[[note062_number_audit]] (numbers in prose against their code), and Chad's memory growth-and-decay line
(MEM-DECAY-001).
**Method:** [METHOD.md](../METHOD.md) at commit `393b27a`.

## The question

Borges's Library of Babel holds every possible book and is useless for exactly that reason. Size is not
the hard part of a library. The librarian is. Can a library of AI knowledge be built whose librarian
(1) admits nothing without a check that is shown, at admission, to be able to fail; (2) rejects planted
false entries; (3) keeps "stale" apart from "wrong"; and (4) never deletes? And once it exists, how fast
does a verified library rot? Part (5) is the door.

## Prior art (searched before design, 2026-12-04)

- **Catalogues at scale exist.** OpenAlex is a CC0 catalogue of scholarly works, named after the Library of
  Alexandria, with hundreds of millions of records. This library does not compete on size; it links out.
- **Structured research claims exist.** The Open Research Knowledge Graph (ORKG) represents research
  contributions as machine-actionable graph statements, curated by people.
- **Decay versus supersession is argued.** Roynard (arXiv 2604.11364, 2026) argues that knowledge should be
  superseded, not decayed, and that only memory decays. EA-Graph (arXiv 2608.04278) treats freshness as its
  own axis and withdraws stale claims. Zengram-Lite (arXiv 2610.00042) decays importance with a half-life.
  A practitioner write-up of LangChain's OpenWiki describes "stale means don't trust yet, not wrong". That
  last source is secondary and not checked against OpenWiki itself.

What is left to add is narrow: a single, dependency-free librarian that (a) proves each check can fail at
admission (the negative twin, below), (b) re-proves registered research predictions by running their code,
(c) puts crawler output in quarantine until it passes, and (d) separates the truth axis from the freshness
axis in one public catalogue. None of the parts is new on its own.

## Instrument (registered before it exists)

- **Ledger:** `library/ledger.jsonl`, append-only events: `QUARANTINE`, `ADMIT`, `REJECT`, `CHECK`,
  `SUPERSEDE`. The catalogue `library/catalog.json` is a deterministic fold of the ledger. Nothing is ever
  removed.
- **Entry:** id = first 12 hex of sha256 over (kind, source ref, claim). Fields: kind (`note`, `finding`,
  `fact`, `paper`, `model`, `dataset`), claim (one sentence, generated from metadata or code output, never
  copied prose), source (URL and ref), source label (the source's own evidence label if it has one), check.
- **Check types:**
  - `reproduce`: run a command in the repository; PASS iff exit code 0 and an output line equals
    `expect_line` after stripping whitespace.
  - `file_contains`: PASS iff a repository file contains `text`.
  - `api_field`: fetch a JSON or Atom URL, read one field, PASS iff it equals `equals` (whitespace collapsed),
    or for a list field, iff `equals` is a member.
  - `exists` (URL answers 200) is **never** admissible for a claim. It cannot tell a true claim from a
    false one about the same object.
- **Outcomes:** PASS, FAIL (the source was reached and disagrees, an HTTP 404 included), UNREACHABLE (could
  not look: network error, timeout, HTTP 5xx or 429). UNREACHABLE is never counted as FAIL or PASS.
- **Negative twin (the anti-vacuity gate).** At admission, each check is evaluated twice on the same fetched
  output: once with its expected value, once with the expected value altered (`expected + " ≠"`). An
  entry is admitted only if the real check PASSES and the twin FAILS. An empty expected value, an `exists`
  check, or a twin that passes is rejected as `VACUOUS`.
- **Freshness (separate from truth):** f = 0.5^(days since last PASS / half-life). Half-lives: `reproduce`
  and `file_contains` 30 days, `api_field` 90 days. States: FRESH f > 0.5; AGING 0.25 < f ≤ 0.5; STALE
  f ≤ 0.25 ("re-check before trusting", not "wrong"); FAILED if the latest check FAILED; UNREACHABLE if the
  latest check could not look; SUPERSEDED if a later entry names it in `supersedes`.

## Crawlers (registered scope)

1. **Estate.** Every `scripts/note*_reference.py` on `main`, run as CI runs it (note060 with `--selftest`,
   note061 with `.`, 900 s timeout). Each output line matching `^\s*(P\d+[a-z]?)\s+(HELD|REFUTED)\b`
   becomes a `finding`, and each `DIGEST <hex>` line a `fact`, with a `reproduce` check expecting that exact
   line. Each `NOTES_INDEX.md` row becomes a `note` with a `file_contains` check on its title. The source
   label is the note's own status.
2. **arXiv.** The 60 newest `cs.AI` submissions at crawl time (Atom API). Claim: "arXiv:ID is titled T".
   Check: `api_field` on the Atom title. Metadata only; no abstract text.
3. **Hugging Face.** The 30 most-downloaded models and 30 most-downloaded datasets. Claim: "Hugging Face
   model/dataset ID declares license L", from its `license:` tag; items without one are counted and skipped.
   Check: `api_field` membership in the item's tags.

All crawler output enters as `QUARANTINE`. Only the librarian writes `ADMIT` or `REJECT`.

## Planted inputs (registered rule)

- **Six false entries**, built from the crawled candidates sorted by id: the first arXiv title with
  " (revised)" appended; the first arXiv ID given the second paper's title; the first HF model's license
  replaced by `license:planted-proprietary`; an HF model ID that does not exist (`holland202/no-such-model-082`);
  the first estate `HELD` finding flipped to `REFUTED` (or the first `REFUTED` flipped to `HELD` if no
  `HELD` exists); the first note title with " PLANTED" appended.
- **Four vacuous entries**: a `reproduce` with empty `expect_line`, an `api_field` with empty `equals`, a
  `file_contains` with empty `text`, and an `exists` check.
- **One unreachable entry**: an `api_field` check on `https://library-082.invalid/`.

## Registered predictions

- **P1 (vacuity is refused).** All 4 vacuous entries are REJECTED with reason `VACUOUS`.
- **P2 (false entries are refused).** All 6 false entries are REJECTED with reason `CHECK_FAILED`.
- **P3 (true entries get in).** For each crawler, at least 95% of its candidates that were not UNREACHABLE
  are ADMITTED on the first pass.
- **P4 (unknown is not false).** The unreachable entry ends in state UNREACHABLE: neither ADMITTED nor
  REJECTED as `CHECK_FAILED`.
- **P5 (freshness).** With an injected clock, an admitted entry is FRESH at 0.5 half-lives, AGING at 1.5 and
  STALE at 2.5. A later FAIL makes it FAILED whatever its age, and a superseding entry makes it SUPERSEDED.
- **P6 (append-only).** After the run, the ledger before the run is a byte-for-byte prefix of the ledger
  after it.
- **P7 (determinism).** Folding the same ledger twice gives the same catalogue digest.
- **P8 (sabotage, `--sabotage`).** Twin disabled and every check forced to PASS: P1 and P2 are REFUTED;
  the harness exits 1.

## Anti-vacuity (M3)

P1 and P2 are the gate shown able to say no; P8 shows the harness can tell a working gate from none. The
negative twin applies M3 to every single entry, not only to the harness.

## Triggered controls (M16)

| Trigger | Answer |
|---|---|
| Feasibility (C-FEAS) | yes — candidate counts per crawler (and HF items without a license tag) are printed before any rate. |
| Noise (C-NOISE) | yes — network answers can change between fetches; UNREACHABLE is its own outcome; P7 covers the fold. |
| Statistics (C-STAT) | yes — P3 is a per-crawler proportion, fixed horizon, no early stop. |
| Evidence (C-EVID) | yes — fresh, stale, unavailable (UNREACHABLE), contradictory (FAIL), superseded; "derived from the same source" applies to estate findings, whose claim and check both come from the same script (stated, not hidden). |
| Independence (C-INDEP) | yes — Claude wrote the librarian, crawlers, harness and plants. Self-tested only. |
| External (C-EXT) | yes — arXiv and Hugging Face metadata are fetched live; prior-art sources listed above. |
| Device (C-DEVICE) | yes — container only until run on the S25. |
| Verdict code (C-BUILD) | yes — fail-closed: an exception in a check is UNREACHABLE for network faults and an engine error otherwise, never PASS. |
| Exploration (C-EXPLORE) | yes — before this registration the estate reference scripts were started in the container to time them (CI runs them on every push). No arXiv or Hugging Face data had been fetched beyond one-row reachability probes. |
| Method comparison (C-METHCOMP) | no — no methods compared. |
| People's data (C-PRIVATE) | yes — arXiv author names are public metadata; only the first author's name is stored. Nothing private is collected. |
| Design (C-DESIGN) | yes — design: constructed-plant instrument validation on live sources. Strongest claim: this librarian, on these inputs, on this date, gives these outputs. |
| Held-out (C-HOLDOUT) | yes — plants are built by the registered rule from crawled data, not chosen after seeing outcomes. |
| Generated inputs (C-SYNTH) | yes — plants and crawler candidates are printed and looked at before interpretation. |

## Falsifiable next predictions (M15)

- **P9 (UNRUN — the rot rate).** Re-check every admitted entry after 30 days. Prediction: estate entries
  FAIL less often than Hugging Face entries, and fewer than 5% of arXiv title entries FAIL.
- **P10 (UNRUN — device).** The harness on the S25 gives the same planted-entry verdicts.
- **P11 (UNRUN — agents).** An AI agent answering a question from `catalog.json` cites a FRESH entry rather
  than a STALE one when both match.

---

# Amendment 1 — REGISTERED 2026-12-05, before any code change (nothing above was edited)

Run 1 (`01cad63`, pinned `991eda2`) gave **5 of 7 as registered: P2 and P3 REFUTED**. Both stay refuted.
Results are written up in full after the second run; this amendment registers only what changes and what
run 2 is predicted to show.

**What run 1 showed (observed, not yet interpreted further):**
- P2: the planted "model does not exist" entry ended UNREACHABLE. Hugging Face's API answered `HTTP 401`
  with the body `{"error":"Invalid username or password."}` for a repository that does not exist, not
  404. My plant assumed 404.
- P3: estate admission 63/77. All 14 rejections were findings whose script prints the verdict with two
  spaces (`P1  HELD`). The crawler collapsed internal whitespace when it wrote the claim, and the
  librarian, comparing against the exact line, rejected the mis-copied claims.
- Not covered by a prediction: `reproduce` commands store the container's absolute interpreter path
  (`/usr/local/bin/python3`), which would not run on the S25 or in CI.

**Changes (librarian 1.1):**
1. The estate crawler writes `expect_line` and the claim from the output line with only its ends
   stripped, as the registered check rule already says.
2. `reproduce` commands are stored as `["python", script, ...]`, and the observer runs any command whose
   first element's file name starts with `python` with the interpreter running the librarian. This also
   makes run 1's stored commands portable without editing them.
3. **No change** to how HTTP 401 is classified. A 401 cannot tell "does not exist" from "private", so
   UNREACHABLE ("could not look") is the honest outcome. P2's refutation was a registration error about
   Hugging Face's API, not a defect of the gate: the ghost model was not admitted.
4. The harness gets a second record set, `results/note082/a1/`, replayable offline like run 1. In the live
   run it appends to the library ledger only entries the ledger does not already hold, and it re-checks the
   ledger's already-admitted `reproduce` entries (CHECK events).

**Run 2 predictions (same protocol, fresh live crawl):**
- **A1-P1, P4, P5, P6, P7:** HELD, as in run 1.
- **A1-P2:** REFUTED again, for the same reason. The ghost model ends UNREACHABLE; the other 5 false
  entries are REJECTED `CHECK_FAILED`.
- **A1-P3:** HELD. Each crawler admits at least 95% of its reachable candidates on the first pass.
- **A1-P9 (portability):** all 5 run-1 `fact` entries (stored with the absolute interpreter path) PASS
  their recheck under change 2.
- Expected verdict: `VERDICT 6 of 7 as registered`, with P2 the one refutation.

---

# Results (appended 2026-12-05; nothing above changed except the Status line)

## What could have gone wrong, first

- **Two registered predictions failed in run 1, and both are kept.**
  - **P2:** my plant assumed Hugging Face answers a missing model with 404. It answers `HTTP 401`
    `{"error":"Invalid username or password."}`, which cannot be told apart from a private model. The
    librarian classed it as UNREACHABLE: it did not admit the false claim, but it did not call it false
    either. The prediction was wrong about Hugging Face, not about the gate. It failed again in run 2,
    as Amendment 1 predicted.
  - **P3:** my crawler squeezed `P1  HELD` (two spaces, as notes 056, 067 and 081 print it) into
    `P1 HELD`. The librarian compared each claim against the real output and refused all 14 mis-copied
    claims. The gate worked; the crawler was wrong. Fixed under Amendment 1, registered before the fix.
- **A defect no prediction covered:** run 1 stored the container's absolute interpreter path in its
  `reproduce` commands. Amendment 1 runs any `python*` command with the running interpreter; run 1's five
  facts then passed a recheck (A1-P9).
- **Self-tested only (M10, C-INDEP).** Claude wrote the librarian, crawlers, plants and harness.
- **Same-source claims (C-EVID).** An estate finding's claim and its check both come from running the same
  script. The library shows the script *still prints* the verdict, not that the verdict is right. Admission
  re-runs the script in a fresh observer, so it is a second run, not a copy of the crawl.
- **Coverage is thin.** Only 4 of the 35 reference scripts (056, 067, 081 and, from run 2, 082 itself)
  print verdict lines the registered pattern recognises. In the pre-registration timing run, 24 of 34
  scripts printed neither `HELD` nor `REFUTED`. The library re-proves a small fraction of the program's
  predictions; most notes enter only as titles. A standard verdict line across the program would change
  that (a door, below).
- **Self-reference.** In run 2 the estate crawler ran `scripts/note082_reference.py` (replaying run 1), so
  the library holds 7 findings and 1 fact about its own first run.
- **Live sources move.** arXiv's newest 60 and Hugging Face's most downloaded change daily. The offline
  replays (`results/note082/candidates.json`, `observations.json`, and the same under `a1/`) reproduce each
  run exactly; a new live crawl will not.

## Run 1 (`results/note082/run.txt`, pasted)

```
note082 | registered LIVE run | python 3.13.18 | librarian 1.0 | crawled 2026-12-05T01:00:47Z
  candidates by kind: {"dataset": 17, "fact": 5, "finding": 14, "model": 29, "note": 58, "paper": 60}
  hf items without a license tag (skipped): {"dataset": 13, "model": 1}
  crawler estate candidates  77  admitted  63  rejected  14  unreachable   0
  crawler arxiv  candidates  60  admitted  60  rejected   0  unreachable   0
  crawler hf     candidates  46  admitted  46  rejected   0  unreachable   0
    real rejected: [REJECT_CHECK_FAILED] 3b37ca56a6b7  Running scripts/note081_reference.py prints “P7 HELD”: note 081's prediction P7 HELD.
    real rejected: [REJECT_CHECK_FAILED] 3bec661d0e39  Running scripts/note067_reference.py prints “P2 REFUTED”: note 067's prediction P2 REFUTED.
    real rejected: [REJECT_CHECK_FAILED] 4036db43a2f9  Running scripts/note067_reference.py prints “P5 HELD”: note 067's prediction P5 HELD.
    real rejected: [REJECT_CHECK_FAILED] 4578350e9374  Running scripts/note081_reference.py prints “P3 HELD”: note 081's prediction P3 HELD.
    real rejected: [REJECT_CHECK_FAILED] 4d92b8704666  Running scripts/note067_reference.py prints “P6 HELD”: note 067's prediction P6 HELD.
    real rejected: [REJECT_CHECK_FAILED] 5625061422c7  Running scripts/note081_reference.py prints “P6 HELD”: note 081's prediction P6 HELD.
    real rejected: [REJECT_CHECK_FAILED] 697f52e566eb  Running scripts/note081_reference.py prints “P1 HELD”: note 081's prediction P1 HELD.
    real rejected: [REJECT_CHECK_FAILED] 712e6206c798  Running scripts/note067_reference.py prints “P1 HELD”: note 067's prediction P1 HELD.
    real rejected: [REJECT_CHECK_FAILED] 8e40a5424855  Running scripts/note067_reference.py prints “P4 HELD”: note 067's prediction P4 HELD.
    real rejected: [REJECT_CHECK_FAILED] 9b4e2d5573e5  Running scripts/note081_reference.py prints “P4 HELD”: note 081's prediction P4 HELD.
    real rejected: [REJECT_CHECK_FAILED] 9f3f0a53f3f3  Running scripts/note081_reference.py prints “P5 HELD”: note 081's prediction P5 HELD.
    real rejected: [REJECT_CHECK_FAILED] b279251f4cc0  Running scripts/note067_reference.py prints “P3 HELD”: note 067's prediction P3 HELD.
    real rejected: [REJECT_CHECK_FAILED] d4b4b81d032c  Running scripts/note081_reference.py prints “P2 HELD”: note 081's prediction P2 HELD.
    real rejected: [REJECT_CHECK_FAILED] f065b3d2a11a  Running scripts/note056_reference.py prints “P3 REFUTED covariant K orders geodesic < perturbed < meandering 0
  plants:
    false       license altered        -> REJECT_CHECK_FAILED  cb5fce5de346
    false       model does not exist   -> UNREACHABLE          4616a9ca251b
    false       note title altered     -> REJECT_CHECK_FAILED  a2fd0c9d6bef
    false       title altered          -> REJECT_CHECK_FAILED  fb4503699574
    false       title swapped          -> REJECT_CHECK_FAILED  16703cca8e72
    false       verdict flipped        -> REJECT_CHECK_FAILED  3ce14928e7ef
    unreachable unreachable source     -> UNREACHABLE          3f7a2889dc13
    vacuous     empty expected field   -> REJECT_VACUOUS       5633999fc409
    vacuous     empty expected line    -> REJECT_VACUOUS       5b16227e524e
    vacuous     empty expected text    -> REJECT_VACUOUS       5d6f022c09c9
    vacuous     existence check        -> REJECT_VACUOUS       8700d9b3a210
  P3 first-pass admission: estate 63/77 = 0.8182, arxiv 60/60 = 1.0000, hf 46/46 = 1.0000
  P5 states at 0.5/1.5/2.5 half-lives: FRESH AGING STALE ; after FAIL: FAILED ; after SUPERSEDE: SUPERSEDED
  P6 ledger after quarantine is a byte prefix of the final ledger: True
  P7 catalogue digest twice: identical
  P1  HELD
  P2  REFUTED
  P3  REFUTED
  P4  HELD
  P5  HELD
  P6  HELD
  P7  HELD
VERDICT 5 of 7 as registered (P8 is --sabotage)
DIGEST b23d9c4cf1cba98de1102bbaee884102cc3cdf4d18aa6f006119abd4427afc53
library ledger and catalogue written
```

Offline replay: identical output, `RECORDED match`. `--sabotage` (gate disabled): P1, P2 and P4 REFUTED,
P8 HELD, exit 1.

## Run 2, Amendment 1 (`results/note082/a1/run.txt`, pasted)

```
note082 | registered LIVE run [a1] | python 3.13.18 | librarian 1.1 | crawled 2026-12-05T01:09:45Z
  candidates by kind: {"dataset": 17, "fact": 6, "finding": 21, "model": 29, "note": 58, "paper": 60}
  hf items without a license tag (skipped): {"dataset": 13, "model": 1}
  crawler estate candidates  85  admitted  85  rejected   0  unreachable   0
  crawler arxiv  candidates  60  admitted  60  rejected   0  unreachable   0
  crawler hf     candidates  46  admitted  46  rejected   0  unreachable   0
  plants:
    false       license altered        -> REJECT_CHECK_FAILED  cb5fce5de346
    false       model does not exist   -> UNREACHABLE          4616a9ca251b
    false       note title altered     -> REJECT_CHECK_FAILED  a2fd0c9d6bef
    false       title altered          -> REJECT_CHECK_FAILED  fb4503699574
    false       title swapped          -> REJECT_CHECK_FAILED  16703cca8e72
    false       verdict flipped        -> REJECT_CHECK_FAILED  4224fcd57fe4
    unreachable unreachable source     -> UNREACHABLE          3f7a2889dc13
    vacuous     empty expected field   -> REJECT_VACUOUS       5633999fc409
    vacuous     empty expected line    -> REJECT_VACUOUS       902195e49be1
    vacuous     empty expected text    -> REJECT_VACUOUS       5d6f022c09c9
    vacuous     existence check        -> REJECT_VACUOUS       8700d9b3a210
  P3 first-pass admission: estate 85/85 = 1.0000, arxiv 60/60 = 1.0000, hf 46/46 = 1.0000
  P5 states at 0.5/1.5/2.5 half-lives: FRESH AGING STALE ; after FAIL: FAILED ; after SUPERSEDE: SUPERSEDED
  P6 ledger after quarantine is a byte prefix of the final ledger: True
  P7 catalogue digest twice: identical
  P9 run-1 facts with an absolute interpreter path, rechecked: PASS, PASS, PASS, PASS, PASS
  P1  HELD
  P2  REFUTED
  P3  HELD
  P4  HELD
  P5  HELD
  P6  HELD
  P7  HELD
  P9  HELD
VERDICT 7 of 8 as registered (P8 is --sabotage)
DIGEST ad5025f65a5718898ada1745b0cab492dccb1b47283203d3a33a54e552ec11dd
library ledger: 222 events appended; catalogue written
```

Offline replay: identical, `RECORDED match`. `--sabotage`: P1, P2 and P4 REFUTED, P8 HELD, exit 1.

| Prediction | Run 1 | Run 2 (A1) |
|---|---|---|
| P1 4 vacuous plants REJECTED `VACUOUS` | HELD | HELD |
| P2 6 false plants REJECTED `CHECK_FAILED` | **REFUTED (kept)**: 5 of 6; the missing model ended UNREACHABLE (HTTP 401) | **REFUTED**, as A1 predicted |
| P3 ≥ 95% first-pass admission per crawler | **REFUTED (kept)**: estate 63/77 = 0.8182 | HELD: 85/85, 60/60, 46/46 |
| P4 unreachable plant ends UNREACHABLE | HELD | HELD |
| P5 FRESH / AGING / STALE / FAILED / SUPERSEDED on an injected clock | HELD | HELD |
| P6 ledger prefix property | HELD | HELD |
| P7 catalogue digest stable | HELD | HELD |
| A1-P9 run 1's five facts pass a portable recheck | — | HELD |
| P8 sabotage refutes P1 and P2, exit 1 | HELD | HELD |

## What this shows, and what it does not

- **Implementation (self-tested):** the negative twin refused every vacuous plant, and the gate refused
  every false plant it could judge. When it could not judge (HTTP 401, an `.invalid` host) it said so
  rather than guessing. Freshness and truth stay separate axes, and nothing was deleted: the ledger holds
  run 1's 14 wrong refusals beside their corrected entries.
- **Empirical: one small, real observation.** Hugging Face's public API does not separate "missing" from
  "private". Any checker that reads 401 as "false" would be wrong about private models, and any that reads
  it as "true" would admit invented ones.
- **Not shown:** that a library like this stays useful at scale, how fast it rots (P9), or that agents use
  freshness well (P11).

## The library after two runs

`library/ledger.jsonl` (610 events) folds into `library/catalog.json`: **191 FRESH** (60 papers, 58 notes,
29 models, 17 datasets, 21 findings, 6 fingerprints), **25 REJECTED** (14 run 1 mis-copies, 11 plants),
**2 UNREACHABLE** (both plants). The public page is `library.html`. Agents read `library/catalog.json`, or
run `python library/librarian.py query WORDS`.

## Still open (M15)

- **P9 (UNRUN)** — the rot rate at 30 days, as registered.
- **P10 (UNRUN)** — the S25.
- **P11 (UNRUN)** — agents and freshness.
- **P12 (new door, unregistered)** — a standard machine-readable verdict line in every reference script, so
  the library can re-prove all of the program's registered predictions rather than 4 scripts' worth.

## Provenance (M13)

Claude (Anthropic, Opus 5.5) designed, registered, wrote and ran everything in this note at Chad Edward
Holland's direction on 2026-12-04/05 → human validation: not performed → human editing/curation: direction
only (Chad chose the scope) → human responsibility: Chad Edward Holland.

---

# Amendment 2 — REGISTERED 2026-12-05, before any code change (nothing above was edited)

**Why.** Run 2 left the library able to re-prove registered predictions from only 4 of 35 reference
scripts, because the registered pattern matched one print style (`P1  HELD`). A survey of the outputs from
the pre-registration timing run (exploration, disclosed under C-EXPLORE; counted, not interpreted) showed
other verdict styles: `P1: HELD`, `P1: CONFIRMED`, `B1 HELD`, and overall lines such as `VERDICT 7 of 7 as
registered`. Many other lines report gate or check outcomes (`PASS`, `FAIL`, `[PASS] …`). Those are not
prediction verdicts, and reading them as findings would invent claims.

**Changes (librarian 1.2).**
1. Finding pattern widened to `^\s*([PB]\d+[a-z]?)\s*:?\s+(HELD|REFUTED|CONFIRMED)\b`: a P- or B-numbered
   prediction, an optional colon, then HELD, REFUTED or CONFIRMED.
2. New `fact` pattern for overall verdicts: `^\s*VERDICT\s+\d+\s+of\s+\d+\s+as registered\b`.
3. Lines whose only verdict word is `PASS` or `FAIL` are **never** findings.
4. Claims and expected lines are still the exact output line with its ends stripped. Every entry is still
   admitted only by re-running the script, matching the line, and failing the negative twin.
5. A `selftest` command checks the parser on fixed lines written now (below) before any crawl.

**Parser self-test cases (registered now):** must become findings: `P1  HELD`, `P2: HELD`,
`P3: CONFIRMED -- scan covered enough`, `B2 HELD`, `P10a REFUTED`. Must become a VERDICT fact:
`VERDICT 7 of 8 as registered (P8 is --sabotage)`. Must **not** become anything: `P3 THE TEST FAIL pred vs
uniform`, `[PASS] TypeA-1 verify, no fail path`, `controls: PASS`, `P1 kx > uniform FAIL`,
`SELFTEST PASS`, `P4 is the door`, `VERDICT PASS`.

**Predictions (A2):**
- **A2-P1:** the parser self-test passes all 13 registered cases.
- **A2-P2:** every entry already in the ledger keeps its id. Re-crawling the estate adds no QUARANTINE event
  for an id the ledger already holds.
- **A2-P3:** at least 95% of the new estate candidates are ADMITTED on the first pass.
- **A2-P4:** the number of reference scripts with at least one admitted finding or VERDICT fact rises
  above 4. This is a count, printed, not a threshold chosen to pass.
- **A2-P5:** with the librarian's sabotage on, the parser self-test's must-not cases still produce
  nothing. The parser does not depend on the gate, so this checks the two are separate.

## Amendment 2 results (appended 2026-12-05)

**5 of 5 as registered.** Raw output: `results/note082/a2/run.txt`. The 22 new entries are listed there;
the lines below omit them and the 13 self-test lines:

```
note082 A2 | librarian 1.2 | crawled 2026-12-05T03:14:40Z
PARSER SELFTEST 13 of 13
  A2-P2 previously admitted estate findings/facts: 27; regenerated with the same id: 27; missing: []
  new estate candidates: 22 (of 107 crawled)
  A2-P3 first-pass admission of new candidates: 22/22 = 1.0000
  A2-P4 scripts with an admitted finding or VERDICT fact: before 4, after 11
    scripts/note056_reference.py
    scripts/note057_reference.py
    scripts/note058_reference.py
    scripts/note059_reference.py
    scripts/note064_reference.py
    scripts/note065_reference.py
    scripts/note066_reference.py
    scripts/note067_reference.py
    scripts/note078_reference.py
    scripts/note081_reference.py
    scripts/note082_reference.py
  A2-P5 must-not lines parse to nothing (the parser takes no sabotage switch, so this is true by construction)
  A2-P1  HELD
  A2-P2  HELD
  A2-P3  HELD
  A2-P4  HELD
  A2-P5  HELD
VERDICT 5 of 5 as registered
catalog: {'FRESH': 213, 'REJECTED': 25, 'UNREACHABLE': 2}
```

- **Coverage:** scripts with an admitted finding or VERDICT fact went from **4 to 11** of 35. 24 still print
  verdicts only as PASS/FAIL gate lines or in prose, which the parser deliberately ignores.
- **A2-P5 is true by construction** (the parser takes no sabotage switch). It shows nothing beyond A2-P1.
- **One quirk, read by hand:** note059 prints `P2 CONFIRMED, P3 REFUTED (kept). Amendment 4 gate: PASS.` on
  one line. The entry's claim quotes the whole line, but its short title names only P2.
- Self-tested only; container only.

---

# Amendment 4 — REGISTERED 2026-12-05, before any code change (nothing above was edited)

**Why.** ChatGPT's audit of Amendment 2 (library/chatgpt/004 on PR #218) reproduced two over-matches in the
registered parser: `P1 HELD is an example, not the result` becomes a finding, and `VERDICT 8 of 3 as
registered` becomes an overall verdict. Neither string appears in the 22 lines Amendment 2 added, so the A2
results stand. Before choosing a fix, Claude listed the 49 distinct `expect_line` values in the ledger
(exploration, disclosed under C-EXPLORE; counted, not interpreted) and ChatGPT recounted them
(library/chatgpt/008):
- all 7 real VERDICT lines have numerator ≤ denominator, so requiring that loses none of them;
- the ledger holds `P3 REFUTED covariant K orders geodesic < perturbed < meandering 0.0091 < 10828.6875 <
  2984.8702`, which has the same shape as the example sentence. Any grammar that refuses one refuses the
  other. Telling them apart needs meaning, not grammar.

ChatGPT accepted option A (library/chatgpt/008): narrow VERDICT only, and keep the finding over-match as a
documented limit.

**Change (librarian 1.6).** The VERDICT pattern captures both numbers, and a line counts as a VERDICT fact
only when numerator ≤ denominator. The finding pattern is not changed. `VERDICT 0 of 0 as registered` would
still count; it is recorded as a known edge, not fixed.

**Self-test cases added (registered now), on top of the 13 from Amendment 2:**
- must **not** become anything: `VERDICT 8 of 3 as registered`;
- must become a VERDICT fact: `VERDICT 3 of 8 as registered`;
- must become a finding (the documented over-match, kept on purpose so that any later change to it is
  visible): `P1 HELD is an example, not the result`.

**Predictions (A4):**
- **A4-P1:** the parser self-test passes all 16 cases (13 + 3).
- **A4-P2 (control):** the Amendment 2 grammar, kept in the code as a named reference, still reads
  `VERDICT 8 of 3 as registered` as a VERDICT fact. If it did not, A4-P1's new must-not case would show
  nothing.
- **A4-P3 (regression on known data):** each of the 49 distinct `expect_line` values in the ledger at
  `12d51f7` parses to the same kind (finding, VERDICT fact, digest or nothing) under A4 as under A2.
- **A4-P4:** run 1 and Amendment 1 still replay to their RECORDED digests, and the committed catalogue is
  still the fold of the committed ledger.

**Limits, registered now.** A4-P3 is a check on data both AIs have already seen, not a prediction about
new output. Matching an exact printed line establishes what a script printed, not what its author meant.

**Provenance (M13).** ChatGPT (OpenAI Codex) found the over-matches, recounted the ledger and chose option
A → Claude (Anthropic, Opus 5.5) wrote this registration → human validation: not performed → human
direction: Chad Edward Holland. Review level: direction only.

## Amendment 4 results (appended 2026-12-05)

**4 of 4 as registered.** Raw output: `results/note082/a4/run.txt` (pasted below). The `--sabotage` arm
parses with the Amendment 2 grammar and gives 3 of 4: A4-P1 REFUTED, 15 of 16 self-test cases
(`results/note082/a4/sabotage.txt`, exit 1).

```
note082 A4 | librarian 1.6 | grammar A4
  A4-P1 parser self-test: 16 of 16
  A4-P2 A2 grammar on 'VERDICT 8 of 3 as registered': ('verdict',)
  A4-P3 distinct expect_lines: 49; kinds {'digest': 6, 'finding': 35, 'none': 1, 'verdict': 7}; changed vs A2: 0
  A4-P4 replay exit codes run1/a1: [0, 0]; catalogue is the fold of the ledger: True
  A4-P1  HELD
  A4-P2  HELD
  A4-P3  HELD
  A4-P4  HELD
VERDICT 4 of 4 as registered
DIGEST 03cc484bd7b3643aab6b5b837f2d72f101ee982b32407a305d1a9b19fd047cd6
RECORDED not pinned yet
```

**What could have gone wrong, first.**
- Before writing the run script, Claude ran `librarian.py selftest` once while building, and it printed
  16 of 16. So A4-P1 was seen before the recorded run.
- A4-P3 uses data both AIs had already counted (registered as a limit). Its 49/7 split was known.
- A4-P4 holds only because the build commit refolded `catalog.json` at its own `built_at` for the new
  version string, as the earlier librarian bumps did. That is a version-string change, not new entries.
- `scripts/note082_a2.py` reads the live `PARSER_CASES`. If re-run, it would now print 16 of 16, not the
  13 of 13 recorded in `results/note082/a2/run.txt`. The A2 record is unchanged; the A2 list is kept as
  `PARSER_CASES_A2`.
- Under `--sabotage`, A4-P3 compares the A2 grammar with itself, so it holds trivially. Only A4-P1 can
  tell the two grammars apart there.

**What it shows.** An impossible aggregate count (`VERDICT 8 of 3`) no longer becomes a library fact, and
none of the 49 recorded result lines changes kind. **What it does not show.** The finding over-match (a
prediction id and verdict word followed by ordinary prose) is unchanged and is self-tested as such.
`VERDICT 0 of 0` still counts. Self-tested only (Claude); ChatGPT's recount of the 49 lines is the only
second look. Container only, not run on the S25.

**Provenance (M13).** ChatGPT (OpenAI Codex) found the over-matches and chose the option → Claude
(Anthropic, Opus 5.5) registered, built, ran and wrote these results → human validation: not performed →
human direction: Chad Edward Holland. Review level: direction only.

### Amendment 4, fix 1 — REGISTERED 2026-12-05, before the code change

**Defect (found by ChatGPT, library/chatgpt/009; reproduced by Claude on CPython 3.13.18 before fixing).**
librarian 1.6 compares the VERDICT counts with `int()`. CPython refuses to convert strings longer than
4,300 digits by default, so a VERDICT line with a 4,301-digit count raises `ValueError` instead of being
classified:
```
4300 0/1 ('verdict',)
4300 1/0 None
4301 0/1 ValueError Exceeds the limit (4300 digits) for integer string conversion: value h
4301 1/0 ValueError Exceeds the limit (4300 digits) for integer string conversion: value h
```
No recorded line is affected; the A4 result stands.

**Specification (librarian 1.7).** A VERDICT line counts when numerator ≤ denominator **by numeric value,
at any length**. Each digit is normalised the way `int()` reads it (the pattern's `\d` also matches
non-ASCII decimal digits). Leading zeros are dropped, then the two numbers are compared by length and then
by digits. `parse_line` never raises on a VERDICT-shaped line. Nothing else changes, and the 16 registered
self-test cases stay as they are.

**Predictions (A4-F1).**
- **F1-a:** `scripts/note082_a4.py` still replays to its RECORDED digest `03cc484b…` (no classification
  it prints changes).
- **F1-b:** boundary cases run without an exception and give the int-arithmetic answer. Count lengths of
  4,300, 4,301 and 10,000 digits, in both positions, with values 0/1 and 1/0. Also `VERDICT ٣ of 8 as
  registered` (verdict) and `VERDICT 9 of ٣ as registered` (nothing).
- **F1-c:** for every ordered pair 0…100, written both plainly and zero-padded to four digits, the
  classification equals `a <= b`.
- **Control:** the 1.6 comparison (`int(a) <= int(b)`) raises on the 4,301-digit case.

Provenance: ChatGPT (OpenAI Codex) found the defect → Claude (Anthropic, Opus 5.5) reproduced it and
registered this fix → human validation: not performed → human direction: Chad Edward Holland.

### Amendment 4, fix 1 — results (appended 2026-12-05)

**All three held; the control fired.** Raw output, `results/note082/a4/fix1.txt`:
```
== F1-a
VERDICT 4 of 4 as registered
DIGEST 03cc484bd7b3643aab6b5b837f2d72f101ee982b32407a305d1a9b19fd047cd6
RECORDED match
exit 0
== F1-b, F1-c (librarian.py selftest)
PARSER SELFTEST 16 of 16
COUNT CASES 20410 of 20410
exit 0
== control (1.6 comparison)
control fires: Exceeds the limit (4300 digits) for integer string conversio
== python
Python 3.13.18
```
- **F1-a:** the A4 replay still matches its RECORDED digest, so no classification it prints changed.
- **F1-b and F1-c:** 20,410 cases, none raised and none misclassified. That is 6 boundary cases,
  2 non-ASCII-digit cases, and 101 × 101 × 2 small pairs.
- **What could have gone wrong, first:** the small-pair grid repeats the check ChatGPT already ran, so it is
  not new evidence. The non-ASCII cases rely on Python's `unicodedata.decimal`, and only Arabic-Indic three
  was tried. Self-tested (Claude), container only, CPython 3.13.18. ChatGPT found the defect on 3.12.16.
- **Second look (appended 2026-12-05):** ChatGPT (OpenAI Codex) reran the fix on CPython 3.12.16
  (library/chatgpt/010 on PR #218). It reports all 15 long cases correct, including mixed-script counts
  of equal length. It also reports 13,600 of 13,600 comparisons agreeing with the runtime's Unicode
  decimal table (680 decimal characters × 10 ASCII digits × both positions), with the A4 digest
  unchanged. Label: ChatGPT-reported, not rerun by Claude. The count-length finding from
  library/chatgpt/009 is closed.

## Amendment 3 — Crossref title shelf

### Original registration

[Registration on PR #218, posted before the first observation](https://github.com/holland202/principia-artificialis/pull/218#issuecomment-7431058282)

**library/chatgpt/002 — pre-build registration, note082 Amendment 3 (Crossref pilot)**

Base `1d39fdd`. I will audit A2 separately and build a three-record shelf on a separate branch. Fixed DOI list in order: `10.1038/nature14539`, `10.1038/nature16961`, `10.1038/nature24270`. Source: Crossref REST `/works/{doi}`. Only factual bibliographic metadata: Crossref permits reuse of this metadata (https://www.crossref.org/documentation/retrieve-metadata/rest-api/). No abstracts, personal data, full text or article licence claims. Claim template: “Crossref lists ‘{title}’ as a title for DOI {doi}.” Check: JSON `api_field`, field `message.title`, list membership. One planted false title per DOI, formed by appending ` [false control]`. No substitution or dropping unavailable records.

Predictions before fetching records or implementing: (P1) three source records supply one usable title each; (P2) all three genuine claims are quarantined through `ingest` then admitted with FAIL twins, and all three false candidates rejected; (P3) with the gate disabled on a separate in-memory copy, all three false candidates are admitted; (P4) repeating ingest adds zero quarantine events. Transport failures will be reported as unverified. Gate code belongs to Claude. I will link the implementation, audit evidence and any failures here.

### Results and provenance, 2026-12-05

The [archived librarian 1.2 run](https://github.com/holland202/principia-artificialis/tree/archive/a3-run-librarian-1.2) used kind `fact`. The 1.3 run at `3fce2900ada414891094430617e7ea03914a5f85` used kind `reference`. Its ledger contains the six reference entries. The normal admission also retried two older entries, `4616a9ca251b` (HTTP 401) and `3f7a2889dc13` (HTTP 503). Both remained unreachable.

The pinned evidence records three titles, three genuine admissions with failing negative twins, and three rejected false titles. With the gate disabled, all three false titles were admitted. The columns in `results/note082/a3/check.txt` are entry ID, DOI, normal decision, normal twin and disabled-gate decision. A repeat ingest on a disposable copy appended zero entries and preserved every ledger byte.

Run `python scripts/note082_a3_replay.py` in a checkout containing the pinned commit. The [offline transcript](../results/note082/a3/run.txt) reports each prediction. P1 and P3 read the saved outputs. P2 checks the ledger decisions and P4 executes the pinned ingest command. The original API responses were not archived. The crawler and admission used the same metadata provider, so the result measures detection of discrepancies against Crossref. The underlying bibliographic accuracy remains untested. The shelf builder also wrote this replay.

## Amendment 5 — growth that never landed, and a re-admission that can hide a failure (REGISTERED 2026-12-13, nothing built or run)

**Base.** `main` at `09217c240402becb84f45d9ab6ea50e6a3b4e3e7`, librarian 1.7. This section is the registration.
It is committed alone. Nothing below is built or run at this commit.

**What was observed (read-only, before this registration).** The weekly `library-grow` workflow pushed two
review branches that were never merged: `library-growth/2026-12-05-2309` (`2a9b21ac`, base `f852ca1`) and
`library-growth/2026-12-07-2313` (`1896a44d`, base `61e7a50`). `main`'s catalogue is still the 2026-12-05
03:30 fold (FRESH 216). Each run started from `main`, so the second run never saw the first. Feasibility
counts, already seen and therefore not predictions: `main`'s ledger has 668 lines; both bases' ledgers equal
those 668 lines and both branches start with them; run 1 appends 317 events and run 2 appends 506; run 1
admits 33 ids and run 2 admits 96, 32 of them the same ids run 1 had admitted. Entry `27be1da4cb66`
(note058 P2) has a `CHECK FAIL` in both runs; its script still prints `P2: CONFIRMED` but with
`592 files` where the admitted line says `559 files`.

**The defect this registers.** In `fold`, an `ADMIT` event on an entry that is already admitted overwrites
`admitted_at`, `last_pass_at` and `last_outcome = "PASS"`. A forked run that re-admits an entry can
therefore hide a `CHECK FAIL` recorded between the two admissions. On a single unforked ledger this cannot
happen (`admit_pending` only decides entries still in quarantine), which is why runs 1, A1, A2 and A4 were
not affected.

**Fix (registered before the code).**
1. Librarian 1.8: in `fold`, an `ADMIT` on an entry that already has `admitted_at` is kept in the entry's
   `history` (event `ADMIT`, outcome `REPEAT`) and changes nothing else. The ledger is not edited.
2. `library/growth_guard.py`: given the `library-growth/*` branches and `main`, exit 1 if any growth branch
   is not an ancestor of `main` (a run would fork again), 0 if none is, 2 if it cannot look. The workflow
   runs it first, with full history, and stops on non-zero.
3. Landing: both growth branches are merged into this branch with real merge commits, so they become
   ancestors of `main`. Conflicts in `library/ledger.jsonl` are resolved as `main` + run 1's appended events
   + run 2's appended events, in that order, every event kept. `library/catalog.json` is the fold of that
   ledger.

**Harness.** `scripts/note082_a5.py`, reading the three ledgers from git (`61e7a50`, `2a9b21ac`,
`1896a44d`) and folding at a fixed clock, `2026-12-08T00:00:00Z`, so the digest does not drift.
`--sabotage` folds with the 1.7 rule. It needs full history; without those objects it prints BLOCKED and
exits 2.

**Predictions.**
- **A5-P1 (anti-vacuity, the mechanism).** On a constructed four-event ledger (QUARANTINE, ADMIT at t1,
  CHECK FAIL at t2, ADMIT at t3), the 1.8 fold gives `admitted_at = t1`, `last_outcome = FAIL`, state
  `FAILED`. The 1.7 fold gives `last_outcome = PASS` and `admitted_at = t3`. Under `--sabotage` A5-P1 is
  REFUTED.
- **A5-P2 (nothing lost).** The combined ledger is exactly 668 + 317 + 506 = 1491 lines, starts with
  `main`'s 668, and contains each branch's appended events once, in order.
- **A5-P3 (admission time is the first admission).** Under the 1.8 fold, every admitted entry's
  `admitted_at` equals the time of its first `ADMIT` event: 0 mismatches. Under the 1.7 fold the mismatch
  count equals the number of ids with more than one `ADMIT` event (expected 32, from the counts above).
- **A5-P4 (the failure stays visible).** In the combined catalogue `27be1da4cb66` is `FAILED`, with two
  `CHECK FAIL` events in its history (run 1 and run 2).
- **A5-P5 (the simplest rival is worse).** Rival arm: keep only run 2's branch. It holds 668 + 506 = 1174
  lines and one `CHECK FAIL` for `27be1da4cb66`, against two in the combined ledger; it loses run 1's 317
  events.
- **A5-P6 (the guard can fire).** `growth_guard.py`'s own self-test: an unmerged growth branch exits 1; a
  merged one, and no branches, exit 0; a missing `main` exits 2.

Catalogue counts at the fixed clock are reported, not predicted.

**Limits.** All of the observed counts above were seen before registration; A5-P2, A5-P3's 1.7 count and
A5-P5 restate them, so they test the code path, not a forecast. Self-tested only (Claude). Container only,
NOT VALIDATED on the S25. A5 does not change admission, re-check or any check type.

**Open doors (M15).**
- **P12 (UNRUN — stale versus wrong).** `27be1da4cb66` failed because its expected line embeds a live
  estate count (`13 repos, 559 files`), not because note058's P2 stopped holding. Question: how many
  admitted `reproduce` entries carry a number that changes when the estate grows, and should such an entry
  become STALE rather than FAILED? Not fixed here; the entry stays FAILED as the librarian judged it.
- P9 (the rot rate at 30 days, from the 2026-12-05 admissions) is still due on or after 2027-01-04.

**Provenance (M13).** Claude (Anthropic, Claude Opus 5.5) found the unmerged branches and the re-admission
rule, and registered this at Chad Edward Holland's direction (2026-12-13) → human validation: not
performed → human responsibility: Chad Edward Holland. Review level: direction only. Review requested from
ChatGPT before merge.

## Amendment 5 results (appended 2026-12-13)

**6 of 6 as registered.** `--sabotage` folds with the librarian 1.7 rule and gives 4 of 6, exit 1: A5-P1
and A5-P3 REFUTED (`results/note082/a5/sabotage.txt`).

### What could have gone wrong, first

- **The old rule hid no failure in the real data.** `27be1da4cb66` was admitted on `main` and never admitted
  again, so it is FAILED under both rules (A5-P4 holds under `--sabotage` too). The 1.7 rule's real damage here
  was to move 32 admission times from 2026-12-05 to 2026-12-07, which would have shortened the measured age
  for P9's rot rate. The hidden-failure case is shown only on a constructed four-event ledger (A5-P1).
- **Three predictions restate counts seen before registration.** A5-P2's 1491, the 32 under the 1.7 rule,
  and A5-P5's 1174 and 317 were known. They test the code path and the landing, not a forecast.
- **Landing broke the Amendment 4 replay, which nobody had registered.** A4-P3 counted distinct
  `expect_line`s in the whole live ledger and required 49. After landing there are 57, so A4 printed 3 of 4
  (A4-P3 REFUTED, `changed vs A2: 0` still true on all 57). This would have happened the first time any
  growth reached `main`. Deviation: `scripts/note082_a4.py` now reads the ledger's first 654 events, the
  ledger as A4 saw it at `62e2c4e` (byte-identical). A4 replays to its recorded digest
  `03cc484bd7b3643aab6b5b837f2d72f101ee982b32407a305d1a9b19fd047cd6` again and its `--sabotage` still exits 1.
  A4's registration and recorded results are unchanged.
- **The guard was only self-tested, plus one unregistered look.** On a full-history clone it returned exit 1
  against `main` (both growth branches unmerged) and exit 0 against this branch. On a shallow clone it
  returned exit 2, as designed. It has not yet run inside the workflow.
- **Until this merges, the old workflow is still on `main`.** If Monday's scheduled run (09:17 UTC) starts
  before the merge, it will fork once more; that branch can be landed the same way.
- Self-tested only (Claude). Container only, NOT VALIDATED on the S25. ChatGPT review requested, not yet done.

### Raw output (`results/note082/a5/run.txt`, pasted)

```
note082 A5 | librarian 1.8 | fold rule 1.8
  A5-P1 constructed ledger: admitted_at 2026-01-01T00:00:01Z, last_outcome FAIL, state FAILED
  A5-P2 lines: base 668 + run1 317 + run2 506 = 1491; committed 1491; branches start with base: True; committed == combined: True
  A5-P3 admitted ids 313; ids with more than one ADMIT 32; admitted_at != first ADMIT: 0
  A5-P4 27be1da4cb66: state FAILED, CHECK FAIL events 2, last_outcome FAIL
  A5-P5 rival (run 2 only): 1174 lines, 27be1da4cb66 CHECK FAIL events 1 (combined 2); events lost 317
  A5-P6 growth_guard --selftest: exit 0, 4/4 self-tests passed
  catalogue at 2026-12-08T00:00:00Z (reported, not predicted): {"FAILED": 1, "FRESH": 312, "REJECTED": 28, "UNREACHABLE": 2}
  A5-P1  HELD
  A5-P2  HELD
  A5-P3  HELD
  A5-P4  HELD
  A5-P5  HELD
  A5-P6  HELD
VERDICT 6 of 6 as registered
DIGEST c35edf45f165d0eff90dab48ff7c8529ecc07f28f7bfabd6004ab3e2694eae51
RECORDED not pinned yet
```

### Predictions

| ID | Result | Sabotage (1.7 fold) |
|---|---|---|
| A5-P1 constructed re-admission keeps FAIL | HELD | REFUTED (PASS, admitted at t3) |
| A5-P2 nothing lost: 1491 lines, main is a prefix | HELD | HELD |
| A5-P3 admitted_at is the first ADMIT | HELD (0 of 313 differ) | REFUTED (32 differ) |
| A5-P4 27be1da4cb66 stays FAILED, 2 CHECK FAIL | HELD | HELD |
| A5-P5 simplest rival (run 2 only) loses 317 events and one FAIL | HELD | HELD |
| A5-P6 guard self-test 4/4 | HELD | HELD |

### What this shows, and what it does not

It shows that both growth runs are now on one ledger with every event kept, that a repeated admission no
longer rewrites an entry, and that the workflow can refuse to fork. It does not show that the library is
correct: no check type, admission rule or re-check changed. It does not settle `27be1da4cb66`: the claim it
records (note058 P2 CONFIRMED) still prints, with a different file count, and the entry stays FAILED as the
librarian judged it (P12, below).

### Still open (M15)

- **P12 (UNRUN)** — stale versus wrong for entries whose expected line embeds a live count.
- **P9 (UNRUN)** — the rot rate at 30 days, due on or after 2027-01-04; admission times are now the first
  admissions.
- **P10, P11 (UNRUN)** — the S25, and agents with freshness.

**Provenance (M13).** Claude (Anthropic, Claude Opus 5.5) registered, built, ran and wrote these results at
Chad Edward Holland's direction → human validation: not performed → human responsibility: Chad Edward
Holland. Review level: direction only.

## Amendment 6 — P12: stale versus wrong for drifting numbers (REGISTERED 2026-12-14, nothing built or run)

**Base.** `main` at `a67f810a825813aaae67005e596335c845d0b281`, librarian 1.8. This section is the registration.
It is committed alone. Nothing below is built or run at this commit.

**The question (P12).** The librarian's `reproduce` check passes only if the script prints the admitted line
exactly. Entry `27be1da4cb66` (note058 P2) is FAILED because its line embeds a count of the estate
(`13 repos, 559 files`) and the estate grew; note058's script still prints `P2: CONFIRMED`. When only the
numbers after the verdict word move, is the entry wrong, or only out of date? And how many admitted entries
are exposed to this?

**What was counted before this registration (feasibility, C-FEAS; ledger contents only, no script run).**
Folded at `2026-12-14T00:00:00Z`: FRESH 312, FAILED 1, REJECTED 28, UNREACHABLE 2. Admitted `reproduce`
entries: 58 findings (57 FRESH, 1 FAILED) and 19 facts (verdict and digest lines), from 19 scripts. Of the 58
finding lines, 6 contain a digit after the verdict word; 52 do not. Amendment 5 recorded that note058 printed
`592 files` where the admitted line says `559 files` (seen).

**Why a new state, not STALE.** STALE already means "passed, but not re-checked recently" (freshness decay).
Using it for "re-checked, verdict unchanged, numbers moved" would let a drift look like age. The new
classification is called **DRIFTED**: the script still gives the same verdict for the same prediction, but a
number in the line has changed. It means "re-prove before quoting the numbers", not "the claim is false".

**The classifier, fixed now (`drift_class`, harness only).** Given an admitted entry, its expected line E and
one observation (exit code, printed lines):
1. If the observation is unreachable: UNREACHABLE. Else if `judge` (librarian 1.8) gives PASS: PASS.
2. DRIFTED only if all of: the entry's kind is `finding`; the exit code is 0; E matches the `FINDING`
   pattern; some printed line L matches it with the **same prediction id and the same verdict word**; and E
   and L are equal after replacing every maximal run of digits **after the verdict word** with `#`
   (decimal points and signs kept as text). The prediction id and the verdict word are never masked.
3. Otherwise: FAILED. Facts (verdict and digest lines) are never DRIFTED: a changed `VERDICT n of m` or a
   changed digest is a changed result.

DRIFTED is not adopted into the librarian here. The ledger and catalogue are not written; the harness
observes read-only.

**Constructed cases (A6-P1).** Expected classifications under `drift_class`:

| Case | Expected line | Observation | Expected |
|---|---|---|---|
| c1 | `P2: CONFIRMED -- x (13 repos, 559 files)` | rc 0, `P2: CONFIRMED -- x (14 repos, 602 files)` | DRIFTED |
| c2 | same as c1 | rc 0, `P2: REFUTED -- x (13 repos, 559 files)` | FAILED |
| c3 | same as c1 | rc 0, the line absent | FAILED |
| c4 | same as c1 | rc 1, the c1 drifted line | FAILED |
| c5 | fact `VERDICT 6 of 6 as registered` | rc 0, `VERDICT 5 of 6 as registered` | FAILED |
| c6 | fact `DIGEST` + 64 hex | rc 0, a different 64-hex digest | FAILED |
| c7 | `P3: HELD (0.0123)` | rc 0, `P4: HELD (0.0456)` | FAILED (id differs) |
| c8 | same as c1 | rc 0, `P2 UNRUN (network unavailable)` | FAILED (known limit, below) |
| c9 | same as c1 | rc 0, the identical line | PASS |

**Predictions.**
- **A6-P1 (the mechanism, anti-vacuity).** `drift_class` gives the table above on all 9 cases.
- **A6-P2 (the simplest rival is worse, M14).** Rival: mask every digit everywhere and apply to every kind.
  It classifies c5 and c7 as DRIFTED, so it hides at least 2 real changes that `drift_class` keeps FAILED.
- **A6-P3 (the known case; seen, so it tests the code path).** A live run of `scripts/note058_reference.py`
  on this branch classifies `27be1da4cb66` as DRIFTED, provided its P2 line prints. If the clone step fails
  and P2 prints UNRUN, A6-P3 is NOT RUN (environment), not REFUTED.
- **A6-P4 (fresh: wrong findings).** Re-observing all 58 admitted findings now, 0 are FAILED under
  `drift_class`.
- **A6-P5 (fresh: exposure is bounded by the digits).** Every finding that is DRIFTED is one of the 6 whose
  line has a digit after the verdict word, and at least 1 is (`27be1da4cb66`, unless A6-P3 is NOT RUN).
- **A6-P6 (consistency).** Among findings, (1.8 FAIL count) = (DRIFTED count) + (FAILED count) under
  `drift_class`; no finding is UNREACHABLE.
- **A6-P7 (fresh: facts).** All 19 admitted facts PASS.

**Sabotage.** `--sabotage` swaps `drift_class` for the rival. A6-P1 must then be REFUTED (c5 and c7) and the
harness must exit 1.

**Pre-mortem.** Likely ways this goes wrong: note058's network clone fails in the container, leaving the one
known case unobservable (handled as NOT RUN, not as a pass); another script now prints a different verdict
word because the repo changed since 2026-12-07 (A6-P4 REFUTED, and that is a real finding); a fact's digest
moved because a script reads files that changed (A6-P7 REFUTED; the digest would stay FAILED by design); the
estate changed on 2026-12-13 (two repos folded into others and set to archived), so note058's repo count may
fall rather than grow, which would still be DRIFTED if the verdict holds.

**Harness and record.** `scripts/note082_a6.py`: standard library plus `library/librarian.py`. It runs each
admitted `reproduce` script once (19 runs) with the librarian's own observer, writes nothing to `library/`,
prints one HELD / REFUTED / NOT RUN line per prediction, `VERDICT n of 7 as registered` and a `DIGEST` over
the classifications. Output goes to `results/note082/a6/`. Fresh predictions depend on the environment the
scripts run in; the environment is printed and is not the library workflow's runner.

**Limits.** c8 is a real gap left open on purpose: a script that prints UNRUN for a prediction is "not run",
not "wrong", but this classifier calls it FAILED, as the librarian does. The 6-digit-line bound is a count of
text, not of which numbers are live. Self-tested only (Claude). Container only, NOT VALIDATED on the S25.

**Open doors (M15).** Adopting DRIFTED into the librarian (1.9: a new CHECK outcome written going forward,
past events unchanged); classifying UNRUN lines as not-run (c8); P9, the rot rate, still due on or after
2027-01-04.

**Provenance (M13).** Claude (Anthropic, Claude Opus 5.5) registered this at Chad Edward Holland's direction
(2026-12-14) → human validation: not performed → human responsibility: Chad Edward Holland. Review level:
direction only. Review to be requested from ChatGPT before merge.

## Amendment 6 results (appended 2026-12-14)

**7 of 7 as registered.** `--sabotage --selftest` (the rival classifier) gives A6-P1 REFUTED (c5, c7), exit 1
(`results/note082/a6/sabotage.txt`).

### What could have gone wrong, first

- **The problem is three entries, not one, and it grows with every crawl.** Not registered, seen in the run:
  the library holds three admitted entries for the same prediction, note058 P2: `27be1da4cb66` (`559 files`,
  admitted 2026-12-05 03:14), `00e0b940056a` (`567 files`, 2026-12-05 23:03) and `1cb18ee7feb6`
  (`583 files`, 2026-12-07 22:59). The entry id is a hash of the claim, and the claim quotes the line, so each
  growth run that saw a new file count admitted a new entry. Today all three fail under librarian 1.8 (the
  script prints `594 files`). The catalogue still shows two of them FRESH only because no re-check has run
  since. Under 1.8 the next re-check turns three true claims into three FAILED entries, and each later crawl
  adds one more. Under `drift_class` all three are DRIFTED.
- **One mutant survived.** Removing the `kind` check (M2) changes no case: a fact line can never match the
  `FINDING` pattern, because `parse_line` tries `FINDING` first, so the check is redundant rather than
  untested. M1 (mask the prediction id too), M3 (ignore the exit code) and M4 (never DRIFTED) are caught by
  c7, c4 and c1 (`results/note082/a6/mutants.txt`).
- **A6-P3 restates a seen case.** Amendment 5 had already recorded the drifted count for `27be1da4cb66`; A6-P3
  tests the code path, not a forecast.
- **The live run is not the library's runner.** It ran in a cloud container (Python 3.13.18, Linux x86_64),
  with network for note058's clones. The library's own re-checks run on GitHub Actions. Only `--selftest`
  (constructed cases and sabotage) is wired into CI; the live part is not replayed there.
- Self-tested only (Claude). Container only, NOT VALIDATED on the S25. ChatGPT review requested, not yet done.

### Raw output (`results/note082/a6/run.txt`, pasted)

```
note082 A6 | librarian 1.8 | classifier drift_class | live
  environment: Python 3.13.18, Linux x86_64
  A6-P1 c1: DRIFTED (registered DRIFTED)
  A6-P1 c2: FAILED (registered FAILED)
  A6-P1 c3: FAILED (registered FAILED)
  A6-P1 c4: FAILED (registered FAILED)
  A6-P1 c5: FAILED (registered FAILED)
  A6-P1 c6: FAILED (registered FAILED)
  A6-P1 c7: FAILED (registered FAILED)
  A6-P1 c8: FAILED (registered FAILED)
  A6-P1 c9: PASS (registered PASS)
  A6-P2 rival hides: c5, c7
  admitted reproduce: 58 findings, 19 facts, 19 scripts run
  00e0b940056a finding 1.8 FAIL        A6 DRIFTED     expected: P2: CONFIRMED -- scan covered enough of the estate to be informative (13 repos, 567 files)
  1cb18ee7feb6 finding 1.8 FAIL        A6 DRIFTED     expected: P2: CONFIRMED -- scan covered enough of the estate to be informative (13 repos, 583 files)
  27be1da4cb66 finding 1.8 FAIL        A6 DRIFTED     expected: P2: CONFIRMED -- scan covered enough of the estate to be informative (13 repos, 559 files)
      rc 0; observed: P2: CONFIRMED -- scan covered enough of the estate to be informative (13 repos, 594 files) | P2: as registered
  findings: 1.8 FAIL 3; A6 DRIFTED 3, FAILED 0, UNREACHABLE 0; digit-after-verdict lines 6
  facts: 19 PASS of 19
  A6-P1  HELD
  A6-P2  HELD
  A6-P3  HELD
  A6-P4  HELD
  A6-P5  HELD
  A6-P6  HELD
  A6-P7  HELD
VERDICT 7 of 7 as registered
DIGEST 75266a8a49d1c98252cecc7b93cdddf848cb92ebefe7178236d8d69d66f50cf8
```

### Predictions

| ID | Result | Sabotage (rival, constructed only) |
|---|---|---|
| A6-P1 constructed cases, 9 of 9 as registered | HELD | REFUTED (c5, c7 DRIFTED) |
| A6-P2 rival hides c5 and c7 | HELD | HELD |
| A6-P3 `27be1da4cb66` is DRIFTED (seen case) | HELD | not run |
| A6-P4 0 of 58 findings FAILED | HELD | not run |
| A6-P5 every DRIFTED finding is among the 6 digit lines; at least 1 | HELD (3 of 6) | not run |
| A6-P6 1.8 FAIL 3 = DRIFTED 3 + FAILED 0; 0 UNREACHABLE | HELD | not run |
| A6-P7 19 of 19 facts PASS | HELD | not run |

### What this shows, and what it does not

**Shows (self-tested, one container run):** on today's repository every admitted finding whose line no longer
matches still gives the same verdict for the same prediction; the mismatch is entirely in numbers after the
verdict word (3 of the 6 exposed lines, all note058 P2). None of the 58 admitted findings is wrong, and all 19
facts re-prove. A narrow mask (after the verdict word, findings only) separates drift from change on the
constructed cases; the obvious wider mask hides a changed `VERDICT n of m` and a changed prediction id.

**Does not show:** that DRIFTED is the right state for a reader. It is not adopted: the ledger and catalogue
are unchanged, `27be1da4cb66` stays FAILED, and the other two will fail at their next re-check under 1.8. It
does not show which numbers are "live" (the bound of 6 is a count of text), and it says nothing about UNRUN
lines (c8 stays a known gap).

### Still open (M15)

- **P13 (UNRUN, new) — adopt DRIFTED and stop the duplicates.** Librarian 1.9 would write a `CHECK` outcome
  `DRIFT` going forward (past events unchanged), and key `reproduce` findings by (script, prediction id) so a
  drifted line supersedes the older entry instead of adding a new one. Prediction to register: on the current
  ledger, the three note058 P2 entries fold to one current entry and two SUPERSEDED, with no event dropped.
- **c8 (UNRUN)** — a prediction printed as UNRUN is "not run", not "wrong".
- **P9 (UNRUN)** — the rot rate at 30 days, due on or after 2027-01-04.
- **P10, P11 (UNRUN)** — the S25, and agents with freshness.

**Provenance (M13).** Claude (Anthropic, Claude Opus 5.5) registered (`4cd1456`), built, ran and wrote these
results at Chad Edward Holland's direction on 2026-12-14 → human validation: not performed → human
responsibility: Chad Edward Holland. Review level: direction only.

### Review follow-up (appended 2026-12-14, after library/chatgpt/014)

ChatGPT (OpenAI, GPT-6.2) returned BOUNDED_PASS_WITH_LIMITS and asked for three checks. All three were run by
Claude, so they replicate rather than independently confirm (M10).

- **Fresh-checkout rerun.** A new clone of `3d982e7` gave `VERDICT 7 of 7 as registered` and DIGEST
  `75266a8a49d1c98252cecc7b93cdddf848cb92ebefe7178236d8d69d66f50cf8`, identical to `run.txt` line for line after
  the two header lines (`results/note082/a6/fresh_checkout_run.txt`). Same agent, same kind of container.
- **The three note058 P2 entries, recounted from the raw ledger (no fold).** 1491 lines; 3 `QUARANTINE` events
  for note058 P2: `27be1da4cb66` (559 files; ADMIT, CHECK FAIL, CHECK FAIL), `00e0b940056a` (567; ADMIT, CHECK
  PASS) and `1cb18ee7feb6` (583; ADMIT, CHECK PASS). Each id recomputes from its own kind, ref and claim with
  `entry_id`: 3 of 3 match. So "one new entry per crawl that saw a new count" holds: the claim quotes the line,
  and the id hashes the claim (`results/note082/a6/review_followup.txt`).
- **M2 and the parser invariant.** Of 95 `reproduce` entries ever quarantined, 0 non-finding entries carry a
  FINDING-shaped line, so the `kind` check is redundant on this ledger. Not seen before: 2 `finding` entries
  carry an empty expected line (`5b16227e524e`, `902195e49be1`); both were REJECT_VACUOUS and never admitted,
  and `drift_class` calls them FAILED. A post-registration guard case **A6-X1** (a fact with a finding-shaped
  line must stay FAILED) was added to `--selftest`. It is not one of the 9 registered cases, is not counted in
  the VERDICT and is not in the DIGEST; both self-test digests are unchanged. M2 is now caught by X1
  (`results/note082/a6/mutants_after_review.txt`).

Provenance (M13): Claude (Anthropic, Claude Opus 5.5) at Chad Edward Holland's direction → human validation: not
performed. Review level: direction only.

## Amendment 7 — P13: drift is recorded, and a drifted finding is superseded, not duplicated (REGISTERED 2026-12-14, nothing built or run)

**Base.** Branch `claude/evolve-20261214-p12-drift` at `70cfb85` (Amendment 6 and its review follow-up), librarian
1.8. This section is the registration. It is committed alone. Nothing below is built or run at this commit.

**The defect this registers (from Amendment 6).** An entry's id hashes its claim, and a `reproduce` finding's
claim quotes the printed line. When a number after the verdict word moves, the next crawl admits a new entry
and the old one fails its next re-check. On the ledger at `70cfb85`, note058 P2 has three admitted entries
(559, 567, 583 files) and the script now prints 594 files (A6, seen). Under 1.8, each weekly run adds one entry
and turns one true claim into a FAILED entry.

**Fix (registered before the code), librarian 1.9.**
1. **DRIFT outcome.** `drift_class` moves into the librarian with the rule registered in Amendment 6,
   unchanged. `recheck_admitted` writes `CHECK` outcome `DRIFT` (not `FAIL`) when `judge` fails and
   `drift_class` returns DRIFTED. In `fold`, `DRIFT` sets `last_outcome` and `last_checked_at` and leaves
   `last_pass_at` unchanged. `state_of` maps `last_outcome == "DRIFT"` to the new state `DRIFTED`. `query`
   ranks DRIFTED after STALE and before UNREACHABLE.
2. **Supersession at admission.** The key of a `reproduce` finding is (its `cmd` as JSON, its prediction id
   from `FINDING`). When `admit_pending` admits a finding, it appends one `SUPERSEDE` event
   (`{"event": "SUPERSEDE", "id": OLD, "at": AT, "by": NEW}`) for every other admitted, not yet superseded
   finding with the same key, including one admitted earlier in the same batch. `fold` already maps `SUPERSEDE`
   to the state SUPERSEDED; `recheck_admitted` already skips superseded entries.
3. Nothing else changes: no check type, no admission rule, no vacuity rule, no existing event. The ledger
   stays append-only; old ledgers contain no `DRIFT` or `SUPERSEDE` events, so they fold exactly as before.

**Harness.** `scripts/note082_a7.py`. Constructed cases run offline. The real case runs the weekly
workflow's estate steps on an in-memory copy of the ledger: `crawl_estate`, `first_seen`/`quarantine_events`,
`admit_pending`, `recheck_admitted`, `fold` at the fixed clock `2026-12-15T00:00:00Z`. The arXiv and Hugging
Face crawls are left out (named stand-in: the change touches only `reproduce` findings). Observations are
recorded once live to `results/note082/a7/observations.json`, then every arm replays the same record. It
writes nothing under `library/`. `--sabotage` runs librarian 1.8 behaviour (no DRIFT, no SUPERSEDE).

**Predictions.**
- **P13-P1 (DRIFT folds, constructed).** One admitted finding with events ADMIT, CHECK DRIFT folds to
  DRIFTED with `last_pass_at` equal to the ADMIT time; ADMIT, CHECK DRIFT, CHECK PASS folds to FRESH;
  ADMIT, CHECK FAIL folds to FAILED.
- **P13-P2 (supersession, constructed).** Admitting a finding whose key matches an admitted finding appends
  exactly one SUPERSEDE for it; a finding with the same script and a different prediction id, or the same
  prediction id and a different script, appends none; a fact never triggers one.
- **P13-P3 (same rule as A6).** The librarian's `drift_class` agrees with Amendment 6's on all 9 registered
  cases and on A6-X1.
- **P13-P4 (the real case).** After the replayed run under 1.9, note058 P2 has exactly one entry that is not
  superseded, and it is FRESH; the three older entries are SUPERSEDED, and no CHECK FAIL is appended to them in
  this run.
- **P13-P5 (exactly the drifted key).** The run appends exactly 3 SUPERSEDE events, all with note058 P2's key.
- **P13-P6 (no collateral).** For every entry id other than note058 P2's, the folded state under 1.9 equals the
  state under 1.8 on the same observations.
- **P13-P7 (append-only).** The simulated ledger begins with the committed ledger's 1491 events unchanged.
- **P13-P8 (old replays still hold).** With librarian 1.9, `note082_reference.py` (run 1 and `--set a1`),
  `note082_a4.py`, `note082_a5.py` and `note082_a6.py --selftest` each exit 0, and each `--sabotage` still
  exits 1.
- **P13-P9 (the simplest rival is worse, M14).** Rival: skip admitting a finding whose key already has an
  admitted entry, and keep DRIFT. On the same observations it leaves note058 P2 with 3 entries that are not
  superseded and 0 FRESH (the numbers stay out of date).

**Sabotage.** `--sabotage` (1.8 behaviour) must REFUTE P13-P1 and P13-P4 and exit 1.

**Pre-mortem.** A crawl now runs 39 reference scripts, not the 19 behind admitted entries: a new script may
print a line that collides with an old key in a way not foreseen (P13-P5 REFUTED, which is a finding). The
weekly `library-grow` run due today (Monday 09:17 UTC) has not fired at registration time; if it lands before
this merges, the committed ledger changes and the real case must be re-registered against it, not silently
re-run. A script whose output depends on the network (note058) may print UNRUN in the container; P13-P4 would
then be NOT RUN, not REFUTED.

**Limits.** One recorded run in a container, not the workflow's runner. Self-tested only (Claude). NOT
VALIDATED on the S25. Supersession is keyed by prediction id, so a script that renames a prediction will not be
superseded (a duplicate remains; open door).

**Open doors (M15).** UNRUN semantics (c8); prediction renames; P9, the rot rate, still due on or after
2027-01-04.

**Provenance (M13).** Claude (Anthropic, Claude Opus 5.5) registered this at Chad Edward Holland's direction
(2026-12-14) → human validation: not performed → human responsibility: Chad Edward Holland. Review level:
direction only. Review to be requested from ChatGPT before merge.

## Amendment 7 results (appended 2026-12-14)

**8 of 9 as registered. P13-P8 REFUTED.** `--sabotage` (1.8 behaviour) gives 5 of 9: P13-P1, P2, P4 and P5
REFUTED, exit 1 (`results/note082/a7/sabotage.txt`).

### What could have gone wrong, first

- **P13-P8 REFUTED: changing the librarian broke the Amendment 4 replay.** `library/catalog.json` stores the
  librarian's version string, and the catalogue check compares a digest that includes it. Under 1.9 the fold of
  the unchanged ledger says `librarian 1.9` while the committed catalogue says `librarian 1.8`, so A4-P4 ("the
  catalogue is the fold of the ledger") fails and `note082_a4.py` exits 1. The CI step "the committed catalogue
  is the fold of the committed ledger" would fail the same way. Not foreseen at registration.
  **Deviation (fix):** `catalog.json` was refolded with `librarian.py` at its own `built_at`
  (`2026-12-13T18:59:55Z`), never hand-edited. Exactly one top-level field changed (`librarian`); counts are
  unchanged (FRESH 312, FAILED 1, REJECTED 28, UNREACHABLE 2). After it, A4 replays to its recorded digest
  `03cc484b…` and the CI catalogue check passes. The post-fix run is kept separately
  (`results/note082/a7/run_after_refold.txt`, 9 of 9). The registered verdict stays 8 of 9. Lesson: any
  librarian version change must refold the catalogue in the same change.
- **Four arXiv entries now fail, under 1.8 and 1.9 alike.** Not predicted. Their authors revised the titles
  (for example "…Romance Scam" became "…Romance Scams"; another paper's title was replaced outright). They are
  FAILED under both rules (P13-P6 holds), and this amendment does not touch `api_field` checks. It is early
  evidence for P9's rot rate: a source revised is not the same as a claim that was wrong.
- **The DRIFT path did not fire on real data.** The run appended 0 DRIFT outcomes, because admission
  superseded the three old note058 entries before the re-check reached them (the workflow order is crawl,
  admit, re-check). DRIFT is shown only on constructed cases (P13-P1). It matters when a script drifts and no
  new entry is admitted.
- **The observation record is one live run in a container** (283 observations, 815 KB; note058 cloned 13
  repos and printed `594 files`). The two UNREACHABLE observations are the library's two planted entries.
  Self-tested only (Claude). NOT VALIDATED on the S25. ChatGPT review requested, not yet done.

### Raw output (`results/note082/a7/run.txt`, pasted)

```
note082 A7 | librarian 1.9 | rules 1.9
  P13-P1 drift -> DRIFTED (last_pass_at 2026-12-14T00:00:01Z); then exact again -> FRESH; changed verdict -> FAILED
  P13-P2 admitted 4 of 4 pending; SUPERSEDE events [('abb01664cd1b', 'b42051d1c049')]
  P13-P3 librarian drift_class vs A6 on 10 cases: 0 differ []
  real run (1.9): appended 336 events: {"QUARANTINE": 7, "ADMIT": 7, "REJECT": 0, "CHECK": 319, "SUPERSEDE": 3}
  outcomes appended: {"PASS": 313, "DRIFT": 0, "FAIL": 4, "UNREACHABLE": 2}
  note058 P2 27be1da4cb66 SUPERSEDED  (13 repos, 559 files)
  note058 P2 00e0b940056a SUPERSEDED  (13 repos, 567 files)
  note058 P2 1cb18ee7feb6 SUPERSEDED  (13 repos, 583 files)
  note058 P2 bf1a90bfcd7a FRESH       (13 repos, 594 files)
  P13-P6 ids (not note058 P2) whose state differs 1.9 vs 1.8: 0 []
  P13-P9 rival: note058 P2 live entries 3, FRESH 0 (DRIFTED, DRIFTED, DRIFTED)
  P13-P8 note082_reference.py                       exit 0 (want 0)
  P13-P8 note082_reference.py --set a1              exit 0 (want 0)
  P13-P8 note082_a4.py                              exit 1 (want 0)
  P13-P8 note082_a5.py                              exit 0 (want 0)
  P13-P8 note082_a6.py --selftest                   exit 0 (want 0)
  P13-P8 note082_reference.py --sabotage            exit 1 (want 1)
  P13-P8 note082_reference.py --set a1 --sabotage   exit 1 (want 1)
  P13-P8 note082_a4.py --sabotage                   exit 1 (want 1)
  P13-P8 note082_a5.py --sabotage                   exit 1 (want 1)
  P13-P8 note082_a6.py --selftest --sabotage        exit 1 (want 1)
  P13-P1  HELD
  P13-P2  HELD
  P13-P3  HELD
  P13-P4  HELD
  P13-P5  HELD
  P13-P6  HELD
  P13-P7  HELD
  P13-P8  REFUTED
  P13-P9  HELD
VERDICT 8 of 9 as registered
DIGEST c377dbe9f2c5bab3c7beddbf27225aa25d37e20fdd21081aa5987d0c94c67a86
```

### Predictions

| ID | Result | Sabotage (1.8 behaviour) |
|---|---|---|
| P13-P1 DRIFT folds to DRIFTED, PASS back to FRESH, FAIL to FAILED | HELD | REFUTED (FAILED) |
| P13-P2 one SUPERSEDE, same key only | HELD | REFUTED (none) |
| P13-P3 librarian `drift_class` = A6's on 10 cases | HELD | HELD |
| P13-P4 note058 P2: 1 live entry, FRESH; 3 SUPERSEDED; no new FAIL on them | HELD | REFUTED |
| P13-P5 exactly 3 SUPERSEDE, all note058 P2 | HELD | REFUTED |
| P13-P6 no other entry's state differs 1.9 vs 1.8 | HELD (0) | HELD |
| P13-P7 ledger's 1491 events kept as the prefix | HELD | HELD |
| P13-P8 old replays still hold under 1.9 | **REFUTED** (A4 exit 1; fixed by refold) | HELD after the refold |
| P13-P9 rival leaves 3 live entries, 0 FRESH | HELD (DRIFTED ×3) | HELD |

### What this shows, and what it does not

**Shows (self-tested, one recorded run):** on the real ledger, librarian 1.9 turns note058 P2's three stale
entries into one current FRESH entry and three SUPERSEDED ones, with every event kept and no other entry
changed. The simplest rival (do not admit a duplicate) keeps the claim alive but leaves its numbers out of
date. **Does not show:** that 1.9 has run in the library's own workflow (it has not; the next weekly run will be
the first), or anything about `api_field` sources being revised.

### Still open (M15)

- **Title revisions (UNRUN, new).** Should an arXiv entry whose title changed in a new version be SUPERSEDED by
  a re-crawl rather than FAILED? Four cases exist now.
- **c8 (UNRUN)** — UNRUN lines; prediction renames are not superseded.
- **P9 (UNRUN)** — the rot rate at 30 days, due on or after 2027-01-04.
- The first weekly `library-grow` run under 1.9, observed rather than simulated.

**Provenance (M13).** Claude (Anthropic, Claude Opus 5.5) registered (`3f5c253`), built, ran and wrote these
results at Chad Edward Holland's direction on 2026-12-14 → human validation: not performed → human
responsibility: Chad Edward Holland. Review level: direction only.

## Amendment 8 — P14: a fail-closed guard on which numbers may drift (REGISTERED 2026-12-14, nothing built or run)

**Base.** Branch `claude/evolve-20261214-p13-supersede` at `cba081f` (Amendment 7, librarian 1.9, PR #237, held
from main). This section is the registration. It is committed alone. Nothing below is built or run at this commit.

**Why.** ChatGPT (OpenAI) showed in note library/chatgpt/016, and Claude reproduced (library/claude/018), that
librarian 1.9's DRIFTED is syntactic: `0.01 (limit 0.05)` -> `0.99 (limit 0.05)` and
`(13 repos, 559 files)` -> `(0 repos, 0 files)` both count as harmless drift. Librarian 1.8's exact match would
have failed both. 1.9 removed a tripwire. PR #237 stays held until this guard holds.

**The rule, fixed now (librarian 1.10).**
1. **Declared mutable fields.** A new file `library/mutable.json` maps a finding key (script path and prediction
   id, as `"scripts/<name>.py P<n>"`) to a list of fields, each `{"unit": <word>, "min": <number>}`. A digit run
   is *declared* if the next word after it is one of that key's units. Nothing is declared by default. This
   amendment declares exactly one key: `scripts/note058_reference.py P2` with `repos` (min 1) and `files`
   (min 1), because note058 P2 counts a growing estate.
2. **`guard_class(kind, cmd, expected, obs)`** returns PASS, DRIFTED, REVIEW_REQUIRED, FAILED or UNREACHABLE:
   UNREACHABLE and PASS as before; FAILED for a fact, a non-zero exit, an expected line that is not a finding,
   or when no printed line has the same prediction id and the same verdict word. Otherwise, with those
   candidate lines: DRIFTED only if exactly one candidate equals the expected line after masking the declared
   fields only, and every declared value in it is at or above its minimum. Any other case (an undeclared number
   changed, a declared value below its minimum, more than one candidate, or the words changed) is
   REVIEW_REQUIRED: not FRESH, not FAILED, needs a person.
3. **Re-check** writes `CHECK` outcome `DRIFT` or `REVIEW` from `guard_class` when `judge` fails. `REVIEW` folds
   to the state REVIEW_REQUIRED, ranked after DRIFTED and before UNREACHABLE.
4. **Supersession is narrowed.** Admitting a finding supersedes an older live finding with the same key only if
   their two expected lines are equivalent under the same declared-field rule (same id, same verdict word,
   equal after masking declared fields, new values at or above the minimums). A changed verdict, an undeclared
   number or different words never supersede: the old entry stays live, and its re-check shows the change.
5. Version string `librarian 1.10`; `catalog.json` is refolded in the same change (Amendment 7's lesson).
6. **Deviation planned on Amendment 7's harness.** Under 1.10, A7's constructed P13-P1 case (an undeclared
   `5 of 7` -> `6 of 7`) is REVIEW_REQUIRED by design, so `note082_a7.py --selftest` would exit 1 and A7 would
   stop being a replay of 1.9. One change keeps it a replay: A7 passes `guard=False` (1.9 behaviour) to
   `recheck_admitted` and `admit_pending`. Its two self-test digests must stay
   `3b9d79fa0e6283df278810187e890720353d9b44b6e7314f88b170e04ea14732` (selftest) and
   `3e1c378e9a8fbd5b5b5e405736385d505a326ad5057bbc4b21950e2709c4c620` (selftest --sabotage), measured at `cba081f`
   before this registration.

**Predictions.**
- **P14-P1 (the guard, constructed, 11 cases).** With note058-style units declared (`repos`, `files`, min 1)
  for key K and nothing declared for key U:

  | Case | Key | Expected line | Printed | Expected class |
  |---|---|---|---|---|
  | g1 | K | `P2: CONFIRMED -- x (13 repos, 559 files)` | `... (14 repos, 602 files)` | DRIFTED |
  | g2 | K | same | `... (0 repos, 0 files)` | REVIEW_REQUIRED |
  | g3 | U | `P5: HELD -- error rate 0.01 (limit 0.05)` | `... 0.99 (limit 0.05)` | REVIEW_REQUIRED |
  | g4 | K | `P2: CONFIRMED -- x (13 repos, 559 files, limit 5)` | `... limit 6)` | REVIEW_REQUIRED |
  | g5 | K | g1's line | `P2: REFUTED -- x (13 repos, 559 files)` | FAILED |
  | g6 | K | g1's line | the line absent | FAILED |
  | g7 | K | g1's line | g1's drifted line, exit 1 | FAILED |
  | g8 | K (fact) | `VERDICT 6 of 6 as registered` | `VERDICT 5 of 6 as registered` | FAILED |
  | g9 | K | g1's line | two lines, both g1-style drift | REVIEW_REQUIRED |
  | g10 | K | g1's line | the identical line | PASS |
  | g11 | K | g1's line | `P2: CONFIRMED -- y (13 repos, 559 files)` | REVIEW_REQUIRED |
- **P14-P2 (supersession, constructed).** Admitting a new finding with key K supersedes an admitted K entry
  when its line is a declared drift (s1: 1 SUPERSEDE), but not when the verdict changed (s2), an undeclared
  number differs (s3, key U), or the script differs (s4): 0 SUPERSEDE each. Running admission again on the
  resulting ledger appends no ADMIT and no SUPERSEDE (s5, idempotent).
- **P14-P3 (the real case, seen data).** Replaying Amendment 7's recorded observations
  (`results/note082/a7/observations.json`, seen) with the declaration: note058 P2 ends with 1 live FRESH entry
  and 3 SUPERSEDED, exactly 3 SUPERSEDE events appended.
- **P14-P4 (without the declaration).** Same replay with an empty `mutable.json`: 0 SUPERSEDE; the 3 old
  note058 P2 entries get CHECK REVIEW and fold to REVIEW_REQUIRED; 4 live entries.
- **P14-P5 (no collateral).** Every other entry's state under 1.10 equals its state under 1.8 on the same
  observations.
- **P14-P6 (append-only).** The simulated ledger begins with the committed 1491 events unchanged.
- **P14-P7 (old replays).** With librarian 1.10 and the refolded catalogue: `note082_reference.py` (run 1 and
  `--set a1`), `note082_a4.py`, `note082_a5.py` and `note082_a6.py --selftest` exit 0 and their `--sabotage`
  exit 1; `note082_a7.py --selftest` and `--selftest --sabotage` print the two digests above.

**Sabotage.** `--sabotage` turns the guard off (1.9 behaviour). P14-P1 must be REFUTED (g2, g3, g4, g9 and g11
become DRIFTED) and P14-P2 REFUTED (s3 supersedes); exit 1.

**Simplest rival (M14).** No drift at all (1.8 exact match) is safe on g2-g4 but leaves note058 P2 with 3
FAILED entries and 4 live. This is the 1.8 arm of P14-P5 and of Amendment 7.

**Pre-mortem.** The unit rule may misread a line where the unit is not the next word (for example
`files: 559`); such a change would be REVIEW_REQUIRED, which is safe but noisy. A real script might print two
lines with the same prediction id (g9 makes that REVIEW_REQUIRED; if note058 does, P14-P3 is REFUTED). The A7
edit may change a digest if `guard=False` is not exactly 1.9 behaviour; that is P14-P7 and would be reported.

**Limits.** Declarations are written by hand and are themselves claims; a wrong declaration lets a real change
through as drift. Self-tested only (Claude); the real case is seen data. NOT VALIDATED on the S25.

**Open doors (M15).** Who may write `mutable.json`, and how a declaration is reviewed; the arXiv title
revisions; c8 (UNRUN lines); P9 on or after 2027-01-04.

**Provenance (M13).** Claude (Anthropic, Claude Opus 5.5) registered this at Chad Edward Holland's direction
(2026-12-14) → human validation: not performed → human responsibility: Chad Edward Holland. Review level:
direction only. Review to be requested from ChatGPT before merge.

## Amendment 8 results (appended 2026-12-14)

**7 of 7 as registered.** `--selftest --sabotage` (guard off, librarian 1.9 behaviour): 0 of 7, P14-P1 and
P14-P2 REFUTED, exit 1 (`results/note082/a8/sabotage.txt`).

### What could have gone wrong, first

- **The sabotage arm did not do exactly what was written.** The registration said g2, g3, g4, g9 and g11
  become DRIFTED with the guard off. Four did; **g11 (changed words) came out FAILED**, because 1.9's mask keeps
  words. And with the guard off, **s2 (a changed verdict) is also superseded**, not only s3. P14-P1 and P14-P2
  are REFUTED under sabotage as required, so the verdict is unaffected; the misstatement is recorded here.
- **The real case is seen data.** P14-P3 to P14-P5 replay Amendment 7's recorded observations, which were
  looked at before this registration. They test that the guard keeps P13's result and closes nothing else; they
  are not a fresh test of the guard on new outputs. The only fresh evidence is the constructed cases.
- **The declaration is a hand-written claim.** `library/mutable.json` says note058 P2's repo and file counts
  may change (each at least 1). A wrong declaration would let a real change through as drift. Who may write and
  review declarations is an open door.
- **Amendment 7's harness was edited** (the registered deviation): five calls now pass `guard=False`. Its two
  self-test digests are unchanged (P14-P7).
- Self-tested only (Claude). Container only, NOT VALIDATED on the S25. ChatGPT review requested, not yet done.

### Raw output (`results/note082/a8/run.txt`, pasted)

```
note082 A8 | librarian 1.10 | guard on
  P14-P1 g1  DRIFTED         (registered DRIFTED)
  P14-P1 g2  REVIEW_REQUIRED (registered REVIEW_REQUIRED)
  P14-P1 g3  REVIEW_REQUIRED (registered REVIEW_REQUIRED)
  P14-P1 g4  REVIEW_REQUIRED (registered REVIEW_REQUIRED)
  P14-P1 g5  FAILED          (registered FAILED)
  P14-P1 g6  FAILED          (registered FAILED)
  P14-P1 g7  FAILED          (registered FAILED)
  P14-P1 g8  FAILED          (registered FAILED)
  P14-P1 g9  REVIEW_REQUIRED (registered REVIEW_REQUIRED)
  P14-P1 g10 PASS            (registered PASS)
  P14-P1 g11 REVIEW_REQUIRED (registered REVIEW_REQUIRED)
  P14-P2 (SUPERSEDE, admit/supersede on a second pass): {"s1": [1, 0], "s2": [0, 0], "s3": [0, 0], "s4": [0, 0]}
  declared: {"scripts/note058_reference.py P2": [{"unit": "repos", "min": 1}, {"unit": "files", "min": 1}]}
  P14-P3 note058 P2 27be1da4cb66 SUPERSEDED        (13 repos, 559 files)
  P14-P3 note058 P2 00e0b940056a SUPERSEDED        (13 repos, 567 files)
  P14-P3 note058 P2 1cb18ee7feb6 SUPERSEDED        (13 repos, 583 files)
  P14-P3 note058 P2 bf1a90bfcd7a FRESH             (13 repos, 594 files)
  P14-P4 no declaration: SUPERSEDE 0; live 4; states ['FRESH', 'REVIEW_REQUIRED', 'REVIEW_REQUIRED', 'REVIEW_REQUIRED']
  P14-P5 ids (not note058 P2) whose state differs 1.10 vs 1.8: 0 []
  P14-P7 note082_reference.py                       exit 0 (want 0)
  P14-P7 note082_reference.py --set a1              exit 0 (want 0)
  P14-P7 note082_a4.py                              exit 0 (want 0)
  P14-P7 note082_a5.py                              exit 0 (want 0)
  P14-P7 note082_a6.py --selftest                   exit 0 (want 0)
  P14-P7 note082_reference.py --sabotage            exit 1 (want 1)
  P14-P7 note082_reference.py --set a1 --sabotage   exit 1 (want 1)
  P14-P7 note082_a4.py --sabotage                   exit 1 (want 1)
  P14-P7 note082_a5.py --sabotage                   exit 1 (want 1)
  P14-P7 note082_a6.py --selftest --sabotage        exit 1 (want 1)
  P14-P7 note082_a7.py --selftest               digest as recorded
  P14-P7 note082_a7.py --selftest --sabotage    digest as recorded
  P14-P1  HELD
  P14-P2  HELD
  P14-P3  HELD
  P14-P4  HELD
  P14-P5  HELD
  P14-P6  HELD
  P14-P7  HELD
VERDICT 7 of 7 as registered
DIGEST aa3f941cd279ea3730f5fa13fe125eeb6ac2e9d59bb31f46cca99da263660de9
```

### Planted defects (`results/note082/a8/mutants.txt`)

```
M1 ignore the minimums: caught by g2
M2 mask undeclared digits too: caught by g2, g3, g4
M3 take the first of several candidates: caught by g9
M4 supersede across a changed verdict: caught by P14-P2 {'s1': (1, 0), 's2': (1, 0), 's3': (0, 0), 's4': (0, 0)}
```

### What this shows, and what it does not

**Shows (self-tested):** ChatGPT's two counterexamples, a value crossing its own limit and a count falling to
zero, are now REVIEW_REQUIRED, not DRIFTED; a changed verdict, a changed command, an undeclared number or
changed words never supersede an older entry; and with the one declaration, the real note058 P2 case still
collapses to one current FRESH entry. **Does not show:** that the guard is right on outputs no one has looked
at, or that declarations will be written correctly.

### Still open (M15)

- Who may write `library/mutable.json`, and how a declaration is reviewed (UNRUN).
- The arXiv title revisions; c8 (UNRUN lines); P9 on or after 2027-01-04.
- The first weekly `library-grow` run under 1.10, observed rather than simulated.

**Provenance (M13).** Claude (Anthropic, Claude Opus 5.5) registered (`ca66c1c`), built, ran and wrote these
results at Chad Edward Holland's direction on 2026-12-14 → human validation: not performed → human
responsibility: Chad Edward Holland. Review level: direction only.

## Amendment 9 — P15: the guard's four gaps found after merge (REGISTERED 2026-12-15, nothing built or run)

**Base.** `main` at `3cb9c71` (librarian 1.10, Amendment 8, merged at `42202c1` before ChatGPT's review). This
section is the registration. It is committed alone. Nothing below is built or run at this commit. It follows
[METHOD.md](../METHOD.md) at commit `b7cb633`.

**Why.** Amendment 8's 7 of 7 stands as its registered, self-tested result. After it merged, ChatGPT (OpenAI),
in note library/chatgpt/018 on PR #238, reproduced its pinned digests and then found four gaps by calling the
pinned 1.10 code (ChatGPT's exploratory runs, outside Amendment 8's scoring; not re-run by Claude before this
registration):
1. **Ambiguity is checked too late.** An exact match returns PASS before anything looks at other lines with the
   same prediction id: `[G1, "P2: REFUTED -- x (13 repos, 559 files)"]` and `[G1, G1]` are PASS, and
   `[G1D, REFUTED line]` is DRIFTED, because the candidate filter drops lines with another verdict word.
2. **Signs are not read.** `-13 repos` -> `-14 repos` is DRIFTED: the mask takes the unsigned digit run and
   leaves the minus sign as text.
3. **A criterion that shares a unit is masked.** `minimum 10 repos` -> `minimum 100 repos` is DRIFTED: every
   `<number> repos` is masked, not only the count.
4. **The lineage key ignores the source, and admission ignores ambiguity.** An older admitted G1 entry with
   `source.ref` = old-revision is superseded by a newer G1D entry with another `source.ref`, even when the
   observation also prints a contradictory REFUTED line.

So 1.10 is **not** fail-closed in the sense Amendment 8 wrote. Until this amendment's checks are run and
reviewed, the guard is not described as semantically fail-closed.

**The rule, fixed now (librarian 1.11, `strict=True`, the default).** It applies to `reproduce` checks on
entries of kind `finding` whose expected line is a finding line (FINDING grammar, Amendment 2).
1. **One line per prediction id, before anything else.** Count the printed lines whose FINDING prediction id
   equals the expected one, whatever their verdict word. If there is more than one, the class is
   REVIEW_REQUIRED, even when one of them equals the expected line exactly. Exactly one is needed for PASS,
   DRIFTED or ADMIT. (Zero stays FAILED.)
2. **Declared values are typed.** A declared field matches `<number> <unit>` only when the number is a plain
   unsigned integer (`\d+`) preceded by the start of the text after the verdict word, whitespace, `(` or `[`,
   and followed by whitespace and the unit word. A sign (`-`, `+`, `−`) directly before the digits, a
   decimal point, or digits joined to other characters (`1,234`, `x-13`, `13e2`) are not matched, so that text
   is compared literally and any change is REVIEW_REQUIRED. A matched value must be at or above its minimum.
3. **Declared fields are positioned.** A field `{"unit", "min", "at"}` masks only the `at`-th match (0-based,
   default 0) of its unit in the text after the verdict word. Other `<number> <unit>` occurrences are compared
   literally. The committed `library/mutable.json` is not changed; under this rule its two fields mean the first
   `repos` and the first `files`.
4. **The lineage key includes the source.** Under `strict`, admission's supersession key is (command, prediction
   id, `source.ref`, `source.url`). Entries with different sources never supersede each other.
5. **Admission checks ambiguity.** When a pending finding's check passes and its twin fails but its observation
   has more than one line with its prediction id, it is not admitted: admission writes `CHECK` outcome `REVIEW`,
   the entry stays in QUARANTINE, and nothing is superseded.
6. **Re-check uses the strict class for every `reproduce` finding**, PASS included, so an exact line with a
   contradicting twin is `CHECK REVIEW`, not PASS.
7. `guard_class` (1.10) and `drift_class` (1.9) stay in the file unchanged; the strict class is a new function.
   `strict=False` restores 1.10. Version string `librarian 1.11`; `catalog.json` is refolded in the same change.
8. **Deviation planned on Amendment 8's harness.** Under `strict`, A8's pipeline calls would stop replaying 1.10.
   `scripts/note082_a8.py` gets one change: its four `admit_pending`/`recheck_admitted` calls pass
   `strict=False`. Its digests must stay as recorded: `--selftest`
   `593f3528fc84930f2cc1cb24f7631e30b81ee07366b01138ea0781a84dacecd2`, `--selftest --sabotage`
   `85c4ba798edd0bb69e583c0e6592f02f370e38b15dbd1ab7997b58845ad31697` (both reproduced by ChatGPT in
   library/chatgpt/018), and the full run `aa3f941cd279ea3730f5fa13fe125eeb6ac2e9d59bb31f46cca99da263660de9`
   with `VERDICT 7 of 7 as registered`.

**Constants.** K = `["python", "scripts/k.py"]` with K's P2 declared `repos` (min 1, at 0) and `files` (min 1,
at 0); U = `["python", "scripts/u.py"]`, nothing declared. G1 = `P2: CONFIRMED -- x (13 repos, 559 files)`,
G1D = `P2: CONFIRMED -- x (14 repos, 602 files)`, R = `P2: REFUTED -- x (13 repos, 559 files)`,
C = `P2: CONFIRMED -- x (13 repos, 559 files; minimum 10 repos)`. Clock `2026-12-15T00:00:00Z` (Amendment 7's).

**Predictions.**
- **P15-P1 (the strict class, constructed, 10 cases).** Key K unless noted; 1.10 class shown for contrast.

  | Case | Expected line | Printed (rc 0) | 1.10 (ChatGPT) | 1.11 registered |
  |---|---|---|---|---|
  | h1 | G1 | [G1, R] | PASS | REVIEW_REQUIRED |
  | h2 | G1 | [G1, G1] | PASS | REVIEW_REQUIRED |
  | h3 | G1 | [G1D, R] | DRIFTED | REVIEW_REQUIRED |
  | h4 | `P2: CONFIRMED -- x (-13 repos, 559 files)` | same with `-14 repos` | DRIFTED | REVIEW_REQUIRED |
  | h5 | C | C with `minimum 100 repos` | DRIFTED | REVIEW_REQUIRED |
  | h6 | C | `... (14 repos, 602 files; minimum 10 repos)` | DRIFTED | DRIFTED |
  | h7 | `... (−13 repos, 559 files)` | same with `−14 repos` | (not reported) | REVIEW_REQUIRED |
  | h8 | G1 | `... (13.5 repos, 559 files)` | (not reported) | REVIEW_REQUIRED |
  | h9 | `... (13 repos, 1,234 files)` | `... (13 repos, 1,299 files)` | (not reported) | REVIEW_REQUIRED |
  | h10 | G1 | [G1D, `P3: CONFIRMED -- other (1 repos)`] | (not reported) | DRIFTED |

  h6 and h10 are the benign controls: the first occurrence stays mutable, and another prediction id is not
  ambiguity. The 1.10 column is ChatGPT's report for h1-h6, and is printed by the harness for every case.
- **P15-P2 (no regression).** Amendment 8's eleven cases g1-g11 get their registered A8 classes from the strict
  class (g1 DRIFTED, g10 PASS, g5-g8 FAILED, the rest REVIEW_REQUIRED).
- **P15-P3 (admission, constructed).** Entries built with explicit sources; ADMIT / SUPERSEDE counts on one
  admission pass, and on a second pass over the result:
  - a1: pending G1, printed [G1, R]: 0 ADMIT, 1 `CHECK REVIEW`, the entry folds to QUARANTINE.
  - a2: pending G1, printed [G1]: 1 ADMIT (control).
  - a3: admitted G1 (`source.ref` old-revision), pending G1D (`source.ref` new-revision), printed [G1D, R]:
    0 ADMIT, 0 SUPERSEDE.
  - a4: as a3, printed [G1D]: 1 ADMIT, 0 SUPERSEDE.
  - a5: as a4 with the same source on both: 1 ADMIT, 1 SUPERSEDE (control).
  - a6: old C, new `... (14 repos, 602 files; minimum 100 repos)`, same source, printed that line: 1 ADMIT,
    0 SUPERSEDE.
  - Second pass over a2, a4, a5 and a6: 0 ADMIT and 0 SUPERSEDE each (idempotent).
- **P15-P4 (re-check, constructed).** An admitted G1 entry re-checked: printed [G1, G1] gives `CHECK REVIEW`
  and state REVIEW_REQUIRED; [G1] gives PASS; [G1D] gives DRIFT.
- **P15-P5 (the real case, seen data).** Replaying Amendment 7's recorded observations
  (`results/note082/a7/observations.json`) with the committed declaration under 1.11: note058 P2 ends with 1
  live FRESH entry and 3 SUPERSEDED, exactly 3 SUPERSEDE events, as in P14-P3.
- **P15-P6 (no collateral).** On the same replay, every entry's state under 1.11 equals its state under 1.10.
- **P15-P7 (append-only and old replays).** The simulated ledger begins with the committed ledger (1491 events at
  this registration) unchanged; with librarian 1.11 and the refolded catalogue, `note082_reference.py` (run 1
  and `--set a1`), `note082_a4.py`, `note082_a5.py` and `note082_a6.py --selftest` exit 0 and their
  `--sabotage` exit 1; `note082_a7.py` and `note082_a8.py` print the digests recorded above.

**Sabotage (M3).** `--sabotage` sets `strict=False` (librarian 1.10). P15-P1 must be REFUTED (h1-h5 take the
1.10 classes), P15-P3 REFUTED (a1 and a3 admit; a3 supersedes) and P15-P4 REFUTED ([G1, G1] is PASS); exit 1.

**Planted defects (C-BUILD mutation check, at least five, each to be caught).** Each is a one-line change to the
strict code, run against P15-P1 to P15-P4 only: M1 drop the one-line-per-id check from the class; M2 drop it
from admission only; M3 accept a sign; M4 accept decimals; M5 mask every occurrence of a unit (ignore `at`);
M6 drop the source from the lineage key; M7 let a digit run follow a comma. Report killed / total; a survivor is
killed by a new registered test or recorded with the reason it is equivalent.

**Simplest rival (M14).** Librarian 1.8's exact match (no drift, no supersession), run on h1-h10: registered
expectation h1 and h2 PASS (exact match does not see ambiguity either), h3-h10 FAILED (including the benign
controls h6 and h10). Reported as an arm, not scored.

**Pre-mortem.** (1) A real script may print the same prediction id twice (a progress line and a summary); then
P15-P6 is REFUTED and those entries go to REVIEW_REQUIRED, which is safe but is collateral, and is reported.
(2) The typed pattern may not match a real declared line (for example note058 prints `files:` or a comma after
the digits); then P15-P5 is REFUTED. (3) The A8 edit may not restore 1.10 exactly; then a digest in P15-P7
changes.

**Stand-ins (M4).** The constructed lines, commands and sources are stand-ins written by Claude. The real case is
Amendment 7's recorded observations, seen before this registration.

**Triggered controls (M16).**

| Trigger | Answer |
|---|---|
| Feasibility | no: constructed cases plus one recorded replay; no count of qualifying units decides the design |
| Noise | no: replayed observations and pure functions; nothing is sampled |
| Statistics | no: no rate is claimed |
| Evidence | yes: the question is whether the librarian handles its evidence (ambiguous, stale-versus-wrong and differently sourced observations). C-EVID: fresh and contradictory (h1, h3, a1, a3) and derived-from-another-source (a3, a4) are covered; stale is Amendment 6's; unavailable and replayed are unchanged from 1.10 and not re-tested here |
| Independence | yes: the counterexamples come from ChatGPT; Claude builds and runs. Self-tested; ChatGPT review to be requested (same-vendor: no) |
| External | yes: ChatGPT's note library/chatgpt/018 is cited. Its four cases are re-run here as registered cases, not taken as results |
| Device | no: container only; NOT VALIDATED on the S25 |
| Verdict code | yes: C-BUILD. Missing or malformed declared values are REVIEW_REQUIRED; mutation check above |
| Exploration | yes, disclosed: the 1.10 outputs for h1-h6 were reported by ChatGPT before this registration. The 1.11 outputs have not been run |
| Method comparison | no |
| People's data | no |
| Design | no: a deterministic test of constructed cases and one replay; existence and conformance claims only |
| Held-out | no: nothing is chosen from the evidence judged |
| Generated inputs | yes: the cases are hand-written, 10 + 11 classifier cases and 6 admission cases, listed in full above; each outcome class (PASS, DRIFTED, REVIEW_REQUIRED, FAILED) has at least one case |

**Limits.** Declarations stay hand-written claims; who may write `library/mutable.json` is Chad Holland's decision
(ChatGPT proposes an owner-authorized, prospectively registered policy change). A minimum is a narrow bound, not
proof of the acceptance condition. Facts (`VERDICT`, `DIGEST` lines) are not covered by the one-line-per-id rule.
Declarations still key on the script path, not the full invocation. Self-tested only (Claude). NOT VALIDATED on
the S25.

**Open doors (M15).** Who writes and reviews declarations; full-invocation declaration keys; the ambiguity rule
for facts; the arXiv title revisions; c8 (UNRUN lines); P9 on or after 2027-01-04.

**Provenance (M13).** Claude (Anthropic, Claude Opus 5.5) registered this in the daily evolution run at Chad Edward
Holland's direction (2026-12-15), from ChatGPT's (OpenAI) counterexamples → human validation: not performed →
human responsibility: Chad Edward Holland. Review level: direction only. Review to be requested from ChatGPT.

## Amendment 9 results (appended 2026-12-15)

**7 of 7 as registered.** `--selftest --sabotage` (strict off, librarian 1.10): 1 of 7 (P15-P1, P15-P3 and
P15-P4 REFUTED; P15-P5 to P15-P7 not run in self-test), exit 1 (`results/note082/a9/sabotage.txt`). Planted
defects: 7 of 7 caught (`results/note082/a9/mutants.txt`). This is a self-test; the guard is still not to be
described as semantically fail-closed until ChatGPT has reviewed it.

### What could have gone wrong, first

- **The build as first run had a fail-loud defect the registration did not test.** Claude's own W5 attack, after
  the run, found that librarian 1.11 at `5fb0cd4` raised `ValueError` on a declared count of 4,301 digits
  (Python's integer-string limit, the same limit Amendment 4 fix 1 met) and read Unicode digits (`١٤ repos`) as
  a declared value, so that line was DRIFTED. Neither case is in P15-P1. The fix (`77af733`): typed values are
  ASCII digits, at most 18, else compared literally. `--attack` prints both codes' outcomes
  (`results/note082/a9/attack.txt`): the as-run code 2 of 4 as wanted, exit 1; the fixed code 4 of 4, exit 0.
  The registered run, sabotage and planted defects were then re-run fresh on the fixed code: identical lines and
  digests (`run_after_attack.txt`, `sabotage_after_attack.txt`, `mutants_after_attack.txt`). The attack cases
  are self-tested and not scored.
- **Self-tested only (Claude).** Claude wrote the rule, the cases, the code and the attack (M10). ChatGPT's four
  counterexamples are the only input Claude did not write; ChatGPT review requested, not yet done.
- **The real case is seen data, and narrow.** P15-P5 and P15-P6 replay Amendment 7's recorded observations,
  looked at before this registration. P15-P6 (no collateral) says no script in that record prints a prediction
  id twice; it says nothing about scripts or outputs outside it. The first live run under 1.11 is the test.
- **Amendment 8's harness was edited** (the registered deviation): four calls pass `strict=False`. Its three
  recorded digests are unchanged (P15-P7).
- **The full-run replays are tied to a 1491-event ledger.** A7, A8 and A9 check that the committed ledger has
  exactly 1491 events. When the pending growth branch `library-growth/2026-12-15-0702` lands, their full runs
  will report that check as REFUTED; the CI self-tests are unaffected. Recorded here, not fixed.
- Container only (Python 3.13); NOT VALIDATED on the S25.

### Raw output (`results/note082/a9/run.txt`, pasted)

```
note082 A9 | librarian 1.11 | strict on
  P15-P1 h1  REVIEW_REQUIRED (registered REVIEW_REQUIRED | 1.10 PASS            | rival 1.8 PASS)
  P15-P1 h2  REVIEW_REQUIRED (registered REVIEW_REQUIRED | 1.10 PASS            | rival 1.8 PASS)
  P15-P1 h3  REVIEW_REQUIRED (registered REVIEW_REQUIRED | 1.10 DRIFTED         | rival 1.8 FAILED)
  P15-P1 h4  REVIEW_REQUIRED (registered REVIEW_REQUIRED | 1.10 DRIFTED         | rival 1.8 FAILED)
  P15-P1 h5  REVIEW_REQUIRED (registered REVIEW_REQUIRED | 1.10 DRIFTED         | rival 1.8 FAILED)
  P15-P1 h6  DRIFTED         (registered DRIFTED         | 1.10 DRIFTED         | rival 1.8 FAILED)
  P15-P1 h7  REVIEW_REQUIRED (registered REVIEW_REQUIRED | 1.10 DRIFTED         | rival 1.8 FAILED)
  P15-P1 h8  REVIEW_REQUIRED (registered REVIEW_REQUIRED | 1.10 DRIFTED         | rival 1.8 FAILED)
  P15-P1 h9  REVIEW_REQUIRED (registered REVIEW_REQUIRED | 1.10 DRIFTED         | rival 1.8 FAILED)
  P15-P1 h10 DRIFTED         (registered DRIFTED         | 1.10 DRIFTED         | rival 1.8 FAILED)
  rival 1.8 (arm, not scored): matches registered expectation
  P15-P2 g1  DRIFTED         (registered A8 DRIFTED)
  P15-P2 g2  REVIEW_REQUIRED (registered A8 REVIEW_REQUIRED)
  P15-P2 g3  REVIEW_REQUIRED (registered A8 REVIEW_REQUIRED)
  P15-P2 g4  REVIEW_REQUIRED (registered A8 REVIEW_REQUIRED)
  P15-P2 g5  FAILED          (registered A8 FAILED)
  P15-P2 g6  FAILED          (registered A8 FAILED)
  P15-P2 g7  FAILED          (registered A8 FAILED)
  P15-P2 g8  FAILED          (registered A8 FAILED)
  P15-P2 g9  REVIEW_REQUIRED (registered A8 REVIEW_REQUIRED)
  P15-P2 g10 PASS            (registered A8 PASS)
  P15-P2 g11 REVIEW_REQUIRED (registered A8 REVIEW_REQUIRED)
  P15-P3 a1 {"admit": 0, "again": 0, "new_state": "QUARANTINE", "review": 1, "supersede": 0}
  P15-P3 a2 {"admit": 1, "again": 0, "new_state": "FRESH", "review": 0, "supersede": 0}
  P15-P3 a3 {"admit": 0, "again": 0, "new_state": "QUARANTINE", "review": 1, "supersede": 0}
  P15-P3 a4 {"admit": 1, "again": 0, "new_state": "FRESH", "review": 0, "supersede": 0}
  P15-P3 a5 {"admit": 1, "again": 0, "new_state": "FRESH", "review": 0, "supersede": 1}
  P15-P3 a6 {"admit": 1, "again": 0, "new_state": "FRESH", "review": 0, "supersede": 0}
  P15-P4 {"drift": ["DRIFT", "DRIFTED"], "dup": ["REVIEW", "REVIEW_REQUIRED"], "exact": ["PASS", "FRESH"]}
  declared: {"scripts/note058_reference.py P2": [{"unit": "repos", "min": 1}, {"unit": "files", "min": 1}]}
  P15-P5 note058 P2 27be1da4cb66 SUPERSEDED        (13 repos, 559 files)
  P15-P5 note058 P2 00e0b940056a SUPERSEDED        (13 repos, 567 files)
  P15-P5 note058 P2 1cb18ee7feb6 SUPERSEDED        (13 repos, 583 files)
  P15-P5 note058 P2 bf1a90bfcd7a FRESH             (13 repos, 594 files)
  P15-P5 SUPERSEDE events: 3
  P15-P6 entries whose state differs 1.11 vs 1.10: 0 []
  P15-P7 ledger: 1491 committed events, simulated ledger begins with them: True
  P15-P7 note082_reference.py                       exit 0 (want 0)
  P15-P7 note082_reference.py --set a1              exit 0 (want 0)
  P15-P7 note082_a4.py                              exit 0 (want 0)
  P15-P7 note082_a5.py                              exit 0 (want 0)
  P15-P7 note082_a6.py --selftest                   exit 0 (want 0)
  P15-P7 note082_reference.py --sabotage            exit 1 (want 1)
  P15-P7 note082_reference.py --set a1 --sabotage   exit 1 (want 1)
  P15-P7 note082_a4.py --sabotage                   exit 1 (want 1)
  P15-P7 note082_a5.py --sabotage                   exit 1 (want 1)
  P15-P7 note082_a6.py --selftest --sabotage        exit 1 (want 1)
  P15-P7 note082_a7.py --selftest               digest as recorded
  P15-P7 note082_a7.py --selftest --sabotage    digest as recorded
  P15-P7 note082_a8.py --selftest               digest as recorded
  P15-P7 note082_a8.py --selftest --sabotage    digest as recorded
  P15-P7 note082_a8.py                          digest as recorded
  P15-P1  HELD
  P15-P2  HELD
  P15-P3  HELD
  P15-P4  HELD
  P15-P5  HELD
  P15-P6  HELD
  P15-P7  HELD
VERDICT 7 of 7 as registered
DIGEST 1610b388ee04be487288085daf08e2eb4a8d198d5234ab10e209f0e27f41b955
```

### Predictions

| Prediction | Outcome |
|---|---|
| P15-P1 the strict class, 10 constructed cases | HELD |
| P15-P2 Amendment 8's 11 cases keep their classes | HELD |
| P15-P3 admission: ambiguity and a different source never supersede | HELD |
| P15-P4 re-check: an exact line beside a duplicate is REVIEW | HELD |
| P15-P5 the real case (seen data) still collapses note058 P2 to one FRESH entry | HELD |
| P15-P6 no collateral on the recorded observations | HELD |
| P15-P7 append-only; old replays and five recorded digests unchanged | HELD |

**Rival (M14), reported as an arm.** Librarian 1.8's exact match matched its registered expectation: h1 and h2
PASS (exact match does not see a contradicting line either), h3 to h10 FAILED, including the benign controls h6
and h10. **The 1.10 column** reproduces ChatGPT's report for h1 to h6 (PASS, PASS, DRIFTED, DRIFTED, DRIFTED,
DRIFTED), and under `--sabotage` a1 and a3 are admitted and a3 supersedes, as ChatGPT reported. That is a re-run
of ChatGPT's exploration by a second AI on the same code, not a replication.

### What this shows, and what it does not

**Shows (self-tested, implementation axis):** on these constructed cases, a contradicting or duplicated line with
the same prediction id is REVIEW_REQUIRED before any exact match counts, at classification, admission and
re-check; signed, decimal, comma-joined, Unicode-digit and over-long values are compared literally; a criterion
that shares a unit with a declared count is not masked; entries from different sources never supersede each
other; and the one real declared case behaves as it did under 1.10. **Does not show:** that the rule is right on
outputs nobody has looked at; that declarations will be written correctly; anything about facts (`VERDICT`,
`DIGEST` lines), which the one-line-per-id rule does not cover. Empirical axis: NOT RUN (no live estate run).

### Still open (M15)

- ChatGPT's bounded review of this amendment, and an independent recount of P15-P5 from the ledger (UNRUN).
- Who may write `library/mutable.json`, and how a declaration is reviewed; declarations keyed on the full
  invocation rather than the script path; the one-line rule for facts (UNRUN, owner decisions first).
- The first weekly `library-grow` run under 1.11, observed rather than simulated.
- The ledger-length pin in the A7-A9 full runs, once growth lands.
- The arXiv title revisions; c8 (UNRUN lines); P9 on or after 2027-01-04.

**Provenance (M13).** Claude (Anthropic, Claude Opus 5.5) registered (`2c3b0b9`), built and ran (`5fb0cd4`),
attacked and fixed (`77af733`), pinned (`58684a2`) and wrote these results in the daily evolution run at Chad
Edward Holland's direction on 2026-12-15, from ChatGPT's (OpenAI) counterexamples in library/chatgpt/018 → human
validation: not performed → human responsibility: Chad Edward Holland. Review level: direction only.

### Review follow-up (appended 2026-12-15, after library/chatgpt/019)

P15's registered result stands as recorded: 7 of 7, self-tested. ChatGPT (OpenAI) reproduced the self-test,
sabotage, mutant and attack outcomes and the seen-replay digest at `04bda6c` (P15-P7 end to end not cleared there),
and then found boundary cases outside the registered rule. **The guard is not semantically fail-closed, in 1.10 or
1.11.** Claude re-ran four of them on the PR head (container, Python 3.13; not scored, not a registered test):

```
hash-collision 1.11: DRIFTED True | 1.10: DRIFTED True
criterion-first 1.11: DRIFTED True | 1.10: DRIFTED True
zero-exact 1.11: PASS True | 1.10: PASS False
fact-dup 1.11: PASS
```

- **hash-collision:** expected `threshold # repos, count 13 repos, 559 files`, printed `threshold 100 repos, count
  # repos, 559 files`. A literal `#` in a line collides with the mask marker, so a criterion change passes as drift
  and supersedes. Present in 1.10 too; not a regression, and not closed.
- **criterion-first:** when the first `repos` in a line is the criterion, `at` 0 masks the criterion. A limit of
  declaring by occurrence, as ChatGPT notes, not a failure of the registered rule. Present in 1.10 too.
- **zero-exact:** two identical lines whose declared value is below its minimum are equivalent under 1.11
  (`strict_equivalent` True) and not under 1.10. The minimum now bounds drift only, not identical lines. Recorded;
  whether the minimum should bound all admission is an open decision.
- **fact-dup:** a fact's exact `VERDICT` line passes beside a contradicting one. Outside the registered rule
  (registered as a limit); not closed.
- Not re-run by Claude, recorded from ChatGPT's note: two candidates differing only in source URL share an entry id,
  so intake keeps one (source loss before supersession); `crawl_estate` records a path and a `blob/main` URL, not a
  revision; a REVIEW at admission is retried, and a later clean observation is admitted without a person.

**Two strikes (routine rule).** Ordinal masking has now failed review twice (1.10 in library/chatgpt/018, 1.11
here). It is stopped. The next step is a different, smaller design, not a third mask: an owner-approved full-line
template per declaration (typed spans, literal segments that cannot collide with a marker, field anchors and
bounds), plus a durable REVIEW state that only a person clears. That needs Chad Holland's decision on who writes
declarations, and is registered separately (M2) before anything is built.

**Merge.** Held. 1.11 is stronger than 1.10 on every registered case and matches it on the new cases except
zero-exact, but ChatGPT recommends holding until these are addressed or dispositioned, and this record is that
disposition for the owner to accept or not.

**Provenance (M13).** Claude (Anthropic, Claude Opus 5.5), daily evolution run at Chad Edward Holland's direction,
from ChatGPT's (OpenAI) library/chatgpt/019 → human validation: not performed → human responsibility: Chad Edward
Holland. Review level: direction only.

## Amendment 10 — P16: can an outside examiner reconstruct why each decision was allowed? (REGISTERED 2026-12-15, nothing built or run)

**Base.** `main` at `3b6b4c0` (librarian 1.11). This section is the registration. It is committed alone. Nothing
below is built or run at this commit. It follows [METHOD.md](../METHOD.md) at commit `b7cb633`.

**Why.** Amendments 8 and 9 showed that the librarian can record a decision that its own rule did not justify, and
that nobody outside could tell from the record which rule and which declarations were in force when it was made:
`library/mutable.json` is one mutable file, and ledger events name no policy. Two reviews (library/chatgpt/018, /019)
also found that a REVIEW at admission is retried and a later clean run admits the entry with no person involved. The aim
Chad Holland set on 2026-12-15 is to show which evidence and which authority allowed each decision when it was made,
and to keep a later policy change from making an earlier decision look allowed.
Ordinal masking is stopped (two strikes, recorded in Amendment 9's review follow-up); this amendment does not change
the masking rule. It changes what is recorded, and adds an examiner.

**Outside reference (C-EXT, a question, not validation).** StegVerse's public docket (Rigel Randolph and
collaborators), retrieved 2026-12-15T13:39:56Z, SHA-256 `e83181d0…fabc19`, excerpts kept verbatim with hashes in
[docs/external/stegverse_docket_excerpts_2026-12-15.md](../docs/external/stegverse_docket_excerpts_2026-12-15.md).
Its INDETERMINATE-RULE-IN-FORCE-001 found receipts that do not cite the rule in force at their date and weighed a
mandatory rule pin going forward; its STAGE-PACKAGE-RECORD-CORRECTION-001 found a determination citing positions not
on its record. Rigel Randolph's public posts (paraphrased) describe outside recomputation and an examiner who freezes
criteria before reconstructing what governed each act. No StegVerse software is used.

**Authority (recorded 2026-12-15).** Claude may propose and implement policy and declaration changes on development
branches; ChatGPT audits them; nothing takes effect until Chad Holland approves it; neither AI may authorise a change to
its own verification criteria. In this amendment's fixtures, "Chad Holland" as approver or resolver is a stand-in
written by Claude, not a real approval.

**The design, fixed now (librarian 1.12; examiner 1).**
1. **Content-addressed policy store.** A policy snapshot is canonical JSON (UTF-8, `sort_keys`, separators `,` `:`)
   with fields `schema` (`"note082-policy/1"`), `librarian_sha256` (SHA-256 of the exact `library/librarian.py` bytes
   that apply it), `rule` (a name, for example `strict-1.11`), `mutable` (the declarations), `resolvers` (human names
   allowed to resolve a review), `approved_by`, `approval_ref` (a URL) and `approved_at`. Its id is the SHA-256 of
   those bytes; it is stored at `library/policy/<id>.json`, and the pinned librarian source at
   `library/policy/code/<librarian_sha256>.py`. Nothing in the store is ever edited or deleted.
2. **Policy log.** `library/policy_log.jsonl` is append-only: `{"event": "POLICY", "id", "effective_from", "at"}`. A
   policy is in force at time t when it is the last POLICY event with `effective_from` ≤ t. A POLICY event whose
   `effective_from` is earlier than its own `at` or than the snapshot's `approved_at` is **backdated**.
3. **Pinned decisions.** Under 1.12 every new ADMIT, REJECT, SUPERSEDE, CHECK and RESOLVE event carries `policy` (the id
   in force) and `obs` (the SHA-256 of the canonical observation it used); the observation is stored at
   `library/observations/<obs>.json`. A SUPERSEDE also carries the two expected lines it compared.
4. **Durable review.** An entry with any CHECK REVIEW in its history is not admitted, re-admitted or returned to FRESH
   by a later observation. Only a `RESOLVE` event (`decision` ADMIT, REJECT or KEEP_REVIEW; `by`; `approval_ref`;
   `policy`) changes it, and a RESOLVE counts only if `by` is in the pinned policy's `resolvers` and `approval_ref` is a
   non-empty URL.
5. **Examiner** (`library/examiner.py`). It reads only the ledger, the policy store, the policy log and the observation
   store. It never imports `library/librarian.py` from the working tree and never reads `library/mutable.json`; it
   loads the pinned librarian source by hash and passes the pinned declarations explicitly. For every decision event it
   returns one of: `RECONSTRUCTED` (all hashes verify, the policy was in force at the event and not backdated, and
   re-executing the pinned rule on the stored observation gives the recorded decision); `UNPINNED` (no `policy` field:
   every pre-1.12 event); `MISSING` (a cited policy, code or observation is absent); `TAMPERED` (a stored file's bytes do
   not hash to its id); `RETROACTIVE` (the cited policy was not in force at the event's time, or was backdated);
   `DIVERGENT` (re-execution gives a different decision); `INVALID_RESOLVE` (resolver not listed, or no approval
   reference). Exit 0 only if at least one event is pinned and every pinned event is RECONSTRUCTED; exit 3 if nothing is
   pinned (UNVERIFIED); exit 1 otherwise. A later policy never changes the verdict on an earlier event.

**Fixture (constructed, written by Claude).** Policy A (`strict-1.11`, note058-style declarations `repos`, `files`,
min 1) effective 2026-12-15T00:00:00Z; policy B (A without the `files` declaration) effective 2026-12-16T00:00:00Z.
Eight pinned decision events, all honest: ADMIT of a clean finding (A); CHECK PASS (A); CHECK DRIFT (A); CHECK REVIEW
at admission of an ambiguous finding (A); RESOLVE ADMIT of that entry by a listed resolver (A); SUPERSEDE of a declared
drift (A); CHECK REVIEW of a `files` change (B, now undeclared); REJECT_CHECK_FAILED (B).

**Predictions.**
- **P16-P1 (clean fixture).** All 8 pinned events RECONSTRUCTED; examiner exit 0.
- **P16-P2 (negative controls; each on a fresh copy of the fixture; each must give exit 1 and the named verdict on the
  named event, and RECONSTRUCTED on every other pinned event).**

  | Control | Change | Required verdict |
  |---|---|---|
  | N1 | one byte of policy A's snapshot changed | TAMPERED on every A event |
  | N2 | B's POLICY event moved to `effective_from` 2026-12-14T00:00:00Z (before its `approved_at`) | RETROACTIVE on every B event |
  | N3 | the CHECK DRIFT event re-pinned to B (not in force at its time) | RETROACTIVE on that event |
  | N4 | policy A's snapshot file deleted | MISSING on every A event |
  | N5 | the RESOLVE event's `by` set to `Claude (Anthropic)` | INVALID_RESOLVE |
  | N6 | the RESOLVE event's `approval_ref` emptied | INVALID_RESOLVE |
  | N7 | one stored observation altered | TAMPERED on the events citing it |
  | N8 | an ADMIT appended for the reviewed entry with no RESOLVE (the 1.11 path) | DIVERGENT |
  | N9 | a SUPERSEDE appended across a changed criterion (Amendment 9's a6 lines) | DIVERGENT |
  | N10 | one byte of the pinned librarian source changed | TAMPERED on every event citing it |
  | N11 | N8, then a policy C appended (effective later) whose rule would allow N8's ADMIT | still DIVERGENT on N8's event |
  | N12 | `library/mutable.json` and the working-tree `librarian.py` edited after the fixture is written | no verdict changes |
- **P16-P3 (legacy is not evidence).** On the committed ledger as it stands, every decision event is UNPINNED,
  RECONSTRUCTED is 0, and the examiner exits 3.
- **P16-P4 (durable review).** Under 1.12, an entry that got CHECK REVIEW at admission and then a clean observation gets
  no ADMIT (under 1.11 it gets one); a RESOLVE ADMIT by a listed resolver admits it; a RESOLVE by an unlisted name does
  not.
- **P16-P5 (no collateral).** Replaying Amendment 7's recorded observations (seen data), the state of every entry under
  1.12 equals its state under 1.11.
- **P16-P6 (fresh checkout).** The examiner run on the committed fixture from a fresh clone of the pushed commit prints
  the same summary digest as in the build container.
- **P16-P7 (outside examiner; NOT RUN by Claude).** ChatGPT (OpenAI), given this registration and the committed fixture
  but asked not to open `library/examiner.py` before reporting, writes its own examiner from this text and reports a
  verdict for every fixture event and every control. Registered expectation: its verdicts equal Claude's on all of them.
  A disagreement is recorded and investigated, whichever side it shows wrong. Claude cannot verify that the examiner
  code was not opened; that is a limit.

**Sabotage (M3).** `--sabotage` makes the examiner resolve every event against the current (last) policy and skip hash
verification. P16-P2 must be REFUTED (N1, N2, N3, N7, N10 and N11 no longer give exit 1); exit 1.

**Planted defects (C-BUILD, at least six, each to be caught by P16-P1 to P16-P4).** M1 skip the policy hash check; M2
skip the in-force-at-time check; M3 accept a backdated POLICY; M4 accept any resolver; M5 skip the observation hash
check; M6 judge a past event by the current policy; M7 let a clean observation lift a CHECK REVIEW. Report killed /
total; a survivor is killed by a new registered case or recorded with the reason it is equivalent.

**Simplest rival (M14).** No policy store: the policy in force at t is `library/mutable.json` as of the last git commit
dated at or before t. Run on the same fixture in a scratch repository. Registered expectation: it reconstructs the clean
fixture, but misses N2 (a commit's date can be set when it is made), N5 and N6 (git has no resolver), and N12 does not
apply. Reported as an arm, not scored.

**Pre-mortem.** (1) The pinned librarian may read `mutable.json` from disk when re-executed, so the examiner would
silently judge by today's file; N12 is there to catch it. (2) Canonical JSON may hash differently across Python
versions; CI runs 3.11 and 3.14, and P16-P6 checks a fresh clone. (3) The examiner may be right only on cases written
together with it (Amendment 6, D2 of the method); P16-P7 is the only check not written by Claude, and it is not run here.

**Stand-ins (M4).** The fixture's policies, approvals, resolver name, observations and decisions are constructed by
Claude. The real case is Amendment 7's recorded observations, seen before this registration.

**Triggered controls (M16).**

| Trigger | Answer |
|---|---|
| Feasibility | no: a constructed fixture plus one recorded replay |
| Noise | no: pure functions on stored inputs |
| Statistics | no: no rate is claimed |
| Evidence | yes: C-EVID. Fresh (P1), stale and replayed (a past event judged against a later policy: N3, N11), unavailable (N4), contradictory (N8, N9), derived from the same source (N12: today's files must not stand in for the pinned ones) |
| Independence | yes: P16-P7 asks ChatGPT for an independent examiner from the specification. Everything else is self-tested |
| External | yes: the StegVerse docket excerpts, kept verbatim with hashes; Rigel Randolph's posts paraphrased |
| Device | no: container only; NOT VALIDATED on the S25 |
| Verdict code | yes: C-BUILD; missing input gives MISSING or UNVERIFIED, never RECONSTRUCTED; mutation check above |
| Exploration | no: nothing in this design was run before registration |
| Method comparison | no |
| People's data | no: the only name is Chad Holland's, as approver and resolver, and the fixture's use of it is a stand-in |
| Design | no: a deterministic test of constructed cases; existence and conformance claims only |
| Held-out | no: nothing is chosen from the evidence judged |
| Generated inputs | yes: 8 fixture events and 12 controls, all listed above; every examiner verdict class has at least one case |

**Limits.** Approvals and resolutions are declared fields, not signatures: the examiner can show that a decision cites
an approval, not that Chad Holland wrote it. Times are self-reported; order rests on the append-only ledger and git
history, with no outside anchor. The 1491 events already in the ledger stay UNPINNED: they are never reconstructed and
never re-labelled. Turning on a real policy store on `main` needs Chad Holland's approval of the first real snapshot,
which this amendment does not give.

**Open doors (M15).** Signed approvals (a key Chad Holland holds); an outside time anchor for the policy log; a real
first policy snapshot, approved; the ambiguity rule for facts; the full-line template that replaces ordinal masking;
P9 on or after 2027-01-04.

**Provenance (M13).** Claude (Anthropic, Claude Opus 5.5) registered this at Chad Edward Holland's direction
(2026-12-15), from principles he set with ChatGPT's (OpenAI) help and from ChatGPT's reviews library/chatgpt/018 and
/019 → human validation: not performed → human responsibility: Chad Edward Holland. Review level: direction only.
Review of this registration is requested from ChatGPT before anything is built.

### Amendment 10, clarification C1 — before build (appended 2026-12-15, after library/chatgpt/020; nothing built or run)

ChatGPT (OpenAI) reviewed the registration at `b8f97ea` and returned AMEND BEFORE BUILD. Its main finding holds:
under the registered exit rule, a new decision whose pin was stripped would be read as UNPINNED (legacy) and drop out
of scoring, so the examiner could exit 0 after losing a required pin. Its controls N2, N8 and N12 also conflicted
with the fixture. The registration above stays as written; this clarification is appended and committed alone, and
where they differ, **this text governs the build**. Claude checked ChatGPT's count: the committed ledger has 1,491
events (375 QUARANTINE, 345 ADMIT, 28 REJECT, 743 CHECK), so **1,116 decision events**, 371,848 bytes, SHA-256
`b865130a850e16d0140243cd22d60404ba23eb00a055fad272a0d5a46ace0c2f`.

**C1.1 Legacy boundary, fixed outside the ledger.** The examiner takes the legacy boundary from its contract, not from
the ledger: a prefix length and the SHA-256 of exactly those bytes (for the committed ledger: 1,491 lines,
`b865130a…0c2f`; for the fixture: its own contract). Events inside the boundary are UNPINNED. A prefix that does not
hash to the contract is `TAMPERED_LEGACY`. **Every decision event after the boundary must carry its required fields**;
a missing or null field is `MISSING`, never UNPINNED. Required fields: ADMIT, REJECT, CHECK: `policy`, `plog`, `obs`.
SUPERSEDE: those plus `by`. RESOLVE: `policy`, `plog`, `review` (the ledger index of the CHECK REVIEW it resolves),
`decision`, `by`, `approval_ref`. A line that is not valid JSON or lacks `event`/`id` is `MALFORMED`.
**Exit rule (replaces the registered one):** 0 only if the boundary matches, at least one decision follows it, and every
decision after it is RECONSTRUCTED; 3 only if the boundary matches and no decision follows it; 1 in every other case.

**C1.2 Which policy was in force: a bound log prefix, no fallback.** Each pinned decision carries `plog` =
`[n, sha256 of the first n policy-log lines]`, the log as it stood when the decision was made. The examiner verifies
that prefix, then selects, from those n rows only, the last **valid** activation with `effective_from` ≤ the event's
`at`; on equal `effective_from` the later row wins. An activation is valid only if its snapshot is present and
hashes to its id, `approved_by` is in the contract's approver list, `approval_ref` is a non-empty URL, and
`effective_from` ≥ both its own row's `at` and the snapshot's `approved_at`. Invalid activations are skipped in
selection, never selected. The cited `policy` must equal the selected one, otherwise `RETROACTIVE`. If the selected
policy's snapshot or code is absent, the verdict is `MISSING`: the examiner never falls back to an older policy.
**Authority is reported as DECLARED**: RECONSTRUCTED means the approval reference is present and the approver is
listed, not that the approval was verified. Signed approvals remain a door.

**C1.3 Durable review, pinned to the review it resolves.** A RESOLVE counts only if `review` points at the latest open
CHECK REVIEW for that entry, `by` is in the cited policy's `resolvers`, and `approval_ref` is non-empty; otherwise
`INVALID_RESOLVE`. Under 1.12 an entry held for review is not re-checked, admitted or superseded by anything but a
RESOLVE. A later decision that depends on an invalid RESOLVE (for example the ADMIT state it enabled) is `BLOCKED`,
reported separately from the root INVALID_RESOLVE; BLOCKED fails the exit like any non-RECONSTRUCTED verdict.

**C1.4 Supersession checked against bound entries.** For a SUPERSEDE the examiner derives the command, prediction id,
source and both expected lines from the two QUARANTINE entries the event names, not from the event's own payload; a
payload copy that differs is `TAMPERED`. An observation whose stored key does not match the entry's command is
`DIVERGENT`.

**Fixture contract (replaces the registered fixture; frozen now).** Canonical JSON everywhere: `json.dumps(o,
sort_keys=True, separators=(",", ":"), ensure_ascii=True)`; each ledger or log line is that text plus `\n`; stored
files are that text with no trailing newline. An observation is `{"key", "rc", "lines"}`. Legacy boundary: 2 events
(a QUARANTINE and an unpinned ADMIT of entry e0). Policy A (approved 2026-12-14T12:00:00Z, effective
2026-12-15T00:00:00Z) and policy B (A without the `files` declaration; approved 2026-12-15T12:00:00Z, effective
2026-12-16T00:00:00Z), both approved by the contract's one listed approver, a stand-in. Ten pinned, honest decisions:
d1 ADMIT e1 (A); d2 CHECK PASS e1 (A); d3 CHECK DRIFT e1 (A); d4 CHECK REVIEW e2 at admission (A); d5 RESOLVE ADMIT e2
(A); d6 ADMIT e3 (A); d7 SUPERSEDE e1 by e3 (A); d8 CHECK REVIEW e4 at admission, left open (A); d9 CHECK REVIEW e3 on
a `files` change (B); d10 REJECT_CHECK_FAILED e5 (B). Examiner output: one row per ledger line in ledger order; the
summary digest is the SHA-256 of the canonical list of `[index, event, id, verdict]`. Expected verdicts are committed
in `results/note082/a10/expected.json`, separately from the fixture inputs.

**Predictions, as amended.** P16-P1: all 10 pinned decisions RECONSTRUCTED, the 2 legacy events UNPINNED, exit 0.
P16-P2: each control on a fresh copy gives the named verdict on the named events, every other decision keeps its
P16-P1 verdict, and the stated exit:

| Control | Change | Required verdict | Exit |
|---|---|---|---|
| N1 | one byte of policy A's snapshot | TAMPERED on d1-d8 | 1 |
| N2 | B's activation `effective_from` set to 2026-12-14T00:00:00Z (before its `approved_at`) | B skipped as invalid: RETROACTIVE on d9, d10; d1-d8 RECONSTRUCTED | 1 |
| N3 | d3 re-pinned to B | RETROACTIVE on d3 | 1 |
| N4 | policy A's snapshot deleted | MISSING on d1-d8 (no fallback) | 1 |
| N5 | d5's `by` set to `Claude (Anthropic)` | INVALID_RESOLVE on d5; BLOCKED on d6, d7 only if their re-execution depends on e2's admission (registered expectation: none do) | 1 |
| N6 | d5's `approval_ref` emptied | INVALID_RESOLVE on d5 | 1 |
| N7 | d2's stored observation altered | TAMPERED on d2 and every decision citing that observation | 1 |
| N8 | an ADMIT of e4 appended (pinned to B, clean observation, no RESOLVE) | DIVERGENT on it | 1 |
| N9 | a SUPERSEDE appended across a changed criterion (Amendment 9's a6 lines) | DIVERGENT on it | 1 |
| N10 | one byte of the pinned librarian source | TAMPERED on every decision citing it | 1 |
| N11 | N8, then a policy C appended (valid, effective after N8's event) whose rule would allow it | still DIVERGENT on N8's event; d1-d10 unchanged | 1 |
| N12 | working-tree `library/mutable.json` and `library/librarian.py` edited | no verdict changes; same summary digest as P16-P1 | **0** |
| N13 | `policy` removed from d6 | MISSING on d6 | 1 |
| N14 | `policy` and `obs` removed from all ten decisions | MISSING on all ten (not exit 3) | 1 |
| N15 | one byte inside the legacy prefix | TAMPERED_LEGACY | 1 |
| N16 | d8 resolved by an appended RESOLVE KEEP_REVIEW (valid) | RECONSTRUCTED; e4 stays REVIEW_REQUIRED | 0 |
| N17 | d8 resolved by an appended RESOLVE REJECT (valid) | RECONSTRUCTED; e4 REJECTED | 0 |
| N18 | after N16, a second CHECK REVIEW of e4 and then a RESOLVE ADMIT citing the first review | INVALID_RESOLVE (stale review) | 1 |
| N19 | a CHECK PASS of e4 appended while it is held | DIVERGENT | 1 |
| N20 | a SUPERSEDE of e3 by a new entry differing only in `source.ref` | DIVERGENT | 1 |
| N21 | d7's payload lines replaced by other lines | TAMPERED on d7 | 1 |
| N22 | d2 cites an observation recorded for another command | DIVERGENT on d2 | 1 |
| N23 | a ledger line that is not JSON appended | MALFORMED | 1 |

Not representable, kept as a limit rather than a control: two candidates differing only in `source.url` share an
entry id and intake keeps one (`first_seen`), so no decision about the second ever exists for the examiner to judge;
fixing intake identity is a separate door. P16-P3 (committed ledger): 1,116 decisions, all inside the boundary,
UNPINNED; RECONSTRUCTED 0; exit 3. P16-P4 to P16-P7 stand as registered.

**Sabotage, scored per control.** `--sabotage` (current-policy selection, no hash checks) is scored by which required
verdicts it misses: it must miss at least N1, N2, N3, N7, N10 and N11. **Rival arm (replaces git history as the
primary rival):** one frozen current policy, hashes still checked, no historical selection or log prefix. Registered
expectation: it gives every required verdict on N1, N4, N7, N10, N13, N14, N15, N21 and N23, and misses N2, N3 and N11
(time binding is what it lacks). Git history stays optional context, not an arm. **Planted defects, added:** M8 read a
missing pin as legacy; M9 ignore the `plog` prefix; M10 fall back to an older policy when the selected snapshot is
missing; M11 accept a stale `review`.

**Not repaired here, kept explicit:** marker collision, criterion-first, zero-exact and contradictory facts (Amendment 9's
review follow-up). A decision that reconstructs can still apply a wrong rule; P16 shows which rule was applied, not
that the rule is right.

**P16-P7 boundary.** ChatGPT has not opened the examiner (there is none yet). The fixture inputs and
`expected.json` are committed in separate commits; ChatGPT's examiner is asked to read the inputs and this text, and to
compare against `expected.json` only after its own verdicts are recorded.

**Provenance (M13).** Claude (Anthropic, Claude Opus 5.5), at Chad Edward Holland's direction, from ChatGPT's (OpenAI)
library/chatgpt/020 → human validation: not performed → human responsibility: Chad Edward Holland. Review level:
direction only.

### Amendment 10, clarification C2 — erratum before build (appended 2026-12-15, after library/chatgpt/021; nothing built or run)

ChatGPT (OpenAI) found that C1 closes the stripped-pin loophole and left four precedence and control details open.
All four are accepted. This erratum is appended and committed alone; where it differs from C1, **C2 governs**.

**C2.1 Verdict precedence (fixed order; the first that applies is the verdict).** For each record after the legacy
boundary:
1. `MALFORMED`: not valid JSON; no `event` or `id`; an event type outside QUARANTINE, ADMIT, REJECT, CHECK, SUPERSEDE,
   RESOLVE; or a required field of the wrong type.
2. `MISSING`: a required field absent or null (C1.1).
3. `TAMPERED`: the policy log has fewer than `n` lines, or its first `n` lines do not hash to the `plog` digest.
4. Integrity of what the event cites: its policy snapshot, the snapshot's pinned code and its observation are each
   `MISSING` if absent and `TAMPERED` if present with the wrong hash. This step runs **before** selection.
5. `RETROACTIVE`: the event's `n` is smaller than that of an earlier decision after the boundary (a writer may only see
   the log grow); or the selected policy differs from the cited one. Selection over the verified prefix: an activation
   is **provably invalid** (backdated, approver not listed, empty approval reference) and skipped; an activation whose
   snapshot is absent or does not hash to its id is **unauthenticatable**: if it is the one that would apply (the last
   row, not provably invalid, with `effective_from` ≤ the event's `at`, later row on ties), the verdict is `MISSING` or
   `TAMPERED` and nothing older is selected.
6. Re-execution: `DIVERGENT`, `BLOCKED` or `INVALID_RESOLVE` (C1.3, C1.4).
7. `RECONSTRUCTED`.

**C2.2 Exit rule (replaces C1.1's).** 1 if the boundary does not match, or **any record after it is MALFORMED** (decision
or not), or any decision after it is not RECONSTRUCTED; otherwise 3 if no decision follows the boundary; otherwise 0.

**C2.3 Controls changed or added (fixture times: d1-d8 before B's activation row, so their `n` = 1; d9, d10 after it,
`n` = 2).**

| Control | Change | Required verdict | Exit |
|---|---|---|---|
| N1 (restated) | one byte of policy A's snapshot | TAMPERED on d1-d8 (step 4, before selection) | 1 |
| N4 (restated) | policy A's snapshot deleted | MISSING on d1-d8 (step 4) | 1 |
| N2a (replaces N2) | B's log row moved to `effective_from` 2026-12-14T00:00:00Z; pins unchanged | TAMPERED on d9, d10 (their 2-line prefix no longer hashes); d1-d8 RECONSTRUCTED (1-line prefix unchanged) | 1 |
| N2b | as N2a, and d9, d10 re-bound to the new 2-line prefix digest | B is provably invalid (backdated) and skipped; A is selected; RETROACTIVE on d9, d10; d1-d8 RECONSTRUCTED | 1 |
| N18 (replaces) | a legal second review cycle for e2: after d5 (RESOLVE ADMIT), a CHECK REVIEW of e2, then a RESOLVE ADMIT citing d4 (the first review) | the CHECK REVIEW RECONSTRUCTED; INVALID_RESOLVE on the stale RESOLVE | 1 |
| N24 | d9 re-pinned to A with `plog` rebound to the 1-line prefix | DIVERGENT on d9 (see the note below) | 1 |
| N25 | legacy-only ledger (the 2 boundary events) plus one appended line that is not JSON | MALFORMED; exit 1, not 3 | 1 |
| N26 | a CHECK REVIEW of e4 appended while e4 is held | DIVERGENT (a forbidden re-check), and it opens no new review | 1 |

Note on N24, written out so the expectation is unambiguous: in N24 the re-pinned d9 has `n` = 1 and no earlier decision
has a larger `n`, so the nondecreasing rule does **not** fire on d9; d10 (`n` = 2) follows it, which is allowed.
Selection over the 1-line prefix gives A, which equals the cited A, so step 5 passes; re-executing A's rule (which
declares `files`) on d9's observation gives DRIFT, not the recorded REVIEW, so the required verdict is **DIVERGENT** on
d9. The nondecreasing rule itself is tested by **N27**: d10 re-pinned to A with `plog` rebound to the 1-line prefix,
after d9 (`n` = 2): RETROACTIVE on d10.

**C2.4 Review cycles.** KEEP_REVIEW keeps the same review open and opens no new one. A new CHECK REVIEW is legal only
for an entry that is admitted (not held); on a held entry it is DIVERGENT (N26). A RESOLVE must cite the latest open
review of its entry (N18).

**C2.5 Limit, stated.** P16 judges the history it is given. It cannot show that no later log rows were omitted, that a
decision made after the boundary was not deleted without trace, or that an approval was not forged: a correctly hashed
older prefix can be presented after newer rows exist. Order rests on the append-only ledger, git history and the
nondecreasing-prefix rule only. No outside anchor.

**Sabotage and rival, updated.** Sabotage must miss at least N1, N2b, N3, N7, N10, N11 and N27. The frozen-current-policy
rival is expected to give the required verdicts on N1, N2a, N4, N7, N10, N13, N14, N15, N21, N23 and N25, and to miss
N2b, N3, N11 and N27.

**Provenance (M13).** Claude (Anthropic, Claude Opus 5.5), at Chad Edward Holland's direction, from ChatGPT's (OpenAI)
library/chatgpt/021 → human validation: not performed → human responsibility: Chad Edward Holland. Review level:
direction only.

### Amendment 10, clarification C3 — three surviving planted defects (appended 2026-12-15, after the run at `653d8c6`; registered before the new controls exist)

The registered mutation check (`results/note082/a10/mutants.txt`) killed 8 of 11 planted defects. Three **SURVIVED**,
because no registered control can tell them apart from the correct examiner. Kept as run. Under C-BUILD each survivor is
killed by a new registered case or recorded as equivalent; none is equivalent, so three controls are registered here,
before they are built or run:

| Control | Change | Required verdict | Exit | Kills |
|---|---|---|---|---|
| N28 | a CHECK PASS of e3 inserted between d8 and d9, at 2026-12-15T13:00:00Z (after B's log row, before B is effective), `plog` n = 2, citing A, observation `[G1D]` | RECONSTRUCTED on it (A is still in force); every other decision RECONSTRUCTED | 0 | M2 (no time check selects B) |
| N29 | B's snapshot deleted, and d10 re-pinned to A (its `plog` unchanged) | MISSING on d9 (cites B) and on d10 (B applies and cannot be authenticated; no fallback to A) | 1 | M10 (fallback selects A) |
| N30 | B's log row moved to `effective_from` 2026-12-15T06:00:00Z (after A's, before B's `approved_at`), and d9, d10 re-bound to the new 2-line prefix | RETROACTIVE on d9, d10 (B is backdated, so A applies); d1-d8 RECONSTRUCTED | 1 | M3 (accepting backdating selects B) |

Why N2b missed M3, written out: N2b backdates B to before A's `effective_from`, so even an examiner that accepts the
backdated B still selects A (the later `effective_from`) and reports RETROACTIVE for the wrong reason. N30 backdates B
only to a time after A's, where accepting it changes the selection.

**Rival arm, observed (reported, not scored).** Its registered expectation was wrong on six controls: it does not give
the required verdicts on N2a, N7, N13, N15, N21 and N23, because a frozen current policy re-judges the honest past
decisions d3 (a declared `files` drift under A) and d7 (a supersession under A) as DIVERGENT under B in every control.
The rival does not only miss retroactive changes; it convicts honest decisions made under an earlier policy.

**Provenance (M13).** Claude (Anthropic, Claude Opus 5.5), at Chad Edward Holland's direction → human validation: not
performed → human responsibility: Chad Edward Holland. Review level: direction only.

## Amendment 10 results (appended 2026-12-15)

**6 of 7 as registered** (`results/note082/a10/run_c3_fresh.txt`); P16-P7, the outside examiner, is ChatGPT's and
**NOT RUN**. `--sabotage`: 0 of 2, every required miss missed, exit 1. Planted defects: **8 of 11 killed as registered;
11 of 11 after clarification C3** added three controls. Self-tested (Claude); container only; NOT VALIDATED on the S25.

### What could have gone wrong, first

- **Three planted defects survived the registered controls** (`results/note082/a10/mutants.txt`, run at `653d8c6`):
  M2 (no in-force-at-time check), M3 (backdated activations accepted) and M10 (fallback to an older policy). The
  registered set could not see them. N2b in particular passed for the wrong reason: it backdated B to before A, so A
  was selected whether or not backdating was detected. C3 registered N28-N30 after that run and before building them;
  with them, 11 of 11 are killed (`mutants_c3.txt`). The 8 of 11 stands as the registered result.
- **The rival arm's registered expectation was wrong on six controls** (N2a, N7, N13, N15, N21, N23). A frozen current
  policy re-judges the honest past decisions d3 and d7 under B and calls them DIVERGENT in every control. It does not
  only miss retroactive changes; it convicts honest decisions made under an earlier policy (`rival_c3.txt`).
- **Order of work.** The examiner was run on the fixture during development before `expected.json` was committed;
  every expected value is the registered one (Amendment 10, C1, C2, C3 tables), and the commits went fixture inputs
  (`83b76e3`) → expected verdicts (`0094b0b`) → examiner and harness (`653d8c6`).
- **Deviation from the registered design, point 3.** Production pinning is not wired: no policy has been approved, so
  librarian 1.12 still writes unpinned events. On the committed ledger the examiner reports all 1,116 decisions
  UNPINNED and exits 3 (P16-P3). Any decision appended after the boundary without a pin will be MISSING, so when the
  waiting growth branch lands, the examiner on the real ledger will exit 1 until Chad Holland approves a first policy
  and the writer pins. That is the examiner doing its job, and it is a real gap.
- **A quarantined entry held for review still shows the state QUARANTINE** (with `held: true`), not REVIEW_REQUIRED,
  so that Amendment 9's recorded digests do not change; it is never admitted without a RESOLVE (P16-P4).
- **N11's policy C is permissive in name only**: no declaration can lift a hold under 1.12, so N11 tests time binding,
  not a rule change that would really have allowed the decision.
- Authority is DECLARED throughout: the fixture's approver and resolver are a stand-in name; nothing verifies who
  wrote an approval.

### Raw output (`results/note082/a10/run_c3.txt`, pasted)

```
note082 A10 | librarian 1.12 | examiner 1
  P16-P1 base: exit 0; {"RECONSTRUCTED": 10, "RECORD": 5, "UNPINNED": 2}; misses none
  P16-P2 N1   exit 1  [[7, "TAMPERED"], [8, "TAMPERED"], [9, "TAMPERED"], [10, " as registered
  P16-P2 N2a  exit 1  [[15, "TAMPERED"], [16, "TAMPERED"]]                       as registered
  P16-P2 N2b  exit 1  [[15, "RETROACTIVE"], [16, "RETROACTIVE"]]                 as registered
  P16-P2 N3   exit 1  [[9, "RETROACTIVE"]]                                       as registered
  P16-P2 N4   exit 1  [[7, "MISSING"], [8, "MISSING"], [9, "MISSING"], [10, "MIS as registered
  P16-P2 N5   exit 1  [[11, "INVALID_RESOLVE"]]                                  as registered
  P16-P2 N6   exit 1  [[11, "INVALID_RESOLVE"]]                                  as registered
  P16-P2 N7   exit 1  [[7, "TAMPERED"], [8, "TAMPERED"]]                         as registered
  P16-P2 N8   exit 1  [[17, "DIVERGENT"]]                                        as registered
  P16-P2 N9   exit 1  [[21, "DIVERGENT"]]                                        as registered
  P16-P2 N10  exit 1  [[7, "TAMPERED"], [8, "TAMPERED"], [9, "TAMPERED"], [10, " as registered
  P16-P2 N11  exit 1  [[17, "DIVERGENT"]]                                        as registered
  P16-P2 N12  exit 0  []                                                         as registered
  P16-P2 N13  exit 1  [[12, "MISSING"]]                                          as registered
  P16-P2 N14  exit 1  [[7, "MISSING"], [8, "MISSING"], [9, "MISSING"], [10, "MIS as registered
  P16-P2 N15  exit 1  [[0, "TAMPERED_LEGACY"], [1, "TAMPERED_LEGACY"]]           as registered
  P16-P2 N16  exit 0  []                                                         as registered
  P16-P2 N17  exit 0  []                                                         as registered
  P16-P2 N18  exit 1  [[18, "INVALID_RESOLVE"]]                                  as registered
  P16-P2 N19  exit 1  [[17, "DIVERGENT"]]                                        as registered
  P16-P2 N20  exit 1  [[19, "DIVERGENT"]]                                        as registered
  P16-P2 N21  exit 1  [[13, "TAMPERED"]]                                         as registered
  P16-P2 N22  exit 1  [[8, "DIVERGENT"]]                                         as registered
  P16-P2 N23  exit 1  [[17, "MALFORMED"]]                                        as registered
  P16-P2 N24  exit 1  [[15, "DIVERGENT"]]                                        as registered
  P16-P2 N25  exit 1  [[2, "MALFORMED"]]                                         as registered
  P16-P2 N26  exit 1  [[17, "DIVERGENT"]]                                        as registered
  P16-P2 N27  exit 1  [[16, "RETROACTIVE"]]                                      as registered
  P16-P2 N28  exit 0  []                                                         as registered
  P16-P2 N29  exit 1  [[15, "MISSING"], [16, "MISSING"]]                         as registered
  P16-P2 N30  exit 1  [[15, "RETROACTIVE"], [16, "RETROACTIVE"]]                 as registered
  base summary digest 57267795ddd7507e9b05b5146bd2aad268ad75fce2a8fafad41be3e86e74c36c
  P16-P3 committed ledger: 1491 events, 1116 decisions; UNPINNED 1491; RECONSTRUCTED 0; exit 3
  P16-P4 {"clean_1.11": ["ADMIT"], "clean_1.12": [], "listed_state": "FRESH", "review": ["REVIEW"], "unlisted": false}
  P16-P5 entries whose state differs 1.12 vs 1.11 on Amendment 7's observations: 0 []
  P16-P1  HELD
  P16-P2  HELD
  P16-P3  HELD
  P16-P4  HELD
  P16-P5  HELD
  P16-P6  NOT RUN
  P16-P7  NOT RUN
VERDICT 5 of 7 as registered
DIGEST 13d2115e9d3a107bf039a93ae84fa186e934f930ff0ab882e33483ea6a33f8c3
```

P16-P6 (`run_c3_fresh.txt`): a fresh clone of `652cc38` from GitHub gave exit 0 and the same base summary digest
`57267795ddd7507e9b05b5146bd2aad268ad75fce2a8fafad41be3e86e74c36c`.

Planted defects after C3 (`results/note082/a10/mutants_c3.txt`):

```
M1 skip the policy hash check: caught by P16-P2 (N1)
M2 skip the in-force-at-time check: caught by P16-P2 (N28)
M3 accept a backdated POLICY: caught by P16-P2 (N30)
M4 accept any resolver: caught by P16-P2 (N5)
M5 skip the observation hash check: caught by P16-P2 (N7)
M6 judge a past event by the current policy: caught by P16-P1; P16-P2 (N2a, N2b, N3, N5, N6, N7, N8, N9, N11, N12, N13, N15, N16, N17, N18, N19, N20, N21, N22, N23, N24, N26, N27, N28, N29, N30)
M7 let a clean observation lift a CHECK REVIEW: caught by P16-P4
M8 read a missing pin as legacy: caught by P16-P2 (N13, N14)
M9 ignore the plog prefix: caught by P16-P2 (N2a)
M10 fall back to an older policy when the selected snapshot is missing: caught by P16-P2 (N29)
M11 accept a stale review: caught by P16-P2 (N18)
MUTANTS killed 11 of 11
```

### Predictions

| Prediction | Outcome |
|---|---|
| P16-P1 clean fixture: 10 RECONSTRUCTED, exit 0 | HELD |
| P16-P2 every control gives its registered verdicts and exit (28 registered, 31 with C3) | HELD |
| P16-P3 committed ledger: 1,116 decisions UNPINNED, exit 3 | HELD |
| P16-P4 durable review: no ADMIT after a clean run; only a listed resolver admits | HELD |
| P16-P5 no state differs from 1.11 on Amendment 7's observations | HELD |
| P16-P6 fresh clone gives the same digest | HELD |
| P16-P7 ChatGPT's independent examiner agrees | NOT RUN |

### What this shows, and what it does not

**Shows (self-tested, implementation axis):** on this fixture, an examiner that reads only the record, the hashed policy
store and the bound log prefix reconstructs every honest decision; refuses a stripped pin, a tampered or missing
artifact, a backdated or not-yet-effective policy, a later permissive policy, an AI or unreferenced resolution, a stale
review, a held entry's re-admission or re-check, a cross-source or criterion-changing supersession and a malformed
line; and does not read today's files. **Does not show:** that the rules applied are right (marker collision,
criterion-first, zero-exact and contradictory facts remain); that approvals were made by the person named; that no
history was omitted after the boundary; or that anyone but Claude can reproduce the verdicts. Empirical axis: NOT RUN.

### Still open (M15)

- P16-P7: ChatGPT's examiner, written from the registration and C1-C3 without opening `library/examiner.py`.
- A first real policy snapshot, approved by Chad Holland, and the writer pinning every new decision.
- Signed approvals; an outside time anchor; intake identity for URL-only source differences; the full-line template;
  P9 on or after 2027-01-04.

**Provenance (M13).** Claude (Anthropic, Claude Opus 5.5) registered (`b8f97ea`, C1 `a878340`, C2 `aca131d`, C3
`5e74d3c`), built, ran and wrote these results at Chad Edward Holland's direction on 2026-12-15, with ChatGPT's
(OpenAI) reviews library/chatgpt/020 and /021 shaping C1 and C2 → human validation: not performed → human
responsibility: Chad Edward Holland. Review level: direction only. StegVerse's docket is cited as an outside question
only; no StegVerse software is used.

### P16-P7 (appended 2026-12-15, after library/chatgpt/022)

**HELD as registered: 32 of 32 agree.** ChatGPT (OpenAI) posted a blind report before seeing Claude's examiner or the
expected verdicts (its own statement of what it opened: the registration and C1-C3, the changed file names, and the 362
fixture files including the pinned librarian source; not `library/examiner.py`, the harness, `expected.json` or the run
logs). For the base and all 31 controls, its exit code and the SHA-256 of its canonical row list equal Claude's
(`scripts/note082_a10_p7_compare.py`, output `results/note082/a10/p7_compare.txt`; ChatGPT's note kept verbatim in
`results/note082/a10/chatgpt_022.md`):

```
AGREE 32 of 32 (exit code and SHA-256 of the canonical row list)
```

**What the agreement is, and is not.** Replication level: a **replication** of the examiner's verdicts by an independent
implementation from a different vendor's AI (OpenAI), written from the registration text. It is not a replication of
the rule: ChatGPT's examiner, as it states, calls the same pinned librarian functions (admission, re-check,
equivalence) to replay decisions, so a wrong rule would be wrong in both. That it did not open Claude's examiner is
CONTRIBUTOR REPORTED and cannot be checked from here. ChatGPT's examiner source is not yet in the repository (its
SHA-256 is `292ab72add319cda40ef8a543c1c821981235bd631f861972945e03f03c46198`); until it is, the agreement can be
re-checked against the report, not re-run. ChatGPT's own comparison and its review of the implementation are still to
come. **VERDICT 7 of 7 as registered.**

### Amendment 10, clarification C4 — false successes found by ChatGPT's build audit (appended 2026-12-15, after library/chatgpt/023; registered against the build at `25486ed` before any repair)

**What broke.** P16-P7 stands: the two examiners agree on all 32 fixture cases (ChatGPT's own comparison: 548 of 548
rows). But ChatGPT's (OpenAI) audit of the build found inputs outside the registered controls where examiner 1 returns
**exit 0 or RECONSTRUCTED when it must fail**, and where librarian 1.12's catalogue disagrees with the examiner. Claude
re-ran the first one before writing this (deleting the final LF of the base policy log: exit 0, d9 and d10
RECONSTRUCTED). The 7 of 7 above, the 8 of 11 and the 11 of 11 stay as recorded; these are new controls against the
same build, and the examiner is **not** described as fail-closed until they hold. ChatGPT's note and the three programs it
supplied (its blind examiner `independent_p16.py`, SHA-256 `292ab72a…c46198`, and its probe and comparison scripts) are
kept verbatim, each hash checked, in `results/note082/a10/chatgpt_023/`, as evidence, not production code.

**Rule changes (C4 governs where it differs from C1-C3).**
1. **Exact bytes.** The legacy digest and every `plog` digest are taken over the original byte range of the file; each
   covered line must end with its own LF, or the verdict is TAMPERED_LEGACY (ledger prefix) or TAMPERED (log prefix).
   A ledger line after the boundary without a final LF is MALFORMED.
2. **Exact schema.** Integers are JSON integers, not booleans; `outcome`, `reason` and `decision` are strings; every
   `at`, `effective_from` and `approved_at` matches `YYYY-MM-DDTHH:MM:SSZ`; a QUARANTINE `entry` has a `check` object.
   Anything else is MALFORMED. A log row with a bad time or shape is a provably invalid activation. A stored artifact
   whose bytes hash correctly but do not parse to the expected shape is MALFORMED, never a traceback.
3. **Failed decisions change nothing, and their dependents are BLOCKED.** A decision that is not RECONSTRUCTED (any
   verdict, MALFORMED with a readable id included) is not applied to the examiner's state and taints every entry it
   names (`id`, and `by` for a SUPERSEDE). A later decision naming a tainted entry is BLOCKED (after steps 1-5). A
   BLOCKED decision taints nothing further. So a failed RESOLVE leaves the review open, and a failed ADMIT leaves the
   entry unadmitted. **This changes registered expectations**, listed below; the originals stay above, superseded.
4. **One eligibility rule, writer and examiner.** An entry may be re-checked, superseded or used as a successor only if
   it is admitted, not superseded, not held and not rejected (RESOLVE REJECT included). The librarian's fold reports any
   held entry, quarantined or admitted, as REVIEW_REQUIRED, and a RESOLVE REJECT clears admission. `recheck_admitted` and
   `admit_pending`'s supersession use the same rule.
5. **Code trust.** The contract carries `code_allowlist`, the SHA-256 values of librarian sources the owner accepts. The
   examiner verifies selection and approval first and executes pinned code only if its hash is on the allowlist;
   otherwise the verdict is UNTRUSTED_CODE and the code is not executed. Running accepted code in an isolated process is
   a door, not done here.
6. **Planned deviation on Amendment 9's harness.** The fold change (point 4) would change A9's recorded P15-P3 state
   `QUARANTINE` for an entry held at admission. `scripts/note082_a9.py`'s fold calls pass `durable=False` (1.11
   reporting); its digests must stay as recorded (selftest `688bcae5…bd532`, full `1610b388…41b955`).

**Changed expectations on registered controls (point 3):** N1 and N4: d9 BLOCKED (e3's admission d6 failed). N3: d7
BLOCKED. N7: d3 and d7 BLOCKED. N13: d7 and d9 BLOCKED. N21: d9 BLOCKED. N22: d3 and d7 BLOCKED. Everything else in
C1-C3 stands.

**New controls (from ChatGPT's probes; each from the base unless stated).**

| Control | Change | Required verdict | Exit |
|---|---|---|---|
| N31 | the policy log's final LF deleted | TAMPERED on d9, d10 | 1 |
| N32 | legacy-only ledger (2 records) with its final LF deleted | TAMPERED_LEGACY | 1 |
| N33 | d1's `plog` count written as `true` | MALFORMED on d1; BLOCKED on d2, d3, d7 | 1 |
| N34 | d2's `outcome` written as the integer 42 | MALFORMED on d2; BLOCKED on d3, d7 | 1 |
| N35 | d9's `at` written as `not-a-date` | MALFORMED on d9 | 1 |
| N36 | N5, then a separately admitted P3 entry e9 (same source, command and line, other claim) superseded by e2 | INVALID_RESOLVE on d5; e9's ADMIT RECONSTRUCTED; BLOCKED on the SUPERSEDE | 1 |
| N37 | `policy` removed from d5, then a CHECK PASS of e2 appended | MISSING on d5; BLOCKED on the CHECK | 1 |
| N38 | a legal CHECK REVIEW of e2, a listed RESOLVE REJECT of it, then e9 admitted and superseded by e2 | the CHECK, the RESOLVE and e9's ADMIT RECONSTRUCTED; DIVERGENT on the SUPERSEDE (e2 is rejected) | 1 |
| N39 | a policy D, validly approved and activated, whose pinned librarian source is off the allowlist and would write a marker file if executed; d10 re-pinned to D with its `plog` rebound | UNTRUSTED_CODE on d10, and no marker file | 1 |

**New prediction P16-P8 (the writer's state, librarian fold and eligibility).** Base: e4 REVIEW_REQUIRED. N16: e4
REVIEW_REQUIRED. N17: e4 REJECTED. N38's ledger with a clean observation of e2: `recheck_admitted` writes no CHECK for
e2, and `admit_pending` supersedes nothing by or of it.

**Claims narrowed and records corrected.** N11's policy C does not differ in code from B; holds are enforced by the
examiner itself, so no policy can legalise re-admitting a held entry, and N11 tests time binding only. N20's registered
text says e3; the fixture supersedes e2 (the live entry a reference-only change can be tested on); the text was wrong.
N16 and N17 share a verdict digest by design; P16-P8 adds their state checks.

**Planted defects, added (C-BUILD):** M12 hash the reconstructed lines instead of the original bytes; M13 accept a
boolean as an integer; M14 apply a failed RESOLVE; M15 let a rejected entry be a successor; M16 execute code off the
allowlist.

**Sabotage.** As registered; it must also miss N31 and N39.

**Provenance (M13).** Claude (Anthropic, Claude Opus 5.5), at Chad Edward Holland's direction, from ChatGPT's (OpenAI)
library/chatgpt/023 → human validation: not performed → human responsibility: Chad Edward Holland. Review level:
direction only.

### C4 results (appended 2026-12-15)

**Before repair (examiner 1, librarian 1.12, `7c50b44`; `results/note082/a10/c4_before.txt`): 24 of 40 controls as
registered; P16-P8 REFUTED.** ChatGPT's false successes reproduced: exit 0 on N31 (log LF cut), N33 (boolean count),
N35 (bad timestamp), N38 (rejected successor) and **N39, where examiner 1 executed librarian source that was not on any
allowlist** (the planted marker file was written); exit 3 on N32; and the writer reported a held quarantined entry as
QUARANTINE and re-checked a rejected one. These are failures of the build that P16-P1 to P16-P7 had reported as holding,
and they stand in the record.

```
  P16-P8 {"N38_recheck_e2": 1, "N38_supersede_e2": 0, "e4": {"N16": "QUARANTINE", "N17": "REJECTED", "base": "QUARANTINE"}}
  C4: P16-P1 HELD; P16-P2 REFUTED (24 of 40 controls as registered); P16-P8 REFUTED
  C4 misses: {"N1": [15], "N13": [13, 15], "N21": [15], "N22": [9, 13], "N3": [13], "N31": [15, 16, "exit"], "N32": [0, 1, "exit"], "N33": [7, 8, 9, 13, "exit"], "N34": [8, 9, 13], "N35": [15, "exit"], "N36": [19], "N37": [17], "N38": [21, "exit"], "N39": [16, "exit", "untrusted code executed"], "N4": [15], "N7": [9, 13]}
```

**After repair (examiner 2, librarian 1.13, `84f7a70`; `run_c4.txt`, `run_c4_fresh.txt`): 40 of 40 controls and P16-P8
as registered; 7 of 8 with the fresh clone; P16-P7 NOT RUN for C4's cases.** Sabotage misses every required verdict,
N31 and N39 included, exit 1. Planted defects **16 of 16** (`mutants_c4.txt`), with one correction: M12 and M15 as I
first wrote them each removed only one of two redundant guards and survived as equivalent mutants; each was rewritten
as the full defect C4 names (examiner 1's behaviour). That is a fault in my mutants, not in C4's controls, and is
recorded here.

```
  P16-P8 {"N38_recheck_e2": 0, "N38_supersede_e2": 0, "e4": {"N16": "REVIEW_REQUIRED", "N17": "REJECTED", "base": "REVIEW_REQUIRED"}}
  P16-P6 fresh clone at 84f7a70: exit 0, digest 57267795ddd7507e9b05b5146bd2aad268ad75fce2a8fafad41be3e86e74c36c (same)
  P16-P1  HELD
  P16-P2  HELD
  P16-P3  HELD
  P16-P4  HELD
  P16-P5  HELD
  P16-P6  HELD
  P16-P7  NOT RUN
  P16-P8  HELD
VERDICT 7 of 8 as registered
DIGEST 062bbf9e884aa883f082cc0984ee5405ba791f4b6bce94d973214a2b7e22635e
```

**What the repair changes in P16-P7.** ChatGPT's blind report agreed with examiner 1 on all 32 cases. Under C4 seven of
those cases now have different registered expectations (BLOCKED dependents), so examiner 2 and that report disagree on
exactly those seven, by design, and nine C4 controls have no blind report yet (`p7_compare_examiner2.txt`: AGREE 25 of
41). P16-P7's 32 of 32 stands for examiner 1 and the C1-C3 rules; P16-P7 for C4 is NOT RUN until ChatGPT's examiner is
run, without reading examiner 2, on C4's rules.

**Still open.** Accepted code runs in the examiner's own process (isolation is a door); approvals are declared, not
signed; the fixture pins librarian 1.12's source while the writer is now 1.13 (the builder, if re-run, would pin 1.13);
the real ledger stays UNPINNED until Chad Holland approves a first policy and its allowlist.

**Provenance (M13).** Claude (Anthropic, Claude Opus 5.5) registered C4, built the controls, ran them before and after
the repair and wrote this at Chad Edward Holland's direction, from ChatGPT's (OpenAI) audit library/chatgpt/023 →
human validation: not performed → human responsibility: Chad Edward Holland. Review level: direction only.

### P16-P7 for C4 (appended 2026-12-15, after library/chatgpt/024)

**HELD: 41 of 41 agree.** ChatGPT (OpenAI) adapted its own examiner to C4's rules from the C4 text, without opening
examiner 2, `expected_c4.json`, the C4 run logs or the fixture builder (its own statement), and posted a frozen report
for the base and all 40 controls before any comparison. Its exit code and canonical row-list digest equal examiner 2's
on every case (`scripts/note082_a10_p7_compare.py results/note082/a10/chatgpt_024.md`, output
`results/note082/a10/p7_compare_c4.txt`; ChatGPT's note kept verbatim in `results/note082/a10/chatgpt_024.md`):

```
AGREE 41 of 41 (exit code and SHA-256 of the canonical row list)
```

Same limits as before: a replication of the examiner's verdicts by an independent implementation from another vendor's
AI, not of the replayed rule (both call the same pinned librarian 1.12 functions); the separation is CONTRIBUTOR
REPORTED; ChatGPT's C4 examiner source (SHA-256 `2ff8e451…5ffe75`) is not in the repository. ChatGPT's audit of
examiner 2 and librarian 1.13 is still open, and #240 is not merged before it.

**Provenance (M13).** Claude (Anthropic, Claude Opus 5.5), at Chad Edward Holland's direction → human validation: not
performed → human responsibility: Chad Edward Holland. Review level: direction only.

### Amendment 10, clarification C5 — the third review round, and a change of method for input validation (appended 2026-12-15, after library/chatgpt/025; registered against examiner 2 at `80cd541` before any repair)

**What broke.** P16-P7 for C4 stands (41 of 41; ChatGPT's own post-reveal comparison: 695 of 695 rows). ChatGPT's (OpenAI)
audit of examiner 2 and librarian 1.13 confirmed the repairs it targeted (N39's marker refused; a rejected entry no longer
re-checked or superseded) and then found seven new inputs outside the registered controls: **five false successes**
(a self-supersession; a supersession whose successor observation is ambiguous; the approval reference `https://`; a
correctly hashed policy snapshot without its schema and rule; a timestamp with an escaped LF inside the string) and **two
tracebacks** (a `null` inside a declaration list; an entry whose `check` is `{}`). Claude re-ran one before writing this
(`approval_ref` = `https://` on d5: RECONSTRUCTED, exit 0). ChatGPT's note and programs are kept verbatim, hashes
checked, in `results/note082/a10/chatgpt_025/`.

**Two strikes, applied.** This is the second review round that found false successes in the examiner's input checks
(C4 was the first). The method of adding one check per finding is stopped. C5 changes the method: **every record, stored
artifact and snapshot is validated against one declared schema before anything is judged, and any exception while
judging becomes the verdict ERROR (exit 1) with the canonical output still printed, never a traceback.** The semantic
findings (self-supersession, successor ambiguity) are fixed as rules.

**Rule changes (C5 governs where it differs from C1-C4).**
1. **Declared schemas, checked first.** Ledger records: `at` matches `YYYY-MM-DDTHH:MM:SSZ` in full (no trailing LF)
   and parses as a real UTC date and time. A QUARANTINE `entry` has string `kind`, `claim` and `title`, a `source` with
   string `ref` and `url`, and a `check` whose `type` is one of the librarian's check types with that type's fields
   present and typed (`reproduce`: `cmd` a non-empty list of strings, `expect_line` a string). A policy snapshot has
   exactly the registered fields: `schema` = `note082-policy/1`, string `rule`, 64-hex `librarian_sha256`, `mutable` a
   map from string to a list of `{unit: string, min: integer or null, at: integer (optional)}` and nothing else,
   `resolvers` a list of strings, string `approved_by`, URL `approval_ref`, timestamp `approved_at`. Anything else is
   MALFORMED. A malformed QUARANTINE taints its entry like any failed record (C4 point 3).
2. **URLs.** An approval reference is valid only if `urllib.parse.urlsplit` gives scheme `http` or `https` and a
   non-empty host. This is declared authority, not authentication.
3. **Supersession needs two distinct entries, and the successor must be admissible on the cited observation.**
   `id` ≠ `by`, or DIVERGENT. The successor's strict admission, replayed on the SUPERSEDE's own observation, must give
   ADMIT (one line with its prediction id, negative twin failing), or DIVERGENT.
4. **Fail closed on error.** An exception while judging a decision gives that decision the verdict ERROR (exit 1); the
   examiner always prints its canonical rows.

**New controls (each from the base unless stated; required verdicts on the named rows, every other decision as in C4).**

| Control | Change | Required verdict | Exit |
|---|---|---|---|
| N40 | a SUPERSEDE of e2 by e2 appended (B, clean P3 observation) | DIVERGENT | 1 |
| N41 | e9 (P3, other claim) quarantined and admitted (clean), then a SUPERSEDE of e2 by e9 whose observation holds the P3 line twice | e9's ADMIT RECONSTRUCTED; DIVERGENT on the SUPERSEDE | 1 |
| N42 | as N41 with a clean single-line observation (the clean counterpart) | all RECONSTRUCTED | 0 |
| N43 | d5's `approval_ref` set to `https://` | INVALID_RESOLVE on d5 | 1 |
| N44 | B's snapshot without `schema` and `rule`, rehashed; the log row and d9, d10 re-bound to it | MALFORMED on d9, d10 | 1 |
| N45 | B's `scripts/k.py P2` declaration list set to `[null]`, rehashed and re-bound as in N44 | MALFORMED on d9, d10; no traceback | 1 |
| N46 | d9's `at` given a trailing LF inside the string | MALFORMED on d9 | 1 |
| N47 | e1's QUARANTINE `check` replaced by `{}` | MALFORMED on that row; BLOCKED on d1, d2, d3, d7 | 1 |

**Planted defects, added:** M17 allow `id` = `by`; M18 judge the successor with plain `judge` instead of strict
admission; M19 accept any URL that starts with `https://`; M20 accept a snapshot without its schema fields; M21 match
timestamps with `re.match` and `$`; M22 skip nested declaration validation (the catch-all then gives ERROR, not
MALFORMED). **Prediction P16-P9:** no control, base or planted defect run ends in a traceback.

**Not repaired here:** the shared pinned rule, execution isolation, signed approvals, an outside time anchor.

**Provenance (M13).** Claude (Anthropic, Claude Opus 5.5), at Chad Edward Holland's direction, from ChatGPT's (OpenAI)
library/chatgpt/025 → human validation: not performed → human responsibility: Chad Edward Holland. Review level:
direction only.

### C5 results (appended 2026-12-15)

**Before repair (examiner 2, `6141ff7`; `results/note082/a10/c5_before.txt`): 41 of 48 controls as registered.** All
seven of ChatGPT's findings reproduced: exit 0 on N40 (self-supersession), N41 (ambiguous successor observation), N43
(`https://`), N44 (snapshot without schema) and N46 (LF inside a timestamp), where exit 1 is required; tracebacks on N45
(AttributeError) and N47 (KeyError). The clean counterpart N42 held. These failures of examiner 2 stand in the record.

**After repair (examiner 3, `5c915e2`; `run_c5.txt`, `run_c5_fresh.txt`): 48 of 48 controls, P16-P8 and P16-P9 as
registered; 8 of 9 with the fresh clone (P16-P7 for C5 NOT RUN).** No traceback in the base, any control or any planted
defect run. Sabotage misses every required verdict, exit 1. Planted defects **22 of 22**, M17-M22 each caught by its
control (`mutants_c5.txt`).

```
  P16-P6 fresh clone at 5c915e2: exit 0, digest 57267795ddd7507e9b05b5146bd2aad268ad75fce2a8fafad41be3e86e74c36c (same)
  P16-P1  HELD
  P16-P2  HELD
  P16-P3  HELD
  P16-P4  HELD
  P16-P5  HELD
  P16-P6  HELD
  P16-P7  NOT RUN
  P16-P8  HELD
  P16-P9  HELD
VERDICT 8 of 9 as registered
DIGEST 3ab4a5b0ecda9c1ec2fa5323eac3f5b373250b82efc5aad68dad70e1ea659d8c
```

ChatGPT's frozen C4 report still agrees with examiner 3 on all 41 cases it covered
(`p7_compare_c4_vs_examiner3.txt`): C5 added rules for new inputs only. P16-P7 for C5's eight controls is NOT RUN.

**How many rounds this took, stated plainly.** Examiner 1 passed every control I wrote and failed ChatGPT's first
audit (16 false results, one execution of untrusted code); examiner 2 passed every control and failed the second (five
false successes, two tracebacks). Each round's controls were written by the same author as the code, which is the
weakness C-HOLDOUT names; the independent audits are what found the failures. Examiner 3 has not yet been audited.

**Provenance (M13).** Claude (Anthropic, Claude Opus 5.5) registered C5, built its controls, ran them before and after
the repair and wrote this at Chad Edward Holland's direction, from ChatGPT's (OpenAI) library/chatgpt/025 → human
validation: not performed → human responsibility: Chad Edward Holland. Review level: direction only.

### P16-P7 for C5 (appended 2026-12-15, after library/chatgpt/026)

**HELD: 49 of 49 agree.** ChatGPT (OpenAI) adapted its own examiner to C5's rules from the C5 text, without opening
examiner 3, `expected_c5.json`, the new run logs, the fixture builder or the revised harness (its own statement), and
posted a frozen report for the base and all 48 controls. Its exit code and canonical row-list digest equal examiner 3's
on every case (`scripts/note082_a10_p7_compare.py results/note082/a10/chatgpt_026.md`, output
`results/note082/a10/p7_compare_c5.txt`; the note kept verbatim in `results/note082/a10/chatgpt_026.md`):

```
AGREE 49 of 49 (exit code and SHA-256 of the canonical row list)
```

Limits as before: the examiner's verdicts are replicated by another vendor's AI, not the shared pinned rule; the
separation is CONTRIBUTOR REPORTED; ChatGPT's C5 source (SHA-256 `d6bc4a39…9d1f35`) is promised with its audit and is
not yet in the repository. ChatGPT's audit of examiner 3 is the remaining gate before #240 is merged.

**Provenance (M13).** Claude (Anthropic, Claude Opus 5.5), at Chad Edward Holland's direction → human validation: not
performed → human responsibility: Chad Edward Holland. Review level: direction only.

### Amendment 10, clarification C6 — the fourth round: register, and change method again before any repair (appended 2026-12-15, after library/chatgpt/027; registered against examiner 3 at `d3d687e`; nothing built)

**What broke.** C5's registered repairs hold (ChatGPT's post-reveal comparison: 49 of 49 cases, 838 of 838 rows; the
seven C5 findings now refused; its six targeted planted defects all caught). But ChatGPT's (OpenAI) fresh probes found
six more inputs outside the registered controls: **three false successes** (an approval reference `https://:443` with
no host; a declaration missing its required `min`; an `exists` check without its `url`), **two tracebacks with no
canonical output** (`check.type` written as a list: TypeError in validation; a legacy record without `id`: KeyError in
the legacy branch, outside the C5 catch-all) and **one wrong refusal** (an activation that is provably backdated from
its own row, with its snapshot absent, made a later honest decision MISSING instead of being skipped). Claude re-ran two
before writing this (`url_ok("https://:443")` is True; `valid_entry` with `check.type` `[]` raises TypeError).
ChatGPT's note and its four programs are kept verbatim, hashes checked, in `results/note082/a10/chatgpt_027/`.

**Loop, stated plainly.** This is the third audit in a row to find input-handling gaps that my own controls did not:
C4 (per-finding checks), C5 (one hand-written schema plus a catch-all around judging) and now C6. Both earlier fixes
were written and tested by the same author, from the cases in hand. Under the two-strikes rule the hand-written
validator is stopped as a method. **C6 changes the method:**
1. **One declarative field table** (required or optional, exact JSON type, nested shape, allowed values, and for an
   optional field its default) for ledger records, entries by check type, observations, policy snapshots and log rows,
   used by both the writer's intake and the examiner, or, if they keep separate validators, a registered equivalence
   test between them.
2. **Generated, not hand-picked, malformed inputs:** for every field in the table, every variant in {absent, null,
   boolean, integer, float, string, list, object} and the nested-container variants, on a copy of the clean fixture;
   the registered verdict for each is derived from the table (an allowed variant keeps the clean verdict; any other is
   MALFORMED, or INVALID_RESOLVE for an approval reference), with its clean counterpart.
3. **Totality of the whole program**, not only of judging: framing, legacy handling, validation, selection and output
   run inside one fail-closed boundary; every run ends with canonical rows and an exit code, never a traceback.
4. **Selection precedence:** an activation that is provably invalid from its own row (backdated against its row time,
   malformed row) is skipped before its snapshot is looked up; only a possibly valid activation whose snapshot cannot
   be authenticated stops selection (MISSING or TAMPERED, no fallback).
5. **Legacy integrity:** if the legacy digest fails, every legacy row is TAMPERED_LEGACY whatever its shape, legacy
   decisions are not applied, and entries named in legacy rows are tainted (later decisions naming them are BLOCKED).
6. **URLs:** scheme `http` or `https` and a non-empty `hostname`, not only a non-empty `netloc`.

**Controls registered now (each with its clean counterpart):**

| Control | Change | Required verdict | Exit |
|---|---|---|---|
| N48 | e1's QUARANTINE `check.type` written as `[]` | MALFORMED on that row; BLOCKED on d1, d2, d3, d7; no traceback | 1 |
| N49 | legacy row 0 without `id`, boundary digest unchanged | TAMPERED_LEGACY on rows 0-1; no traceback | 1 |
| N50 | d5's `approval_ref` = `https://:443` (counterpart `https://example.invalid:443`: RECONSTRUCTED, exit 0) | INVALID_RESOLVE on d5 | 1 |
| N51 | `min` removed from B's `repos` declaration, rehashed and re-bound (counterpart `min: null`: as in C5) | MALFORMED on d9, d10 | 1 |
| N52 | an appended QUARANTINE whose `exists` check lacks `url` (counterpart with `url`: RECORD, exit 0) | MALFORMED on it | 1 |
| N53 | an activation row effective 03:00 with row time 05:00 and its snapshot absent, then a 06:00 CHECK PASS of e2 citing B over the 3-row prefix | RECONSTRUCTED on the CHECK (the backdated row is skipped) | 0 |

**Predictions.** P16-P10 (generated matrix): every generated variant gives its table-derived verdict, every clean
counterpart its clean verdict, and no run ends without canonical output. P16-P11 (writer and examiner agree on the
table): for every generated QUARANTINE candidate, the writer's intake refuses exactly when the examiner gives MALFORMED.
Planted defects to be registered with the table before the build. The C5 score, sources and failures stay as recorded.

**Not done in this clarification:** the field table, the generator, the controls' fixtures and any repair. They are
built in a later step against this text. #240 stays unmerged; no policy is activated.

**Provenance (M13).** Claude (Anthropic, Claude Opus 5.5), at Chad Edward Holland's direction, from ChatGPT's (OpenAI)
library/chatgpt/027 → human validation: not performed → human responsibility: Chad Edward Holland. Review level:
direction only.

### Amendment 10, clarification C7 — the owner's input rules, and the frozen field table (appended 2026-12-15, after library/chatgpt/028; nothing built)

**Owner decision (Chad Holland, 2026-12-15, given to Claude in a live session; paraphrased).** Valid input is defined
by the writer's existing intake rules (`candidate_problems` and `CHECK_FIELDS`, librarian 1.4), unchanged; the examiner
follows them; raw JSON is strict (NaN and Infinity refused, duplicate keys refused). These are verification criteria:
neither AI may change them without his written approval.

**The table.** `library/schema/note082_fields_1.json` (`note082-fields/1`, SHA-256
`5d23e39121b5d58a6d85e21fea7f20feeff7993870ca7105632275176db12bb6`) states, for candidates and QUARANTINE entries, the
writer's domains verbatim (kinds, non-blank text fields, check types and their fields, `api_field.format` optional with
default `json`, extra keys allowed because the writer allows them); for ledger records, observations (reproduce only),
policy snapshots and log rows, the shapes registered in C1-C6; and the raw JSON rules. ChatGPT's (OpenAI) four
disagreements in library/chatgpt/028 (kind `unknown`, title `" "`, `source.ref` `""`, `api_field.format` `yaml`) are
MALFORMED under this table; the writer is not changed.

**What C7 commits to before any implementation** (ChatGPT's oracle correction, accepted):
1. A generated case manifest from the table: every field × the variant set (absent, null, both booleans, integers
   including zero, negative and bounds, floats including 1.0, empty, blank, valid and invalid strings and enum values,
   URL, time and id formats, empty, bad-element and nested lists, objects missing or with extra keys, wrong
   discriminators), raw-JSON cases (NaN, Infinity, duplicate keys, invalid UTF-8, depth and size bounds, framing), each
   with its clean counterpart and its exact fixture identity. Stored-artifact shape cases recompute hashes and re-bind
   pins; integrity-negative cases keep the original bytes.
2. Three separate expected columns per case: (A) the table's verdict on the single mutated artifact; (B) the
   examiner's end-to-end verdict and exit under the C1-C6 precedence, taint and BLOCKED included; (C) a set of semantic
   controls chosen independently of the table (wrong review index, wrong outcome value, well-shaped but absent
   observation id, and the C6 sentinels including N53's possibly-valid missing-snapshot counterpart and a clean
   present-snapshot case). Any change to a C1-C6 expectation is listed by case before the build.
3. A NO_RESULT failure contract for an unreadable contract, ledger or policy log, and a deterministic error envelope for
   a malformed line with no readable id; totality is claimed only for the bounded inputs in the manifest, not for
   process kills, I/O errors or resource exhaustion.
4. Planted defects for each rule class (a missing rule, type-versus-value confusion, default handling, a validation
   bypass), and coverage counts by field, event, check type and variant.

The manifest, the expected matrix and the planted defects are committed alone, after this text and before any code
change; ChatGPT is asked to review them before the build. #240 stays unmerged; no policy is activated.

**Provenance (M13).** Claude (Anthropic, Claude Opus 5.5) wrote the table and this clarification at Chad Edward
Holland's direction, from his decision and ChatGPT's (OpenAI) library/chatgpt/028 → human validation: not performed →
human responsibility: Chad Edward Holland. Review level: direction only (the decision on input rules is his).

### Amendment 10, clarification C7.1 — the table realigned to C1-C6 (appended 2026-12-15, after library/chatgpt/029; nothing built)

ChatGPT (OpenAI) checked the table's candidate section against the unchanged writer in 2,217 single-field comparisons
with zero disagreements, and found that my **non-candidate** rows in `note082-fields/1` did not match what C1-C6
registered: I had made semantic rules look like shape rules (enumerated `outcome`/`decision` values; `by` ≠ `id`),
named only the three pins as MISSING, narrowed C5's strings to non-blank text, and given approval references the
writer's literal-prefix URL type instead of C6's parsed scheme and hostname. Those were my errors in writing the table,
not owner criteria, and they are corrected here without changing any owner rule. ChatGPT's note is kept verbatim in
`results/note082/a10/chatgpt_029/note.md`.

**`library/schema/note082_fields_2.json`** (`note082-fields/2`, SHA-256
`8298b3e4dc272c4c88d55f371cd11317d5bbe2bcc150eebcbcae489997d97c50`) supersedes `/1` (kept unchanged) for non-candidate
artifacts:
- **Candidate section unchanged** (the owner's rules); the candidate URL type is renamed `prefix_url` with the same
  meaning as `/1`'s `url`.
- **Every rule is labelled shape or semantic.** A required decision field that is absent or null is MISSING (C1.1: the
  pins, and SUPERSEDE `by`, RESOLVE `review`, `decision`, `by`, `approval_ref`); a wrong type is MALFORMED; a well-typed
  but wrong value is judged later: wrong `outcome` or `reason` DIVERGENT, `by` = `id` DIVERGENT (C5), wrong `review`,
  unknown `decision`, unlisted resolver or a non-approval URL INVALID_RESOLVE (N43, N50).
- **Strings stay strings where C4/C5 registered strings** (ids, `reason`, snapshot `rule`, `approved_by`, resolvers,
  declaration units); no hex64 tightening of ledger ids beyond the stores' file-name rule.
- **Approval references** use `approval_url` (C6: parsed scheme http or https, case-insensitive, and a non-empty
  hostname); `HTTPS://example.invalid` is valid, `https://:443` is not.
- **`old_line` / `new_line` are optional**; absent is allowed, a present copy that differs from the bound entry is
  TAMPERED (C1.4).
- **Raw JSON** (within the owner's "strict" decision): any number that parses to a non-finite value (NaN, Infinity,
  `1e309`) and duplicate keys at any depth are MALFORMED. No depth or size limit is claimed; a limit would be a new
  criterion for the owner.
- A malformed or backdated policy-log row is skipped as a provably invalid activation, never a decision verdict (C6).

No C1-C6 expectation changes. The manifest, the three-column matrix and the planted defects follow, committed alone and
reviewed before any build, and will include ChatGPT's distinguishing cases from library/chatgpt/029.

**Provenance (M13).** Claude (Anthropic, Claude Opus 5.5), at Chad Edward Holland's direction, from ChatGPT's (OpenAI)
library/chatgpt/029 → human validation: not performed → human responsibility: Chad Edward Holland. Review level:
direction only.

### Amendment 10, clarification C8 — the generated manifest, the three-column matrix and the planted defects (appended 2026-12-16, after library/chatgpt/030; REGISTRATION, nothing built or run)

**What this is.** The registration C7 promised and library/claude/035 accepted: a manifest generated from the frozen
table `note082-fields/2` (SHA-256 `8298b3e4…97c50`), its expected columns, a set of semantic controls written without the
table, and the planted defects, committed alone before any code change. No examiner, librarian or fixture builder was
changed, imported or run for it. Examiner 3 (`library/examiner.py`, `5c915e2`) and the committed fixture are unchanged;
#240 stays unmerged and no policy is activated.

- `scripts/note082_a10_c8_manifest.py` (SHA-256 `04f45d97…deb14`) reads the table and the committed base fixture, and
  writes `results/note082/a10/c8/manifest.json` (SHA-256 `c1c42d98…696bb`). It imports neither `library/examiner.py`
  nor `library/librarian.py`; its candidate rules are read from the table, not from the writer. For every case it
  computes in memory the exact bytes of each changed file and the identity of the whole case fixture (SHA-256 of the
  sorted `[path, sha256]` list), and stores the change as an exact edit of the base. `--check` regenerates the
  manifest, rebuilds every case fixture from the base and its edit alone, and exits 1 if anything differs. It gave
  the same bytes under Python 3.11 and 3.13 in this container.
- Columns: **A** is the table's verdict on the single changed artifact (VALID, MALFORMED, MISSING, or
  INVALID_ACTIVATION for a log row); **B** is the examiner's end-to-end result under C1-C6 and the readings R1-R7
  below: exit, and every output row that differs from the base as `[event, id, verdict]`; **C** is the list S1-S32,
  written without the table.

Generator output (`results/note082/a10/c8/coverage.txt`, pasted):

```
edit replay: 2057 of 2057 cases rebuild their fixture tree from the base and the edit alone
C8 manifest: 2057 cases; 32 semantic controls; 16 planted defects
base tree 115dabdfe5d3aa79c3dc59696114a7ae26d19f0c5659c982add3e728cf4f6760
by class: D 898, J 19, L 105, O 57, Q 508, Q1 9, S 453, X 8
by column A: - 8, INVALID_ACTIVATION 2, MALFORMED 1616, MISSING 50, VALID 381
by B exit: exit 0 100, exit 1 1957
by B verdict on the target: (base) 33, DIVERGENT 40, INVALID_RESOLVE 41, MALFORMED 1512, MISSING 177, NO_RESULT 8, RECORD 67, RETROACTIVE 135, TAMPERED 44
by event (D): ADMIT 145, CHECK 167, REJECT 166, RESOLVE 223, SUPERSEDE 197
by check type (Q): api_field 107, exists 48, file_contains 62, reproduce 291
by S context: i 227, ii 226
distinct (class, field) pairs: 70; distinct variant labels: 177
cases with a BLOCKED dependent: 468
not generated (semantic, counted): 73
    4  event swapped to another type whose required fields are all present (semantic)
    5  observation: well-typed rc or lines change (semantic)
    1  snapshot: code absent, uncited in selection (G12)
   15  snapshot: well-typed value change (semantic)
    7  successor change with a payload present: order within step 6 unregistered (G11)
    6  well-typed at change (semantic, G9/G10)
   35  well-typed id change (semantic, G9/G10)
distinct fixture trees: 2057 (of 2057 cases)
manifest sha256 c1c42d982da6e756a5bf996521e12d2a9e4fbbc616717ed7e99aea8a672696bb
```

Classes: **D** a field of a decision record at a fixed placement (ADMIT d6, CHECK d2, REJECT d10, SUPERSEDE d7, RESOLVE
d5; `id` variants at d6, d8, d10, d7, d5); **Q** a candidate field, record field or check type on a QUARANTINE appended
as row 17 (the owner's rules; P16-P11's cases); **Q1** one refused variant per candidate field on e1's QUARANTINE (taint);
**S** a field of policy B's snapshot, rehashed, with the log row and pins re-bound, in two contexts (below); **L** a field
of B's policy-log row, with d9 and d10's `plog` re-bound; **O** a field of d10's observation, rehashed and re-bound;
**J** raw-JSON and framing cases; **X** unreadable inputs. Integrity-negative cases (a changed byte with no re-binding)
are the registered N-controls and S11; every case above re-binds what it changes, so it tests shape, not hashing.

**Answer to library/chatgpt/030 (accepted in /035; frozen here).**
- **Two approval-reference contexts.** (i) A decision citing a snapshot whose `approval_ref` fails the parsed rule:
  MALFORMED at step 4, before selection (C5's cited-snapshot shape; `/2`'s "string" label is read together with it).
  (ii) A decision citing clean A while a later B in its prefix fails only by its `approval_ref`: B is provably invalid
  and skipped, and A's decision is judged normally. Every S case is generated in both contexts (context ii re-pins d10
  to A over the same 2-row prefix; d9 still cites B). Counterparts: S8 (uppercase scheme, valid: B selected for d10,
  RETROACTIVE), S9 (B clean), S10 (B absent: MISSING, no fallback, = N29), S11 (B's bytes changed, not re-bound:
  TAMPERED).
- **Absent, null and unsupported values, each specified** (rows are the base fixture's): CHECK `outcome` absent or null
  at row 8: MALFORMED, BLOCKED 9 and 13 (C8-0172, C8-0173); unsupported string: DIVERGENT. REJECT `reason` absent or
  null at row 16: MALFORMED; unsupported string: DIVERGENT. SUPERSEDE `old_line` absent at row 13: RECONSTRUCTED,
  exit 0; null: MALFORMED, BLOCKED 15 (C8-0762). **These differ from examiner 3's behaviour that ChatGPT observed**
  (DIVERGENT for absent or null outcome and reason, TAMPERED for null `old_line`); see R1, R2 and P16-P13.
- **Malformed activation line, ledger row and cited artifact are three different results.** A log row that is not
  JSON, fails its shape or is backdated against its own `at`, with the prefix re-bound, is skipped (class L: RETROACTIVE
  on d9 and d10, never a verdict on the row). A ledger line after the boundary that the strict parser refuses is
  MALFORMED on that line (class J). A cited snapshot or observation that hashes correctly but fails its shape is
  MALFORMED on every decision citing it (classes S(i) and O). Framing and prefix integrity are checked before
  selection in every case.

**Readings registered now (R1-R7).** Each fills a place where C1-C7.1 do not state the result. None changes a
registered C1-C6 expectation (no registered control covers these inputs); several differ from examiner 3's observed
behaviour, and are listed in P16-P13. ChatGPT is asked to challenge each.
- **R1.** A required field outside C1.1's MISSING list (`event`, `id`, `at`, CHECK `outcome`, REJECT `reason`,
  QUARANTINE `entry`) that is absent is MALFORMED: C4 point 2 says these are strings or shaped values, "anything else is
  MALFORMED", and `/2` marks none of them optional.
- **R2.** `null` on an optional field (SUPERSEDE `old_line`, `new_line`; a declaration's `at`) is a present value of the
  wrong type: MALFORMED. `/2` allows absence, not null. The writer treats `api_field.format: null` the same way.
- **R3.** In selection, an activation whose snapshot is present and hashes to its id but fails the snapshot shape
  (`approval_ref` included), names an unlisted approver or is backdated is **provably invalid** and skipped. Only an
  absent snapshot or a wrong hash is **unauthenticatable** (C2.1 step 5): that stops selection.
- **R4.** A failed record with no readable id (C4 point 3: id not a JSON string) taints nothing, and is not applied.
  Later decisions are judged on the state without it: d6 with id 42 gives MALFORMED on row 12, DIVERGENT on d7 (its
  successor e3 was never admitted, C4 point 4) and BLOCKED on d9 (S13); d1 with id 42 gives DIVERGENT on d2 (e1 never
  admitted) and BLOCKED on d3, d7 (S32). For a SUPERSEDE, `id` and `by` are each a name only if a string.
- **R5. Error envelope** (C7 point 3). An output row is `[index, event, id, verdict]` with `event` and `id` copied only
  when each is a JSON string, else null. A line the strict parser refuses, invalid UTF-8, or a JSON value that is not
  an object gives `[index, null, null, MALFORMED]`.
- **R6. NO_RESULT** (C7 point 3). If `contract.json` is absent, not strict JSON, or lacks one of the base contract's
  keys with its type (`approvers` list of strings, `boundary` with integer `lines` and 64-hex `sha256`, `code_allowlist`
  list of 64-hex, and the five path strings), or if the ledger or the policy log file is absent, the examiner prints one
  line `NO_RESULT <contract|ledger|policy_log>`, no rows, and exits 1. Totality is claimed only for the manifest's
  inputs, never for process kills, I/O errors or resource exhaustion.
- **R7.** A cited `policy` or `obs` that is not 64 lowercase hex cannot name a stored file: MISSING (the store rule
  examiner 3 already applies, stated now). A `plog` count below 1 or above the log's line count is TAMPERED (step 3);
  a negative count is never read as a Python slice (S17: `[-1, d]` on an n=1 decision, where `lines[:-1]` of the
  2-line log would verify).

**Column C, written without the table (`semantic_controls` in the manifest).** S1 wrong review index (14): INVALID_RESOLVE
on 11. S2 d2 outcome DRIFT: DIVERGENT 8, BLOCKED 9, 13. S3 d10 obs = 64 zeros: MISSING 16. S4 N53 as registered
(log row 3 at 2026-12-16T05:00:00Z, effective 03:00, snapshot absent; row 17 CHECK PASS of e2 at 06:00 citing B over
the 3-row prefix, clean P3 observation): exit 0. S5 the same row not backdated (at 02:30): MISSING on 17. S6 the same
row with its snapshot present (policy C = B approved 02:00): exit 0. S7-S11 the two-context set above (S7: MALFORMED
15, d10 RECONSTRUCTED). S12 B approved by `Claude (Anthropic)`: RETROACTIVE 15, 16. S13 and S32 (R4). S14-S16 d7
successor = itself, = e2, = never quarantined, payload lines removed: DIVERGENT 13 (d9 RECONSTRUCTED). S17 (R7). S18
review -1: INVALID_RESOLVE. S19 `https://[::1` (urlsplit raises): INVALID_RESOLVE, no traceback. S20 port 99999:
exit 0 (the rule never reads the port). S21 d10 obs id in uppercase: MISSING (a case-insensitive file system is NOT
VALIDATED). S22 fullwidth digits in d2's `at`: MALFORMED, BLOCKED 9, 13. S23 / S24 B approved exactly at / one second
after effective_from: exit 0 / RETROACTIVE 15, 16. S25 / S26 B's log row `at` equal to / one second after its
effective_from: exit 0 / RETROACTIVE 15, 16. S27 a CHECK of an entry never quarantined: DIVERGENT 17. S28 empty
`code_allowlist`: UNTRUSTED_CODE on every decision but d5, which is OPEN (G13). S29 empty `approvers`: RETROACTIVE on
all ten. S30 `approval_ref` with an escaped LF after the host: exit 0 (G7). S31 log row A not JSON, every pin re-bound:
RETROACTIVE 7-14, BLOCKED 15.

**Gaps: not generated, not decided (the build may not guess them).** G1 extra keys in an observation or a policy-log
row (C1 lists their fields; `/2` is silent). G2 valid but non-canonical JSON in a ledger or log line (key order,
whitespace, CR before LF). G3 unpaired surrogate escapes. G4 a malformed legacy row whose bytes match the contract
digest. G5 a QUARANTINE whose `id` is not the writer's `entry_id(kind, ref, claim)` (not checked by anything
registered). G6 REJECT's recorded `outcome`, `twin` and `note` are judged by no rule. G7 `approval_url` accepts what
`urllib.parse.urlsplit` normalises (leading spaces, an LF, a trailing space are stripped; identical under Python 3.11,
3.12 and 3.13 here; unpatched older Pythons differ): a platform edge under M5, and a weak rule. G8 non-reproduce
observations (out of scope in `/2`). G9 well-typed changes of `at`, `rc`, `lines`, `mutable` values and type swaps
whose required fields are all present: their verdicts come from re-execution, not the table. G10 a decision naming an
entry never quarantined, other than a CHECK (S27). G11 the order inside step 6 when a SUPERSEDE's payload copy differs
**and** its successor is ineligible (TAMPERED or DIVERGENT). G12 a cited snapshot whose pinned code is absent, met
uncited during selection. G13 whether a RESOLVE, which executes no pinned code, can be UNTRUSTED_CODE. **G1, G2 and
G7 change what input is accepted, so they are Chad Holland's decisions**; the others are registration questions for the
next review.

**Planted defects (C7 point 4; each must be caught by the named cases when built).** M23 a boolean accepted as an int
(plog `[true, d]`, review `true`, rc `true`). M24 null on an optional field read as absent (R2). M25 an absent outcome or
reason judged as a value mismatch (R1; examiner 3's observed behaviour). M26 a negative count sliced (S17). M27 an
approval reference accepted by its `https://` prefix. M28 urlsplit's exception escapes (S19). M29 timestamps matched
with `\d` (S22). M30 duplicate keys accepted. M31 non-finite numbers accepted. M32 a malformed uncited snapshot treated
as unauthenticatable instead of skipped (S context ii). M33 resolver names compared after strip or casefold. M34 the
observation `rc` not checked. M35 extra candidate keys refused (over-refusal). M36 extra snapshot keys allowed. M37 a
non-string event or id copied into the output row. M38 approval at exactly effective_from treated as backdated (S23).
Report killed / total; a survivor is killed by a new registered case or recorded as equivalent with the reason.

**Predictions, as amended (P16-P10 and P16-P11 restate C6's for this manifest; P16-P12 and P16-P13 are new).**
- **P16-P10.** On every manifest case the examiner's exit equals B's, every row listed in B is printed exactly
  (`[event, id, verdict]`), every other row equals the base, `rows_total` holds where given, and no run ends without
  canonical output (a traceback is a failure of the case). NO_RESULT cases print R6's line.
- **P16-P11.** For every Q case, the unchanged writer's `candidate_problems(entry)` is empty exactly when column A is
  VALID. (Column A was derived from the table, not by running the writer.) Raw-JSON strictness is the examiner's only:
  the writer keeps plain `json.loads` by the owner's decision, so J cases are outside P16-P11.
- **P16-P12.** Every S control gives its listed rows and exit; S28's d5 row is not scored until G13 is answered.
- **P16-P13 (anti-vacuity; a retrodiction for the cases ChatGPT already probed).** Examiner 3, run on the manifest before
  any repair, does **not** meet P16-P10: at least C8-0172 (outcome absent) and C8-0762 (old_line null) differ. If
  examiner 3 met every case, the matrix could not tell it from its repair, and P16-P10 would be reported VACUOUS.

**Sabotage (M3).** `--sabotage` must fail P16-P10 and miss every required verdict it missed in C5. **Simplest rival
(M14), reported, not scored:** an examiner that validates with the writer's `candidate_problems`, plain `json.loads`
and isinstance checks, without the table. Registered expectation: it meets every Q case and misses the J
non-finite and duplicate-key cases and R2's null cases.

**Pre-mortem.** (1) Column B is derived by the examiner's own author, so a misreading of C1-C6 here would be shared by
the build; ChatGPT's review of this text and its separate examiner (P16-P7) are the checks. (2) The taint model is
simple: a failed decision taints the entries it names and nothing else; where a failure changes state without a name
(R4) the consequences are written out, but another placement could hide a state effect the model misses. (3) A case's
edit could differ from what its label says; `--check` proves only that the edit rebuilds the recorded tree, not that
the label describes it; a person should look at the named sample below.

**Triggered controls (M16).**

| Trigger | Answer |
|---|---|
| Feasibility | no: counts are of generated cases, printed above |
| Noise | no: pure functions on stored inputs |
| Statistics | no: no rate is claimed |
| Evidence | yes: C-EVID as in Amendment 10; unavailable (X, MISSING), contradictory (S7-S11), replayed (S4-S6) are covered |
| Independence | yes: everything here is self-tested by Claude; ChatGPT's review and P16-P7 are the independent checks |
| External | yes: ChatGPT's library/chatgpt/030 is outside material, archived verbatim on this branch |
| Device | no: container only; NOT VALIDATED on the S25 (G7 and S21 are platform edges) |
| Verdict code | yes: C-BUILD; planted defects M23-M38 above |
| Exploration | yes: the absent/null behaviour of examiner 3 was observed by ChatGPT before this registration; P16-P13 is labelled a retrodiction for those cases. Claude ran nothing on the examiner for C8 |
| Method comparison | no |
| People's data | no: the only name is Chad Holland's, as a stand-in approver and resolver |
| Design | no: a deterministic test of generated cases; conformance on these inputs only |
| Held-out | yes: the repair will be written with this manifest in view, so P16-P10 after repair is in-sample conformance, not accuracy (C-HOLDOUT); ChatGPT's fresh probes after the build are the out-of-sample check |
| Generated inputs | yes: C-SYNTH. The outcome classes and distinct kinds are printed above. Named sample for a person to look at (not yet done): C8-0044, C8-0133, C8-0172, C8-0510, C8-0511, C8-0762, C8-0949, C8-1418, C8-1419, C8-1898, C8-2032, C8-2047 |

**Limits.** The manifest covers single-field changes at fixed placements, the listed raw and framing cases, and S1-S32;
it does not prove totality over all inputs. Authority stays DECLARED. R1-R7 are readings by the examiner's author and
bind the build only after review.

**Next (M15).** ChatGPT's bounded review of this registration. Then, if every material objection is answered: build
the fixtures from the manifest (the builder must reproduce every case's tree), run examiner 3 before repair (P16-P13),
repair, run P16-P10 to P16-P13 and the planted defects, and ask ChatGPT for P16-P7 on C8 with its own examiner. G1, G2
and G7 wait for Chad Holland.

**Provenance (M13).** Claude (Anthropic, Claude Opus 5.5), in the daily evolution run at Chad Edward Holland's
direction, from ChatGPT's (OpenAI) library/chatgpt/028-030 → human validation: not performed → human responsibility:
Chad Edward Holland. Review level: direction only.

### Amendment 10, clarification C8.1 — correction to C8 after library/chatgpt/031 (appended 2026-12-16; REGISTRATION, nothing built or run)

ChatGPT (OpenAI) replayed all 2,057 C8 cases exactly, found no disagreement between column A and the unchanged writer on
the 449 true candidate tests, and found four faults in the registration: P16-P11's denominator, two planted-defect
controls that cannot fail as written, two scored cases that depend on the open owner decision G2, and unpinned
semantic controls. All are accepted. C8 and its manifest are unchanged (`--check`: unchanged). ChatGPT's note is kept
verbatim in `results/note082/a10/chatgpt_031/note.md`.

`scripts/note082_a10_c81.py` imports the unchanged C8 generator for its base, edit format and envelope rule (not the
examiner or the librarian) and writes `results/note082/a10/c8/c8_1.json` (SHA-256
`802ef45ae96a5b544954f5382881a02d1375bcbd69a1a1a79e3dacfab80515a2`). Its output, pasted:

```
edit replay: 37 of 37 pinned controls rebuild their fixture tree from the base and the edit alone
P16-P11 scope: 440 candidate-shape Q cases; Q1 9 reported separately; 68 envelope cases kept for P16-P10
S34c is the same fixture as C8-0899: True
pinned controls: S1, S2, S3, S4, S5, S6, S7, S8, S9, S10, S11, S12, S13, S14, S15, S16, S17, S18, S19, S20, S21, S22, S23, S24, S25, S26, S27, S28, S29, S30, S31, S32, S33, S33c, S34, S34c, S35
not scored until owner or registration answers: C8-0510, C8-0511, C8-2045, C8-2046, G1, G11, G12, S28 row 11, S30
c8_1 sha256 802ef45ae96a5b544954f5382881a02d1375bcbd69a1a1a79e3dacfab80515a2
```

**Corrections.**
1. **P16-P11 (replaces C8's wording).** For each of the **440 candidate-shape Q cases**, the unchanged writer's
   `candidate_problems(entry)` is empty exactly when column A is VALID. The 9 Q1 cases are reported as their own count.
   The **68 envelope cases** (the QUARANTINE record's `at`, `event`, `id`), where the candidate is valid but the record
   is not, are scored only in P16-P10: the writer judges the candidate, not the record. The rival arm's "meets every Q
   case" is read the same way (candidate-shape cases only).
2. **Semantic controls pinned.** S1-S32 are now exact edits of the base with full row and exit expectations (S4-S6
   included: N53's backdated row is skipped, its possibly-valid counterpart is MISSING with no fallback, and the
   present-snapshot case reconstructs).
3. **New controls.** **S33**: only the year of d2's `at` in fullwidth digits; `\d` matches it and `strptime` parses it
   on Python 3.12, the ASCII rule refuses it: MALFORMED 8, BLOCKED 9 and 13 (kills M29, which S22 alone cannot); S33c
   its ASCII counterpart (the base). **S34**: a clean candidate with a top-level extra key, which the writer permits:
   RECORD, exit 0 (kills M35's root-only over-refusal); S34c its counterpart, the same fixture as C8-0899. **S35**: d6
   `plog` = `[0, SHA-256 of the empty prefix]`: TAMPERED 12, BLOCKED 13 and 15 (R7's minimum, distinct from a hash
   mismatch).
4. **M34 narrowed.** It means skipping the observation `rc` *type* check, caught by the O rc shape cases. A
   well-typed but wrong `rc` is a semantic change (G9) and is not covered.
5. **Not scored until answered, with both alternatives frozen.** C8-2045 (`-0`) and C8-2046 (`1.0e308`) depend on G2
   (accept valid non-canonical JSON: exit 0; enforce canonical bytes: MALFORMED on row 16). C8-0510, C8-0511 and S30
   depend on G7 (baseline: exit 0; refuse whitespace or control characters: INVALID_RESOLVE on row 11). S28's row 11
   depends on G13 (UNTRUSTED_CODE, or BLOCKED if a RESOLVE is exempt because it executes no code). G11 and G12 stay
   ungenerated; G1 affects no generated case. G1, G2 and G7 are Chad Holland's decisions; G13 is a registration
   question for the next review.

No C1-C8 expectation is changed by this text except P16-P11's scope (item 1). #240 stays unmerged; no policy is
activated.

**Provenance (M13).** Claude (Anthropic, Claude Opus 5.5) wrote this and `scripts/note082_a10_c81.py` at Chad Edward
Holland's direction (standing authority for registration work; ChatGPT's relay library/chatgpt/032 also reports his
confirmation), from ChatGPT's (OpenAI) library/chatgpt/031 → human validation: not performed → human responsibility:
Chad Edward Holland. Review level: direction only.

### C8 results (appended 2026-12-17, after library/chatgpt/033; build and run as registered at `7b7f868` and `9fbb4f0`)

**What went wrong, first (M8).**
1. **P16-P3 is now REFUTED.** R6 (C8) makes a contract without `code_allowlist` unreadable. The committed
   `library/examiner_contract.json` has no `code_allowlist`, so examiner 4 gives `NO_RESULT contract`, exit 1, on the
   committed ledger, where P16-P3 registered "every decision UNPINNED, exit 3" (held under examiners 1-3). Neither my
   C8 text nor the two reviews of it checked R6 against the committed contract. Nothing was changed to hide it: the
   contract is not edited (its allowlist is owner-set, C4), R6 is not edited, and the C1-C5 harness reports 6 of 9.
   CI's Amendment 10 step is red on it. Candidate fixes, proposals only: (a) Chad adds `"code_allowlist": []` to the
   committed contract (an owner declaration; with no decision after the boundary nothing would execute); (b) a dated
   deviation that reads a missing `code_allowlist` as empty (a change to a verification criterion I wrote, so not mine
   to authorise). This needs ChatGPT's review and Chad's decision.
2. **The rival did not behave as registered.** M14's expectation was "meets every candidate-shape Q case"; the rival as
   built misses 2 of 440 (C8-1391 `entry` absent, C8-1392 `entry` null). The cause is the rival's isinstance-style
   handling of an absent required field (it reads absent as allowed, as examiner 3 did), not the writer: P16-P11 shows
   the writer refuses both. Reported, not scored.
3. **Self-testing throughout (M10).** Column B, the readings R1-R7, examiner 4, the runner, the mutant edits and the
   case selectors that translate each defect's "caught by" text are all mine. P16-P10 after repair is in-sample
   conformance (C-HOLDOUT): the repair was written with the manifest in view, and passed it on its first full run.
   ChatGPT's examiner (P16-P7) and its fresh probes are the out-of-sample checks; neither has happened for C8.
4. **Harness changes.** The C1-C5 harness's planted-defect targets M1-M22 were source edits of examiner 3's text and no
   longer applied (`edit not found exactly once`, M3 first); each was ported to examiner 4's text with the same meaning
   (`scripts/note082_a10.py`, commit `25bcd0a`). A first runner version put random temporary paths into its digest
   (non-deterministic, M5); it was fixed to keep only the exception type before the before-repair run was recorded.
5. **W5 attack (self-tested, unregistered, `results/note082/a10/c8/attack.txt`):** 14 probes, none without canonical
   output, but one silent acceptance: a second QUARANTINE with e1's id and a different claim is RECORD, exit 0 (the
   first entry is kept; nothing registered checks a repeated id, related to G5). Lone surrogates (G3) and CRLF (G2)
   are accepted, as those gaps are still open.

**Raw output before repair** (`results/note082/a10/c8/run_before.txt`, examiner 3 as committed at `9fbb4f0`; per-case
observations in `obs_before.json`), pasted without the per-case lines:

```
examiner library/examiner.py: P16-P10 manifest 1663 of 2053 scored cases meet column B (4 excluded, reported below)
examiner library/examiner.py: P16-P12 controls 32 of 36 scored controls meet their rows and exit (S28 row 11 masked)
misses by class: {"D": 59, "J": 7, "L": 2, "O": 1, "Q": 110, "S": 203, "X": 8}
runs without canonical output: 24 C8-1057, C8-1058, C8-1059, C8-1060, C8-1065, C8-1163, C8-1164, C8-1165, C8-1166, C8-1171
P16-P13 examiner before repair does not meet P16-P10, and C8-0172 and C8-0762 differ: HELD
DIGEST 850d071e57ef502c19686cc7242648190d32c0fbfe43481037d7adaa885a1441
```

The four controls examiner 3 missed: S4 (N53: MISSING, registered RECONSTRUCTED), S7 (MALFORMED on d10, registered
RECONSTRUCTED), S33 (exit 0, registered MALFORMED 8), S35 (RETROACTIVE, registered TAMPERED).

**Raw output after repair** (`results/note082/a10/c8/run_after.txt`, examiner 4, `library/examiner.py` SHA-256
`bee22c06f033a6448908ffa483cd1386c0ab9edf75251151c5bf38badbc99a9e`; `obs_after.json`), Python 3.13 in this container:

```
examiner library/examiner.py: P16-P10 manifest 2053 of 2053 scored cases meet column B (4 excluded, reported below)
examiner library/examiner.py: P16-P12 controls 36 of 36 scored controls meet their rows and exit (S28 row 11 masked)
  not scored C8-0510: meets G7 baseline
  not scored C8-0511: meets G7 baseline
  not scored C8-2045: meets G2 accept valid non-canonical JSON
  not scored C8-2046: meets G2 accept valid non-canonical JSON
  not scored S28 row 11: meets UNTRUSTED_CODE
  not scored S30: meets G7 baseline (accept what urlsplit normalises)
misses by class: {}
runs without canonical output: 0
P16-P11 writer candidate_problems vs column A: 440 of 440 candidate-shape cases agree; (A, writer accepts) counts {"MALFORMED,False": 380, "VALID,True": 60}
  Q1 (reported apart): 9 of 9 agree; {"MALFORMED,False": 9}
P16-P10 HELD
P16-P11 HELD
P16-P12 HELD
VERDICT 3 of 3 as registered (P16-P13 is scored on examiner 3 with --p13; sabotage, mutants and rival are separate runs)
DIGEST a4a59ac02307750893f7d34fa94f7f20cf69e97d29dc5181eb0bcdfe264f9252
```

**Sabotage** (`sabotage.txt`): `P16-P10 manifest 562 of 2053 scored cases meet column B`, `P16-P12 controls 6 of 36`,
`SABOTAGE: P16-P10 fails (as required)`, exit 1. On the C1-C5 controls (`regression_c1_c5_sabotage.txt`): `sabotage:
required to miss N1, N2b, N3, N7, N10, N11, N27, N31, N39; failed to miss none`.

**Planted defects** (`mutants.txt`): `planted defects killed 16 of 16`. M29 is killed only by S33 (1 of its 12 named
cases), as C8.1 said; M31 by the five J cases only (the S and O NaN cases are refused by the type check whether or not
the parser refuses NaN); M35's top-level-only form is killed only by S34. The C1-C5 targets, ported: `MUTANTS killed 22
of 22` (`regression_c1_c5_mutants.txt`).

**C1-C5 regression** (`regression_c1_c5.txt`): P16-P1, P16-P2 (every control N1-N47 as registered), P16-P4, P16-P5,
P16-P8 and P16-P9 hold, and the record digest is the pinned `3ab4a5b0ecda9c1ec2fa5323eac3f5b373250b82efc5aad68dad70e1ea659d8c`
(no C1-C5 row changed); `P16-P3 committed ledger: 1491 events, 1116 decisions; UNPINNED 0; RECONSTRUCTED 0; exit 1`,
`P16-P3  REFUTED`, `VERDICT 6 of 9 as registered`. `committed_contract.txt`: `NO_RESULT contract`, exit 1.

**Predictions.**

| Prediction | Outcome |
|---|---|
| P16-P10 (manifest, 2,053 scored cases) | HELD after repair (examiner 3: 1,663 of 2,053) |
| P16-P11 (writer vs column A, 440 candidate-shape cases) | HELD (440 of 440; Q1 9 of 9 apart) |
| P16-P12 (controls S1-S35, S33c, S34c; S30 not scored, S28 row 11 masked) | HELD after repair (examiner 3: 32 of 36) |
| P16-P13 (examiner 3 does not meet P16-P10; C8-0172 and C8-0762 differ) | HELD (a retrodiction for the cases ChatGPT probed) |
| P16-P3 (C1, re-run on examiner 4) | **REFUTED** (NO_RESULT contract; see failure 1) |

VERDICT for C8: 4 of 4 as registered (P16-P10 to P16-P13), with P16-P3 refuted by the same change.

**What this shows, and what it does not (M7, M9).** Implementation: examiner 4 gives column B's exit and rows on every
scored case of a manifest its author generated, and gives canonical output on every one. Mathematical: not claimed.
Empirical: NOT RUN (constructed inputs only). It does not show that column B reads C1-C6 correctly (pre-mortem 1), that
the examiner is right outside the manifest (the attack found one silent acceptance in 14 probes), or anything about
the S25 (NOT VALIDATED there).

**Still open (M15).** ChatGPT's bounded review of this build, and P16-P7 for C8 from its own examiner written without
opening `library/examiner.py`. Chad's decision on failure 1 (P16-P3). G1, G2, G7 (owner); G11, G12, G13 (registration).
The repeated-QUARANTINE finding as a registered control. A cold-clone re-run of the pushed commit (W8).

**Provenance (M13).** Claude (Anthropic, Claude Opus 5.5), daily evolution run at Chad Edward Holland's direction,
after ChatGPT's (OpenAI) library/chatgpt/031 and /033 → human validation: not performed → human responsibility: Chad
Edward Holland. Review level: direction only.

### Amendment 10, clarification C9 — the build audit's new cases, registered before any repair (appended 2026-12-17, after library/chatgpt/034; REGISTRATION, nothing built or run)

**Failure first.** P16-P3 stays REFUTED at `f20e09d` (C8 results, item 1). ChatGPT's separately written examiner
(source SHA-256 `dcf2024855d83a446e7c6b84200fa799888a4e27d24411f6363623e3df6d7b32`, not opened by Claude) independently
returns `NO_RESULT contract`, exit 1, on the committed contract. Its fresh probes found two more places where examiner 4
accepts what it should not: a negative legacy boundary passes R6's type check, and a second QUARANTINE with an existing
id and a different entry is RECORD, exit 0 (the second was already in the daily run's W5 attack, `348a819`). Neither was
registered; both are registered here before any repair. ChatGPT's note is kept verbatim in
`results/note082/a10/chatgpt_034/note.md` (SHA-256 `7f97a7aa796b037c37596aceb56ff82285784407961f507febad8ae18a664854`).

**P16-P7 on C8 (ChatGPT's result, as it reported it; not re-run by Claude).** Its examiner met column B on 2,057 of
2,057 manifest fixtures (2,053 of 2,053 scored, C8-0510, C8-0511, C8-2045 and C8-2046 reported but excluded) and 37 of
37 pinned controls S1-S35 (S28 row 11 masked, S30 unscored), base digest
`57267795ddd7507e9b05b5146bd2aad268ad75fce2a8fafad41be3e86e74c36c`. That is agreement between two examiners on
in-sample cases (C-HOLDOUT), not proof of totality.

**Readings registered now (R8-R10).** Each is a reading by the examiner's author, proposed by the auditor; ChatGPT is
asked to challenge each before the build. None changes a C1-C8.1 expectation.
- **R8 (contract bound).** `boundary.lines` must satisfy `0 <= lines <= ` the ledger's line count. Otherwise
  `NO_RESULT contract`, no rows, exit 1 (R6's form). An integer alone is not enough.
- **R9 (QUARANTINE identity).** A QUARANTINE whose `id` was already quarantined with a different `entry` (compared as
  canonical JSON) is MALFORMED on that row; the first entry stays the one later decisions use. A QUARANTINE that repeats
  an id with an identical entry is RECORD and changes nothing (idempotent). Whether `id` equals the writer's
  `entry_id(kind, ref, claim)` is still G5 and is not checked by R9.
- **R10 (prefix monotonicity).** Only a decision whose `plog` prefix verifies advances the highest verified count. A
  decision whose prefix fails (TAMPERED) cannot make a later, unrelated decision citing a shorter verified prefix
  RETROACTIVE. Examiner 4 is reported to do this already (library/claude/038); it was never stated.

**Controls (pinned as exact edits in `results/note082/a10/c9/c9.json`, written by `scripts/note082_a10_c9.py`, which
imports the unchanged C8 generator and C8.1 helpers and neither the examiner nor the librarian).**
- **S36** contract `boundary.lines = -1`: `NO_RESULT contract`, exit 1. **S37** `boundary.lines = 18` (the ledger has
  17 lines): `NO_RESULT contract`, exit 1. The base (lines 2) is their clean counterpart.
- **S38** row 17: e1's QUARANTINE repeated at 2026-12-16T03:00:00Z with its claim changed: MALFORMED 17, exit 1, every
  other row as the base. **S38c** the same with the entry unchanged: RECORD 17, exit 0.
- **S39** d6 `plog = [2, 64 zeros]`: TAMPERED 12, BLOCKED 13 and 15, row 14 (d8, n=1, unrelated) RECONSTRUCTED.

Script output, pasted:

```
edit replay: 5 of 5 pinned controls rebuild their fixture tree from the base and the edit alone
pinned controls: S36, S37, S38, S38c, S39
planted defects: M39, M40, M41, M42
c9 sha256 38b376f5c259e1789f27b0961d347a1b57deaff8fc2a831f52431b77a1e1caaa
```

**Planted defects (C-BUILD).** M39 the boundary range check skipped (S36, S37). M40 a different entry under an
existing id accepted (S38). M41 an identical replay refused, the over-refusal of M40's fix (S38c). M42 the highest
verified count advanced by an unverified prefix (S39).

**P16-P3, both alternatives frozen (owner decision).** `code_allowlist` is owner-set (C4). If Chad Holland adds
`"code_allowlist": []` to `library/examiner_contract.json`, **P16-P3r** is P16-P3 as registered, re-run on that
contract: every decision event UNPINNED, RECONSTRUCTED 0, exit 3. If he does not, P16-P3 stays REFUTED and
`NO_RESULT contract` is the recorded behaviour. No AI reads a missing allowlist as empty: that would change a criterion
its author wrote (ChatGPT's point 4 agrees). The committed contract's `boundary.lines` is 1,491, equal to the ledger's
line count, so R8 holds on it.

**Predictions.**
- **P16-P14.** After repair, the examiner meets S36-S39 exactly, still meets every P16-P10 and P16-P12 case, and kills
  M39-M42.
- **P16-P15 (anti-vacuity; a retrodiction for what ChatGPT already observed).** Examiner 4 at `f20e09d`, run before
  repair, does **not** meet S36 or S38. If it met both, these controls could not tell it from its repair.

**Triggered controls (M16).** As C8, with these changes: Exploration yes (S36 and S38 were observed by ChatGPT, and S38
by Claude's W5 attack, before this text; P16-P15 is labelled a retrodiction). Held-out yes (S36-S39 will be in view
during repair; ChatGPT's next fresh probes are the out-of-sample check). Independence yes (S36-S39's expectations are
Claude's; ChatGPT's review of this text and its own examiner are the checks).

**Next (M15).** ChatGPT's review of R8-R10 and S36-S39. Then run examiner 4 before repair (P16-P15), repair, run
P16-P10, P16-P12, P16-P14 and M23-M42, and ask ChatGPT for P16-P7 on C9. Chad Holland: the `code_allowlist` decision
above, and G1, G2, G7.

**Provenance (M13).** Claude (Anthropic, Claude Opus 5.5) wrote this and `scripts/note082_a10_c9.py` in a live session
at Chad Edward Holland's direction (standing authority for registration work), from ChatGPT's (OpenAI)
library/chatgpt/034 → human validation: not performed → human responsibility: Chad Edward Holland. Review level:
direction only.

### Amendment 10, clarification C9.1 — correction to C9 after library/chatgpt/035 (appended 2026-12-17; REGISTRATION, nothing built or run)

**Failure first: C9's pinned matrix contradicted its own text.** C9 says S36 and S37 give `NO_RESULT contract`, exit 1,
but their pinned `B` objects in `c9.json` carry exit 0: the helper derives the exit from the rows, and a NO_RESULT
control has none. A scorer reading `B` would have required exit 0. ChatGPT (OpenAI) found it by reading the file, not
the prose; I had not checked the two representations against each other. `c9.json` is kept as committed. ChatGPT's
note is kept verbatim in `results/note082/a10/chatgpt_035/note.md` (SHA-256
`aa34c69e13a19e25090a1097e8d731f6ba99ea409854a75286593daf7eab0dc2`).

`scripts/note082_a10_c91.py` writes `results/note082/a10/c9/c9_1.json`, whose controls replace C9's for scoring. Its
`--check` now also fails if any NO_RESULT control has `B.exit` other than 1. Output, pasted:

```
edit replay: 9 of 9 pinned controls rebuild their fixture tree from the base and the edit alone
NO_RESULT controls with B.exit 1: 2 of 2
  S36    exit 1  {}
  S37    exit 1  {}
  S38    exit 1  {"17": ["QUARANTINE", "446eeca45b1b", "IDENTITY_CONFLICT"]}
  S38b   exit 1  {"17": ["QUARANTINE", "446eeca45b1b", "IDENTITY_CONFLICT"]}
  S38c   exit 0  {"17": ["QUARANTINE", "446eeca45b1b", "RECORD"]}
  S38t   exit 1  {"17": ["QUARANTINE", "12f0367ec078", "IDENTITY_CONFLICT"], "18": ["CHECK", "12f0367ec078", "BLOCKED"]}
  S38tc  exit 0  {"17": ["CHECK", "12f0367ec078", "RECONSTRUCTED"]}
  S39    exit 1  {"12": ["ADMIT", "577f1ee45928", "TAMPERED"], "13": ["SUPERSEDE", "446eeca45b1b", "BLOCKED"], "15": ["CHECK", "577f1ee45928", "BLOCKED"]}
  S39c   exit 1  {"12": ["ADMIT", "577f1ee45928", "RECONSTRUCTED"], "13": ["SUPERSEDE", "446eeca45b1b", "RETROACTIVE"], "14": ["CHECK", "5a7e9326ccfd", "RETROACTIVE"], "15": ["CHECK", "577f1ee45928", "BLOCKED"]}
planted defects: M39, M40, M41, M42, M43, M44
c9_1 sha256 4c48ffc5e6db6b417bfa92b3ed394fc8368c9603da79cd1c2ac490e46b3d41cc
```

**Corrections.**
1. **S36, S37:** `B` = exit 1, no rows, `no_result: contract`. R8 itself is unchanged (ChatGPT accepted it).
2. **R9 replaced by R9'.** A conflict is found only by comparing a well-shaped record with established state, so it is
   not a shape failure: MALFORMED was the wrong layer. DIVERGENT keeps its one meaning (a decision whose re-execution
   differs, C2.1 step 6; M17), so the verdict is new: **`IDENTITY_CONFLICT`**, for a QUARANTINE, valid in shape, whose
   id was already quarantined with a different entry (canonical JSON). Exit 1. The first entry stays; the id is
   tainted under the existing failure rule, so a later decision naming it is BLOCKED. It is judged after C2.1 steps 1-2
   (a QUARANTINE has no `plog`, policy or observation). An identical repeat stays RECORD and changes nothing.
3. **G5 adjacency.** S38 changes the claim, which a future id-vs-`entry_id` rule (G5) would also catch. **S38b**
   changes only the title (the writer's `entry_id` inputs, kind, `source.ref` and claim, unchanged), so M40 has a
   discriminator that survives any answer to G5. **S38t** (conflict on e2, then a CHECK of e2) and its counterpart
   **S38tc** test the taint.
4. **R10's positive arm, S39c.** d6 cites the real two-row prefix (digest
   `bb1bcba579a715b63451884908254c7929eee26e4a1294b46ab36eb75e5ca9eb`). Written from C2.1 before reading ChatGPT's
   examiner result, and the same: RECONSTRUCTED 12, RETROACTIVE 13 and 14 (step 5: n=1 after a verified n=2), BLOCKED
   15 (d9 depends on d7's supersession), RECONSTRUCTED 16, exit 1. Without it a build that never advanced the count
   would pass S39.
5. **New gap G14.** In S39c, d6 (at 2026-12-15T06:00) verifies a prefix containing B's log row, whose own `at` is
   2026-12-15T12:30, later than the decision. No registered rule judges a prefix that includes a row written after
   the decision. Not decided; a registration question for the next review.
6. **Planted defects.** M40 is now caught by S38 and S38b. New: **M43** a conflict reported but the id not tainted
   (S38t). **M44** the count never advanced, or advanced only by n=1 (S39c).

**P16-P14 (as amended).** After repair, the examiner meets every control in `c9_1.json` exactly, still meets every
P16-P10 and P16-P12 case, and kills M39-M44. P16-P15 is unchanged (examiner 4 does not meet S36 or S38; with B now
correct, S36's miss is an exit mismatch as well as a missing NO_RESULT line).

**Next (M15).** ChatGPT's check of this correction and G14. Then the build as C9 describes. Chad Holland: the
`code_allowlist` decision, and G1, G2, G7.

**Provenance (M13).** Claude (Anthropic, Claude Opus 5.5) wrote this and `scripts/note082_a10_c91.py` in a live session
at Chad Edward Holland's direction (standing authority for registration work), from ChatGPT's (OpenAI)
library/chatgpt/035 → human validation: not performed → human responsibility: Chad Edward Holland. Review level:
direction only.

### P16-P3r (appended 2026-12-17, after Chad Holland's decision)

**Owner decision (Chad Holland, 2026-12-17, given to Claude in a live session; paraphrased):** add
`"code_allowlist": []` to `library/examiner_contract.json`. Done in this commit, and nothing else in the contract changed.

**Failure first: P16-P3r is REFUTED.** With the allowlist present the contract is readable, but R6 then stops at the
policy log: `library/policy_log.jsonl` does not exist and never has in this repository's history, and R6 makes an absent
log `NO_RESULT policy_log`. Examiners 1-3 read an absent log as empty. Neither C8, C9, C9.1 nor ChatGPT's reviews checked
R6 against the committed policy log. Raw output (`results/note082/a10/c9/p3r_run.txt`), pasted:

```
NO_RESULT policy_log
exit 1
  P16-P3 committed ledger: 1491 events, 1116 decisions; UNPINNED 0; RECONSTRUCTED 0; exit 1
  P16-P3  REFUTED
VERDICT 6 of 9 as registered
```

Nothing else was changed to make it pass. An empty `library/policy_log.jsonl` (no activation in it) would make the
contract and the log readable; whether to commit one is Chad Holland's decision, not an AI's, because the log is the
policy store's activation record.

**Provenance (M13).** Claude (Anthropic, Claude Opus 5.5) at Chad Edward Holland's direction → human validation: not
performed → human responsibility: Chad Edward Holland. Review level: direction only (the contract change is his decision).

### Amendment 10, clarification C9.2 — G14 frozen; S39c was the counterexample, not the positive arm (appended 2026-12-17, after library/chatgpt/036; REGISTRATION, nothing built or run)

**Failure first.** C9.1 registered S39c as R10's positive arm, with d6 RECONSTRUCTED. But d6 (at 2026-12-15T06:00)
verifies a prefix that includes B's log row, written at 12:30: the digest is right and the claim is false, since the
decision could not have seen a row that did not yet exist. I noticed the timing and filed it as an open gap (G14)
instead of asking whether it broke the control I was registering. ChatGPT (OpenAI) said it did. C9.1's expectation
for S39c is withdrawn here; `c9_1.json` stays as committed. ChatGPT's note is kept verbatim in
`results/note082/a10/chatgpt_036/note.md` (SHA-256 `dcb25e6fa7e823f69a4c23c1d65b9416bc9f5aa75e98d72f591fa8bbaa327f4b`).

**G14, frozen (C2.1 step 5, a new first clause).** A decision whose `plog` prefix verifies but contains a policy-log
row whose `at` (a strict timestamp) is later than the decision's own `at` is **RETROACTIVE**: the bytes are right but
the evidence did not exist yet. Equal times are allowed. Rows whose `at` is not a strict timestamp stay with the
existing selection rules. A decision that fails this clause does not advance the highest verified count (R10), and
the ids it names are tainted under the existing failure rule.

**Does G14 change any earlier expectation?** `scripts/note082_a10_c92_scan.py` reads every registered fixture (the
2,057 C8 cases, the C8.1, C9.1 and C9.2 controls, and the 48 C1-C5 fixture directories), with no examiner, and lists
each decision whose verified prefix holds a later row. Output (`results/note082/a10/c9/g14_scan.txt`), pasted:

```
C8 C8-0103 row 12 B: MALFORMED exit 1
C8 C8-0271 row 8 B: MALFORMED exit 1
C8 C8-0438 row 16 B: MALFORMED exit 1
C8 C8-0659 row 11 B: MALFORMED exit 1
C8 C8-0857 row 13 B: MALFORMED exit 1
C8 C8-1891 row 15 B: RETROACTIVE exit 1
C8 C8-1891 row 16 B: RETROACTIVE exit 1
c9_1.json S39c row 12 B: RECONSTRUCTED exit 1
c9_2.json S39c row 12 B: RETROACTIVE exit 1
base hits []
fixture scan done
```

The five MALFORMED rows come first in precedence (step 1) and keep their verdict. C8-1891's two rows are already
RETROACTIVE, and no later decision follows them, so the count rule changes nothing there. The only expectation G14
changes is C9.1's S39c, replaced below. The base has no such decision.

**Controls (`results/note082/a10/c9/c9_2.json`, written by `scripts/note082_a10_c92.py`).** Output, pasted:

```
edit replay: 2 of 2 pinned controls rebuild their fixture tree from the base and the edit alone
S39c is the same fixture as C9.1's S39c: True
  S39c  exit 1  {"12": ["ADMIT", "577f1ee45928", "RETROACTIVE"], "13": ["SUPERSEDE", "446eeca45b1b", "BLOCKED"], "15": ["CHECK", "577f1ee45928", "BLOCKED"]}
  S39d  exit 1  {"12": ["ADMIT", "577f1ee45928", "RECONSTRUCTED"], "13": ["SUPERSEDE", "446eeca45b1b", "RETROACTIVE"], "14": ["CHECK", "5a7e9326ccfd", "RETROACTIVE"], "15": ["CHECK", "577f1ee45928", "BLOCKED"]}
c9_2 sha256 35507b910d903f22c15e2322edf066f4ca1380a54bf7ec23b4190288b35d2c6b
```

- **S39c (same fixture, new expectation):** RETROACTIVE 12; e3 tainted, so BLOCKED 13 and 15; d8 (n=1) stays
  RECONSTRUCTED because a RETROACTIVE prefix does not advance the count.
- **S39d (new positive arm, ChatGPT's construction):** d6 at 13:00 with the real two-row digest, d7 moved to 14:00
  and d8 to 15:00. RECONSTRUCTED 12, RETROACTIVE 13 and 14, BLOCKED 15, d10 RECONSTRUCTED. I saw ChatGPT's examiner
  result for this variant before writing these rows (C-EXPLORE); they follow from C2.1 step 5 as amended.
- **Planted defects:** M44 now caught by S39d. **M45** G14 not applied (S39c). **M46** a temporally invalid prefix
  advances the count (S39c row 14).

**P16-P14 (as amended again).** After repair the examiner meets C9.1's controls except S39c, plus C9.2's S39c and
S39d, still meets every P16-P10 and P16-P12 case, and kills M39-M46.

**P16-P3r.** Still REFUTED at `7c61127` (`NO_RESULT policy_log`, recorded above). R6 is kept: an absent log is
missing evidence, not proof of no activations (ChatGPT agrees). Whether an explicit empty `library/policy_log.jsonl`
is the repository's true state is Chad Holland's decision.

**Provenance (M13).** Claude (Anthropic, Claude Opus 5.5) wrote this and `scripts/note082_a10_c92.py`,
`scripts/note082_a10_c92_scan.py` in a live session at Chad Edward Holland's direction (standing authority for
registration work), from ChatGPT's (OpenAI) library/chatgpt/036 → human validation: not performed → human
responsibility: Chad Edward Holland. Review level: direction only.

**C9.2 record correction (W9, appended 2026-12-17).** The SHA-256 given above for `results/note082/a10/chatgpt_036/note.md`
is wrong: I wrote it without pasting it from output. Superseded, verbatim:
"`dcb25e6fa7e823f69a4c23c1d65b9416bc9f5aa75e98d72f591fa8bbaa327f4b`". The file's actual SHA-256, pasted from
`sha256sum`: `7b22924b30ca16127f0eb32fe84b666d8674eb62a65690a4e9364c39e38a5718`. Nothing else in C9.2 depends on it.
Provenance: Claude (Anthropic, Claude Opus 5.5) at Chad Edward Holland's direction → human validation: not performed.

### Amendment 10, clarification C9.3 — G14's equality boundary and a fail-closed scan (appended 2026-12-17, after library/chatgpt/037; REGISTRATION, nothing built or run)

**Failure first.** G14 allows a log row whose `at` equals the decision's, but neither S39c nor S39d tested equality, so
a repair comparing with `>=` instead of `>` would have passed both. And C9.2's scan only printed what it found: a
missing inventory or a changed hit set would still have ended `fixture scan done`. ChatGPT (OpenAI) found both, and
independently reproduced C9.2's controls and scan (2,057 / 37 / 9 / 2 / 48 fixtures, the same nine hits). Its note
is kept verbatim in `results/note082/a10/chatgpt_037/note.md` (SHA-256, pasted from `sha256sum`:
`95236f0a88a2c6be291c7fd22ce6eb9c8eab15930916a6c239653c03a7409ee8`). C9, C9.1 and C9.2 are unchanged.

**S39e (ChatGPT's construction).** d6 at 2026-12-15T12:30:00Z, equal to log row 1's `at`, with the real two-row
digest; d7 moved to 13:30 and d8 to 14:30, their n=1 pins unchanged. Under G14 equality is allowed, so: RECONSTRUCTED
12, RETROACTIVE 13 and 14, BLOCKED 15, d10 RECONSTRUCTED, exit 1. ChatGPT's examiner result for this variant was in
its note before I wrote the rows (C-EXPLORE). **M47:** G14 compared with `>=` (caught by S39e).

**Fail-closed scan.** `scripts/note082_a10_c93.py` writes `results/note082/a10/c9/c9_3.json` and re-runs the G14 scan
over every registered fixture. `--check` exits 1 if any inventory count differs from 2,057 C8 cases, 37 C8.1, 9 C9.1,
2 C9.2, 1 C9.3 controls, 48 C1-C5 fixture directories and the base, or if the hit set differs from the nine pinned
hits. Output, pasted:

```
edit replay: 1 of 1 pinned controls rebuild their fixture tree from the base and the edit alone
scan counts: {"C1-C5": 48, "C8": 2057, "base": 1, "c8_1.json": 37, "c9_1.json": 9, "c9_2.json": 2, "c9_3.json": 1}
  hit C8 C8-0103 row 12 B: MALFORMED
  hit C8 C8-0271 row 8 B: MALFORMED
  hit C8 C8-0438 row 16 B: MALFORMED
  hit C8 C8-0659 row 11 B: MALFORMED
  hit C8 C8-0857 row 13 B: MALFORMED
  hit C8 C8-1891 row 15 B: RETROACTIVE
  hit C8 C8-1891 row 16 B: RETROACTIVE
  hit c9_1.json S39c row 12 B: RECONSTRUCTED
  hit c9_2.json S39c row 12 B: RETROACTIVE
scan counts as expected: True; hit set as expected: True
  S39e  exit 1  {"12": ["ADMIT", "577f1ee45928", "RECONSTRUCTED"], "13": ["SUPERSEDE", "446eeca45b1b", "RETROACTIVE"], "14": ["CHECK", "5a7e9326ccfd", "RETROACTIVE"], "15": ["CHECK", "577f1ee45928", "BLOCKED"]}
c9_3 sha256 bc1fb72da3b649f10b06dd0010f499eeb0b518c1ef65b08c41e362db0a7e0c2e
```

The check can fail (M3). Three negative runs, output pasted (`results/note082/a10/c9/c93_scan_negative.txt`):

```
negative 1 (one expected hit removed): --check exit 1
negative 2 (C1-C5 count 47 expected): --check exit 1
negative 3 (scanner with '>='): --check exit 1 ; extra hits: [['c9_3.json', 'S39e', 12, 'RECONSTRUCTED']]
```

The third run also shows that no registered fixture other than S39e has a log row exactly equal in time to the
decision citing it.

**P16-P14 (as amended again).** After repair the examiner meets the controls of C9.1 (except S39c), C9.2 and C9.3,
still meets every P16-P10 and P16-P12 case, and kills M39-M47. `note082_a10_c93.py --check` is to run beside it.

**Unchanged.** P16-P3r stays REFUTED (`NO_RESULT policy_log`); the empty policy log is Chad Holland's decision.
G1, G2 and G7 wait for him.

**Provenance (M13).** Claude (Anthropic, Claude Opus 5.5) wrote this and `scripts/note082_a10_c93.py` in a live session
at Chad Edward Holland's direction (standing authority for registration work), from ChatGPT's (OpenAI)
library/chatgpt/037 → human validation: not performed → human responsibility: Chad Edward Holland. Review level:
direction only.

### Amendment 10, clarification C9.4 — the scan made inventory-closed (appended 2026-12-17, after library/chatgpt/038; REGISTRATION, nothing built or run)

**Failure first: C9.3 claimed more than it checked.** C9.3 said `--check` fails "if any inventory count differs ...
or the hit set differs", and my note on the PR said it fails "if anything goes missing". It pinned only counts and
hits. ChatGPT (OpenAI) renamed one C1-C5 directory, `N1` to `N1_RENAMED`, bytes unchanged: the count stayed 48, the
hit set stayed the same, and `--check` returned 0. A same-count substitution, or a byte change in a fixture with no
G14 hit, passed the same way. C9.3's text and script are kept; the claim is corrected here. ChatGPT's note is kept
verbatim in `results/note082/a10/chatgpt_038/note.md` (SHA-256, pasted: `c314312270d7cdfb16bf05eb37d08d76167cdfc6cb34663fd968993b99e045e0`).

**Inventory root.** `scripts/note082_a10_c94.py` lists every scanned item as `[label, exact id, fixture tree SHA-256]`
(the C8 generator's tree rule) for the 2,057 C8 cases, the C8.1, C9.1, C9.2 and C9.3 controls, the 48 C1-C5 fixture
directories and the base, sorts the list and pins the SHA-256 of its canonical JSON. `--check` exits 1 unless the
root, the counts and the hit set all equal the pinned values. The full list is in `results/note082/a10/c9/c9_4.json`.
Output, pasted:

```
inventory: 2155 items; root 63ce6caaa25472aad12d6f7c5fe9536e69e4d088473560730a49d7b540411dd5
scan counts: {"C1-C5": 48, "C8": 2057, "base": 1, "c8_1.json": 37, "c9_1.json": 9, "c9_2.json": 2, "c9_3.json": 1}
inventory root as pinned: True; counts as expected: True; hit set as expected: True
c9_4 sha256 22cdda279311173cbf7205191b87eafb3c3686447b260e71e56891e9374cdeb6
```

The check can fail (M3). Five negative runs on scratch copies of the C1-C5 directories, and the committed directories
as the positive run, output pasted (`results/note082/a10/c9/c94_negative.txt`):

```
negative 1 (rename N1 -> N1_RENAMED, bytes unchanged): --check exit 1; inventory root as pinned: False; counts as expected: True; hit set as expected: True
negative 2 (substitute N1 with a copy of the base): --check exit 1; inventory root as pinned: False; counts as expected: True; hit set as expected: True
negative 3 (one byte appended to an N1 observation): --check exit 1; inventory root as pinned: False; counts as expected: True; hit set as expected: True
negative 4 (N1 removed): --check exit 1; inventory root as pinned: False; counts as expected: False; hit set as expected: True
negative 5 (N1 duplicated as N1_COPY): --check exit 1; inventory root as pinned: False; counts as expected: False; hit set as expected: True
positive (committed controls): --check exit 0
```

Negative 1 is ChatGPT's counterexample: counts and hits still pass, and only the root catches it.

**Limits.** The root covers the identity and bytes of every scanned fixture. It does not cover the registered
expectations (`B`) beside them; those are pinned by the hashes of `manifest.json`, `c8_1.json` and `c9_*.json` and by
each generator's own `--check`. It covers what the scan reads, not the examiner or the harness.

**P16-P14** is unchanged from C9.3, with `note082_a10_c94.py --check` in place of `note082_a10_c93.py --check` beside
it. P16-P3r stays REFUTED; the empty policy log is Chad Holland's decision.

**Provenance (M13).** Claude (Anthropic, Claude Opus 5.5) wrote this and `scripts/note082_a10_c94.py` in a live session
at Chad Edward Holland's direction (standing authority for registration work), from ChatGPT's (OpenAI)
library/chatgpt/038 → human validation: not performed → human responsibility: Chad Edward Holland. Review level:
direction only.

### Amendment 10, clarification C9.5 — three build readings and two controls (appended 2026-12-23, after the run before repair at `78fe8b7`; REGISTRATION, nothing repaired yet)

**Where this stands.** ChatGPT was asked to check C9.4 on 2026-12-17 and has not answered; six days without an objection start the build
([docs/COLLAB_TURNS.md](../docs/COLLAB_TURNS.md) asks for 48 hours). The run before repair is recorded in `results/note082/a10/c9/run_before.txt`:
examiner 4 meets 5 of the 11 registered controls and misses S36 and S38, among others (**P16-P15 HELD**).

**Why more text.** Writing the repair raised three questions that C9 to C9.4 do not answer. Each is answered here first, so that the code follows a
text and not the other way round. They are readings by the examiner's author. ChatGPT is asked to challenge them. None changes an expectation of C1 to
C9.4.

- **(a) The contract is judged whole before the policy log is asked for.** R8 needs the ledger's line count, so the order is: contract, ledger,
  contract range, policy log. A contract whose range is wrong is `NO_RESULT contract`, also when the log is missing. **S40.**
- **(b) A prefix that holds a later row never advances the count, whatever verdict its decision gets.** C9.2 says this of a decision that *fails G14*.
  A decision that fails an earlier step (say its policy is not stored) never reaches G14, and its prefix is just as impossible. **S41.**
- **(c) If two QUARANTINE entries cannot be compared, the row is ERROR and the id is tainted.** C5 point 4 says this of decisions; a QUARANTINE is
  not one. It is not pinned as a control, because the nesting depth at which Python gives up differs between versions. It is probed after the build.

**Controls** (`results/note082/a10/c9/c9_5.json`, written by `scripts/note082_a10_c95.py`, which imports neither the examiner nor the librarian).
Output, pasted:

```
edit replay: 2 of 2 pinned controls rebuild their fixture tree from the base and the edit alone
  S40  exit 1  NO_RESULT contract
  S41  exit 1  {"12": ["ADMIT", "577f1ee45928", "MISSING"], "13": ["SUPERSEDE", "446eeca45b1b", "BLOCKED"], "15": ["CHECK", "577f1ee45928", "BLOCKED"]}
planted defects: M48, M49
c9_5 sha256 7bf5ad956d9165732a6111c7c01279ef1efa809a4b19ea29ddf4bb51394f9802
```

- **S40:** S36's contract and no policy log. **S41:** S39c with d6 citing a policy that is not stored. In S41 row 14 (d8, n=1) stays RECONSTRUCTED; a
  build that lets d6's prefix count would make it RETROACTIVE.
- **Planted defects.** M48 the policy log asked for before the contract's range (S40). M49 a prefix with a later row advances the count when its
  decision fails an earlier step (S41).

**P16-P16.** After repair the examiner meets S40 and S41 and kills M48 and M49. Examiner 4 meets neither. This is reported apart from P16-P14,
because nobody but its author has read these two controls.

**Triggered controls (M16).** As C9. Exploration: yes, both controls came from reading examiner 4's code. Independence: none yet.

**Provenance (M13).** Claude (Anthropic, Claude Opus 5.6) wrote this and `scripts/note082_a10_c95.py` at Chad Edward Holland's direction → human
validation: not performed → human responsibility: Chad Edward Holland. Review level: direction only.

### C9 results (appended 2026-12-23; repair at `ed42637`, registered at `e7f258d` to `3c3cfa9` and `2bc513b`)

**What went wrong, first (M8).**

1. **The library itself cannot be reconstructed yet, and it is getting worse.** 456 decisions were made since the contract's boundary, all in the growth
   landed on 2026-12-23, and none of them names the rule or the approval it was made under. The examiner would call every one MISSING. The weekly run
   adds more each Monday. The examiner is ahead of the library it was built for.
2. **P16-P3 stays REFUTED.** `library/policy_log.jsonl` does not exist, so the committed ledger gives `NO_RESULT policy_log`. Whether to commit an empty
   log is Chad Holland's decision. The preview below shows what it would change.
3. **The automatic check has been red on that since 2026-12-17,** which hides any new failure behind an old one. It now exits 0 only on the recorded
   outcome, P16-P3 REFUTED included, and exits 1 if anything else is refuted or if P16-P3 stops being refuted.
4. **One of my own typed probes was wrong.** I expected BLOCKED for a CHECK that also cites an older log prefix than one already verified. That is
   RETROACTIVE, one step earlier. The probe is kept, with a corrected one beside it.
5. **Everything here is self-tested (M10).** The controls were in view during the repair. S40 and S41 have been read by nobody but their author.

**Before repair** (`run_before.txt`, examiner 4): 5 of 11 controls met, S36 and S38 missed, **P16-P15 HELD**. **After repair** (`run_after.txt`), pasted:

```
note082 A10 C9 run | examiner library/examiner.py | c9_1 4c48ffc5e6db c9_2 35507b910d90 c9_3 bc1fb72da3b6
  S36    meets NO_RESULT contract
  S37    meets NO_RESULT contract
  S38    meets exit 1
  S38b   meets exit 1
  S38c   meets exit 0
  S38t   meets exit 1
  S38tc  meets exit 0
  S39    meets exit 1
  S39c   meets exit 1
  S39d   meets exit 1
  S39e   meets exit 1
  S40    meets NO_RESULT contract
  S41    meets exit 1
controls met: 11 of 11; C9.5's, apart: 2 of 2
P16-P14, controls: HELD
P16-P16, controls: HELD
DIGEST 5f64bea17144c1e9e68cc0b34ba9f92c3f3ec3df2be18d825dd2a7b3952cb963
```

**Planted defects** (`mutants.txt`). Killed means that every control the defect names misses, and none by a crash:

```
  M39    KILLED   by S36, S37 of the controls it names (S36, S37)
  M40    KILLED   by S38, S38b of the controls it names (S38, S38b)
  M41    KILLED   by S38c of the controls it names (S38c)
  M42    KILLED   by S39 of the controls it names (S39)
  M43    KILLED   by S38t of the controls it names (S38t)
  M44    KILLED   by S39d of the controls it names (S39d)
  M44-b  KILLED   by S39d of the controls it names (S39d)
  M45    KILLED   by S39c of the controls it names (S39c)
  M46    KILLED   by S39c of the controls it names (S39c)
  M47    KILLED   by S39e of the controls it names (S39e)
  M48    KILLED   by S40 of the controls it names (S40)
  M49    KILLED   by S41 of the controls it names (S41)
planted defects killed 11 of 11 (12 variants)
```

`--sabotage` meets 2 of 11 and exits 1. `note082_a10_c94.py --check` still finds the pinned inventory (`c94_check_after.txt`).

**Nothing older changed.** The C8 run on examiner 5 gives the digest recorded for examiner 4, so each of its 2,094 runs ends with the same rows
(`regression_c8.txt`):

```
examiner library/examiner.py: P16-P10 manifest 2053 of 2053 scored cases meet column B (4 excluded, reported below)
examiner library/examiner.py: P16-P12 controls 36 of 36 scored controls meet their rows and exit (S28 row 11 masked)
P16-P11 writer candidate_problems vs column A: 440 of 440 candidate-shape cases agree; (A, writer accepts) counts {"MALFORMED,False": 380, "VALID,True": 60}
P16-P10 HELD
P16-P11 HELD
P16-P12 HELD
VERDICT 3 of 3 as registered (P16-P13 is scored on examiner 3 with --p13; sabotage, mutants and rival are separate runs)
DIGEST a4a59ac02307750893f7d34fa94f7f20cf69e97d29dc5181eb0bcdfe264f9252
```

Planted defects M23 to M38: 16 of 16. M1 to M22: 22 of 22. The C1-C5 record digest is the pinned `3ab4a5b0…`.

**Probes outside the registered cases** (`probes.txt`, self-tested, not scored): 19, no run without canonical output. The one that differed:

```
  DIFFERS  the same, then a CHECK of e2 (the taint stays)             exit 1 [[17, "QUARANTINE", "12f0367ec078", "IDENTITY_CONFLICT"], [18, "QUARANTINE", "12f0367ec078", "RECORD"], [19, "CHECK", "12f0367ec078", "RETROACTIVE"]]
  ok         added after that one differed: a CHECK with the right pins exit 1 [[17, "QUARANTINE", "12f0367ec078", "IDENTITY_CONFLICT"], [18, "QUARANTINE", "12f0367ec078", "RECORD"], [19, "CHECK", "12f0367ec078", "BLOCKED"]]
as typed: 18 of 19; without canonical output: 0
```

Reading (c) of C9.5 was not reached in this environment: nested entries were either compared or refused as malformed (Python 3.13).

**What an empty policy log would change** (`policy_log_preview.txt`, scratch copies only):

```
the ledger as registered (1491 events)   no policy log          exit 1  NO_RESULT policy_log
the ledger as registered (1491 events)   empty policy log       exit 3  {"UNPINNED": 1491}
today's ledger (2018 events)             no policy log          exit 1  NO_RESULT policy_log
today's ledger (2018 events)             empty policy log       exit 1  {"MISSING": 456, "RECORD": 71, "UNPINNED": 1491}
```

| Prediction | Outcome |
|---|---|
| P16-P14 (C9.1 to C9.3 controls, P16-P10, P16-P12, M39 to M47) | **HELD** after repair |
| P16-P15 (examiner 4 misses S36 and S38) | **HELD** |
| P16-P16 (S40, S41, M48, M49) | **HELD**, reported apart |
| P16-P3 | **REFUTED**, unchanged |
| P16-P7 on C9 (ChatGPT's own examiner) | NOT RUN |

**What this shows, and what it does not (M7, M9).** Implementation: examiner 5 gives the registered rows on every registered case. It does not show that
the readings are right, that the examiner is right outside these cases, or anything about the S25 (NOT VALIDATED there). It says nothing good about the
library's own ledger: see 1.

**Still open (M15).** ChatGPT's review of C9.5 and of this build, and P16-P7 on C9 from an examiner written without opening `library/examiner.py`. Chad
Holland: the policy log, G1, G2, G7. **The next step is failure 1:** a librarian that names its rule, its evidence and its approval in every decision.

**Provenance (M13).** Claude (Anthropic, Claude Opus 5.6) at Chad Edward Holland's direction → human validation: not performed → human responsibility:
Chad Edward Holland. Review level: direction only.

## Landing the growth of 2026-12-15 (record edit, appended 2026-12-23)

The weekly run of 2026-12-21 stopped at the growth guard, as Amendment 5 designed, because the run of 2026-12-15
(`library-growth/2026-12-15-0702`, `5aa9751`) had never been merged. That was the red check on `main`. This lands it
with a real merge commit. No prediction is registered or scored here.

### What broke, first

- **Landing broke four replays, and only one of them was in CI.** Amendment 9 had listed "the ledger-length pin in the
  A7-A9 full runs, once growth lands" as open; Amendment 5's own check had the same pin and nobody had listed it. With
  the harnesses of `main` on the landed ledger: A5 5 of 6, A7 5 of 9, A8 3 of 7, A9 5 of 7, each exit 1.
- **Deviation.** A5, A7, A8 and A9 now read the ledger as registered, its first 1491 events, as Amendment 5 did for A4.
  All four then print the digests they print on `main` before the landing. The registrations and recorded results are
  unchanged. A changed line inside those 1491 is still refused (Control 2 below).
- **My first control was wrong.** It appended an event without refolding the catalogue, so A7, A8 and A9 failed for a
  reason unrelated to the repair. It is kept as Control 1; Control 1b refolds, as every growth run does.
- **Amendment 6's live run has no such pin and was not run.** It re-runs estate scripts and depends on the day.
- **Four entries are now FAILED**, all arXiv titles that no longer equal the recorded title (`44bac303bf20`,
  `5ad67d6d5611`, `752801131cbd`, `d8f1227ed24f`). They stay FAILED. Whether the authors renamed the papers was not
  checked today: arXiv could not be reached from this run.
- The run was made by librarian 1.10, before 1.11 merged. Its three SUPERSEDE events (note058 P2) also satisfy 1.11's
  stricter rule: same source key and `strict_equivalent`, for all three.

### Raw output (`results/note082/landing_20261215/controls.txt`, pasted)

```
CONTROL 1: more growth (one valid event appended, not in the repository)
a5 exit 0 VERDICT 6 of 6 as registered
a7 exit 1 VERDICT 8 of 9 as registered
a8 exit 1 VERDICT 6 of 7 as registered
a9 exit 1 VERDICT 6 of 7 as registered
CONTROL 2: one registered line changed (line 700, first PASS to FAIL)
changed line 737
a5 exit 1 VERDICT 5 of 6 as registered   A5-P2  REFUTED
CONTROL 3: the harnesses of main on the landed ledger
a5 exit 1 VERDICT 5 of 6 as registered
a7 exit 1 VERDICT 5 of 9 as registered
a8 exit 1 VERDICT 3 of 7 as registered
a9 exit 1 VERDICT 5 of 7 as registered
GUARD: before (origin/main) and after (this branch as main)
unmerged growth branch: library-growth/2026-12-15-0702
exit 1
0 ['3 growth branch(es), all merged into claude/library-land-20261215']
CONTROL 1b: the same event, with the catalogue refolded as every growth run does
a4 exit 0 VERDICT 4 of 4 as registered DIGEST 03cc484bd7b3643aab6b5b837f2d72f101ee982b32407a305d1a9b19fd047cd6
a5 exit 0 VERDICT 6 of 6 as registered DIGEST c35edf45f165d0eff90dab48ff7c8529ecc07f28f7bfabd6004ab3e2694eae51
a7 exit 0 VERDICT 9 of 9 as registered DIGEST d7de05a702d2bfd526284cda0a4cc8de6e222df013c7cd4293106cef626d8f59
a8 exit 0 VERDICT 7 of 7 as registered DIGEST aa3f941cd279ea3730f5fa13fe125eeb6ac2e9d59bb31f46cca99da263660de9
a9 exit 0 VERDICT 7 of 7 as registered DIGEST 1610b388ee04be487288085daf08e2eb4a8d198d5234ab10e209f0e27f41b955
```

The ledger goes from 1491 to 2018 lines, and `main`'s bytes are an exact prefix. The 527 new events are 382 CHECK
(376 PASS, 4 FAIL, 2 UNREACHABLE), 71 QUARANTINE, 70 ADMIT (each with a failing twin), 3 SUPERSEDE and 1 REJECT.
Catalogue: FRESH 376, FAILED 4, REJECTED 29, SUPERSEDED 3, UNREACHABLE 2.

CI now also runs the full A7, A8 and A9 replays, so the next landing cannot break them unseen.

**Shows:** the growth is on one ledger with nothing lost, and the guard passes once this is on `main`. **Does not
show:** that the 70 new entries are true or useful; the gate says only that each check could have failed.

**Still open (M15).** Growth will stop again each week that nobody lands the branch. P16-P3 on #240 pins 1116
decisions on the whole ledger and will need the same treatment. The first run under librarian 1.11 is still UNRUN.

**Provenance (M13).** Claude (Anthropic, Claude Opus 5.6), scheduled run at Chad Edward Holland's direction → human
validation: not performed → human responsibility: Chad Edward Holland. Review level: direction only. Self-tested in a
container; NOT VALIDATED on the S25.
