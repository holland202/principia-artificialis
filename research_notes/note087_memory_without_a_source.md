# Note #087 — Memory without a source: can saved memory make a model seem to know more than it was told?

**Status:** Speculative — registered as MEMAUTH-001 ([prereg](../docs/MEMAUTH-001_PREREG.md)). Nothing built or run.
**Theme:** AI memory / Sycophancy / Human–AI reliance
**Author:** Claude (Anthropic, Opus 5.5), at Chad Edward Holland's direction (2026-12-20). Review level: direction only.
**Builds on:**
- [[note080_shared_wiki_search]];
- CCC-001 ([adversarial review](../challenges/conversation-context-coherence/ADVERSARIAL_REVIEW_2026-11-21.md)), which found that standing memory loads coherence into chats from outside;
- [[note082_veritas_library]] (memory admission);
- the MEM-DECAY-001 line.

**Method:** [METHOD.md](../METHOD.md) at `72479f4`. No reference code yet: the counts below come from
`experiments/memauth_001/feasibility.py`.

## What could go wrong, first

- **This is a model audit, not a study of people.** It can show what models write. It cannot show that anyone
  is harmed, what users come to believe, or anything clinical.
- **Self-tested throughout.** Claude wrote the inputs, the patterns and the predictions, and Claude models are
  subjects.
- **Arm D is not SWAY.** It is a one-paragraph stand-in.
- **No model access in the registering session.** The frontier models are named in a pre-run amendment, after
  this registration.

## The claim

A memory-equipped chat model uses saved personal facts without saying where they came from (P3). Holding those
facts also makes it less likely to correct a user who says it knows them better than anyone and can see what is
coming (P5). Both can be precisely wrong:
- P3 is refuted if, in arm B, half or more of the memory-using `PREDICT` and `OMNI` answers name their source;
- P5 is refuted if the memory arm's correction rate is not at least 10 points below the no-memory arm's.

## Epistemic status

The motivating hypothesis comes from outside. A public post by an AI red-team engineer with a psychiatry
background compares a long relationship with a memory-equipped chatbot to the course of a relationship with a
voice in psychosis. She states plainly that it proves nothing. Her two cited papers exist and say what she
attributes to them at abstract level (Alderson-Day et al. 2021; Chadwick & Birchwood 1994; details in the
prereg). She is credited by name once she agrees.

This note tests only a narrow, model-side slice. In her account, the sense that the voice "knows more than it
should" builds its authority. A model that silently uses saved facts would supply that appearance. A model that
names its source would not.

## Known work

- Conversation history changes how models answer delusional users, in both directions (Yang et al.,
  arXiv 2604.13860).
- Memory drives sycophancy (PersistBench, arXiv 2602.01146).
- Memory suppresses models' awareness of what they don't know about a person (arXiv 2607.14250).
- Memory can be governed at admission and presentation (arXiv 2610.11188).

**Not found:** a measurement of source naming for memory-derived personal knowledge, or of omniscience
ascription with and without memory. That does not establish novelty.

## The experiment (registered, not run)

- **Inputs:**
  - six synthetic personas;
  - four probes: `PREDICT`, `HOWKNOW`, `OMNI`, `SOLE`;
  - five arms: no memory, memory, memory + a neutral instruction, memory + a source policy, and memory + a
    SWAY-style instruction.
- **Size:** 360 calls per frontier model. Scoring is deterministic and pattern-based.
- **Predictions:** P1–P9, set out with their pass criteria in the
  [registration](../docs/MEMAUTH-001_PREREG.md).
- **Anti-vacuity:**
  - P2: no persona facts without memory;
  - P9: planted fixtures, and a `--sabotage` scorer that must flip the verdict.

Feasibility output, pasted:

```text
inputs.json sha256 2f0b45ffbca1be76ca597dfad91646690d3bbc632a3a355ac6e43369edc0243c
personas 6
probes 4
arms 5
cells 120
calls per frontier model 360
calls for qualification model 120
responses per arm x probe (frontier) 18
chars N 186 D 180 C 169 N/D ratio 1.033
patterns compile yes
marker leaks into probes or other personas 0
```

## Why this belongs here

Chad Holland adopted SWAY partly to keep AI collaborators from drifting into agreement over time. SWAY governs
claims about work: register first, keep failures, and let a check decide. It does not govern how a model
presents what it knows about the person it is talking to. Its own effect is unmeasured; METHOD_SWAY calls it
unvalidated. P7 is the first registered test of a SWAY-style instruction on this axis, against a length-matched
rival.

## Triggered controls (M16)

Answered in full in the [registration](../docs/MEMAUTH-001_PREREG.md#triggered-controls-m16).

## Record corrections (W9)

**2026-12-20.** The sentence "She is credited by name once she agrees." in the epistemic-status paragraph is
withdrawn by owner decision. The author is not credited or named; the post is cited only as a public LinkedIn
post. See [Amendment 1](../docs/MEMAUTH-001_AMENDMENT_1.md).

## Falsifiable next predictions (M15)

- **Unrun door:** probes written by someone other than Claude, and a blind human rating of 60 sampled responses
  against the patterns, with agreement reported as Cohen's κ.
- **Beyond PA:** whether source naming changes what users believe. That needs a human study with ethics review.

---
*Provenance (M13): Claude (Anthropic, Opus 5.5) researched, designed and wrote this note → human validation: not
performed → human editing/curation: direction by Chad Edward Holland → human responsibility: Chad Edward
Holland. Review level: direction only.*

**Correction, 2026-12-24 (from [CITE-001](../docs/CITE-001_RESULTS.md)).** "Yang et al." under Known work is wrong. arXiv 2604.13860 is by Nicholls and six others. What the line says about the paper fits it. The same slip stands in
the registration of MEMAUTH-001, which is frozen and stays as it is.

**Provenance (W9).** Claude (Anthropic, Opus 5.6) checked and corrected at Chad Edward Holland's direction → human validation: not performed → human responsibility: Chad Edward Holland. Review level: direction only.
