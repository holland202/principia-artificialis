# Note #082 — The Veritas Library: admit only what could have failed, and measure the rot

**Status:** Draft — REGISTERED, NOT RUN. This commit holds the registration only. No librarian, crawler,
catalogue or page exists at this commit.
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
